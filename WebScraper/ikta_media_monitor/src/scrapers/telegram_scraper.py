"""
Telegram Scraper Module (SC-TELE)
==================================

Scrapes Azerbaijani Telegram channels for posts mentioning IKTA and telecom entities.
Uses Telethon library for accessing Telegram API.

FIXED: Timezone-aware datetime comparison issue.
"""

from telethon import TelegramClient
from telethon.tl.functions.channels import GetFullChannelRequest
from telethon.errors import SessionPasswordNeededError, FloodWaitError
from typing import List, Dict, Optional
from datetime import datetime, timedelta, timezone
import time
from pathlib import Path
import yaml
import csv
import asyncio

from src.utils.logger import get_logger, LogContext
from src.utils.config import Config


class TelegramScraper:
    """
    Scrapes messages from configured Telegram channels.
    Extracts message text, date, views, and forwards for analysis.
    """

    def __init__(self, config_file: str = "config/telegram_channels.yaml"):
        """
        Initialize Telegram scraper.

        Args:
            config_file: Path to Telegram channels configuration file
        """
        self.logger = get_logger(__name__)
        self.config = Config()
        # Resolve config file relative to project root when a relative path is provided
        orig_path = Path(config_file)
        if orig_path.is_absolute():
            self.config_file = orig_path
        else:
            # If user passed 'config/..' remove redundant 'config' to avoid duplication
            try:
                rel = orig_path.relative_to('config')
                self.config_file = self.config.config_dir / rel
            except Exception:
                self.config_file = self.config.config_dir / orig_path

        # Load channels configuration
        self.channels = self._load_channels()

        # Initialize Telegram client (will be started in async context)
        self.client = None

        # Ensure output directory exists
        self.config.raw_data_dir.mkdir(parents=True, exist_ok=True)

        self.logger.info("TelegramScraper initialized")

    def _load_channels(self) -> List[Dict]:
        """Load Telegram channels from YAML configuration file."""
        try:
            if not self.config_file.exists():
                self.logger.warning(f"Configuration file not found: {self.config_file}")
                return []

            with open(self.config_file, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)

            channels = config_data.get('channels', [])
            enabled_channels = [c for c in channels if c.get('enabled', True)]

            self.logger.info(f"Loaded {len(enabled_channels)} Telegram channels")
            return enabled_channels

        except Exception as e:
            self.logger.error(f"Error loading Telegram channels config: {e}", exc_info=True)
            return []

    async def initialize_client(self) -> bool:
        """
        Initialize and connect Telegram client.
        Requires API credentials from .env file.

        Returns:
            True if connected successfully, False otherwise
        """
        try:
            # Get credentials from config
            api_id = self.config.telegram_api_id
            api_hash = self.config.telegram_api_hash
            phone = self.config.telegram_phone

            if not api_id or not api_hash:
                self.logger.error("Telegram API credentials not found in .env file")
                self.logger.error("Please set TELEGRAM_API_ID and TELEGRAM_API_HASH")
                self.logger.error("Get them from: https://my.telegram.org/apps")
                return False

            # Create session directory inside project data
            session_dir = self.config.project_root / "data" / ".sessions"
            session_dir.mkdir(parents=True, exist_ok=True)
            session_path = session_dir / "ikta_monitor"

            # Initialize client
            self.client = TelegramClient(
                str(session_path),
                int(api_id),
                api_hash
            )

            self.logger.info("Connecting to Telegram...")
            await self.client.start(phone=phone)

            if not await self.client.is_user_authorized():
                self.logger.error("Telegram authorization failed")
                return False

            me = await self.client.get_me()
            self.logger.info(f"Connected as: {me.first_name} ({me.phone})")

            return True

        except Exception as e:
            self.logger.error(f"Error initializing Telegram client: {e}", exc_info=True)
            return False

    async def scrape_channel(self, channel: Dict) -> List[Dict]:
        """
        Scrape messages from a single Telegram channel.

        Args:
            channel: Channel configuration dictionary

        Returns:
            List of message dictionaries
        """
        channel_name = channel.get('name', 'Unknown')
        channel_username = channel.get('username', '')

        messages_data = []

        try:
            self.logger.info(f"Scraping channel: {channel_name} (@{channel_username})")

            # Get channel entity
            entity = await self.client.get_entity(channel_username)

            # Calculate date limit (timezone-aware)
            days_back = 7  # Default
            # Use timezone-aware datetime
            date_limit = datetime.now(timezone.utc) - timedelta(days=days_back)

            # Fetch messages
            message_count = 0
            max_messages = 100  # Default limit

            async for message in self.client.iter_messages(
                entity,
                limit=max_messages
            ):
                # Stop if message is too old (both are now timezone-aware)
                if message.date < date_limit:
                    break

                # Extract message data
                message_data = self._extract_message_data(message, channel)
                if message_data:
                    messages_data.append(message_data)
                    message_count += 1

            self.logger.info(f"Scraped {message_count} messages from {channel_name}")

            # Delay between channels to avoid rate limiting
            await asyncio.sleep(3)

        except FloodWaitError as e:
            self.logger.warning(f"Rate limited on {channel_name}. Wait {e.seconds} seconds")
        except Exception as e:
            self.logger.error(f"Error scraping {channel_name}: {e}", exc_info=True)

        return messages_data

    def _extract_message_data(self, message, channel: Dict) -> Optional[Dict]:
        """
        Extract relevant data from a Telegram message.

        Args:
            message: Telethon Message object
            channel: Channel configuration

        Returns:
            Message dictionary or None
        """
        try:
            # Skip if no text
            if not message.message:
                return None

            # Extract message data
            message_data = {
                'source': channel.get('name', 'Unknown'),
                'channel_username': channel.get('username', ''),
                'category': channel.get('category', 'unknown'),
                'message_id': message.id,
                'text': message.message,
                'date': message.date.isoformat() if message.date else None,
                'views': message.views if hasattr(message, 'views') else 0,
                'forwards': message.forwards if hasattr(message, 'forwards') else 0,
                'has_media': message.media is not None,
                'url': f"https://t.me/{channel.get('username', '')}/{message.id}",
                'scraped_at': datetime.now().isoformat(),
                'language': 'az'
            }

            return message_data

        except Exception as e:
            self.logger.debug(f"Error extracting message data: {e}")
            return None

    async def scrape_all_channels(self) -> List[Dict]:
        """
        Scrape all enabled Telegram channels.

        Returns:
            Combined list of messages from all channels
        """
        all_messages = []

        # Initialize client first
        if not await self.initialize_client():
            self.logger.error("Failed to initialize Telegram client")
            return []

        try:
            self.logger.info(f"Starting scrape of {len(self.channels)} Telegram channels")

            for channel in self.channels:
                messages = await self.scrape_channel(channel)
                all_messages.extend(messages)

            self.logger.info(f"Total messages scraped: {len(all_messages)}")

        finally:
            # Disconnect client
            if self.client:
                await self.client.disconnect()
                self.logger.info("Telegram client disconnected")

        return all_messages

    def save_to_csv(self, messages: List[Dict], filename: Optional[str] = None) -> Path:
        """
        Save scraped messages to CSV file.

        Args:
            messages: List of message dictionaries
            filename: Optional custom filename

        Returns:
            Path to saved CSV file
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"telegram_messages_{timestamp}.csv"

        filepath = self.config.raw_data_dir / filename

        if not messages:
            self.logger.warning("No messages to save")
            return filepath

        # Define CSV columns
        fieldnames = ['source', 'channel_username', 'category', 'message_id', 
                     'text', 'date', 'views', 'forwards', 'has_media', 'url',
                     'scraped_at', 'language']

        try:
            # Write with UTF-8-BOM encoding
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(messages)

            self.logger.info(f"Saved {len(messages)} messages to {filepath}")

            # Also save UTF-8 version
            filepath_utf8 = filepath.parent / f"{filepath.stem}_utf8.csv"
            with open(filepath_utf8, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(messages)

            return filepath

        except Exception as e:
            self.logger.error(f"Error saving to CSV: {e}", exc_info=True)
            return filepath

    async def scrape_and_save(self) -> Dict:
        """
        Scrape all channels and save to CSV.

        Returns:
            Summary dictionary with results
        """
        start_time = datetime.now()

        self.logger.info("Starting complete Telegram scraping operation")

        try:
            # Scrape messages
            messages = await self.scrape_all_channels()

            # Save to CSV
            if messages:
                filepath = self.save_to_csv(messages)
            else:
                filepath = None

            # Calculate duration
            duration = (datetime.now() - start_time).total_seconds()

            summary = {
                'total_messages': len(messages),
                'channels_scraped': len(self.channels),
                'duration_seconds': duration,
                'output_file': str(filepath) if filepath else None,
                'timestamp': datetime.now().isoformat()
            }

            self.logger.info(f"Telegram scraping complete: {summary}")

            return summary

        except Exception as e:
            self.logger.error(f"Error in scrape_and_save: {e}", exc_info=True)
            return {
                'total_messages': 0,
                'channels_scraped': 0,
                'duration_seconds': 0,
                'output_file': None,
                'error': str(e)
            }


# Example usage (must be run in async context)
async def main():
    scraper = TelegramScraper()
    summary = await scraper.scrape_and_save()
    print(f"\nTelegram Scraping Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")

if __name__ == "__main__":
    asyncio.run(main())
