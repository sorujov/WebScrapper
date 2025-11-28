"""
Configuration Module (UT-CONF)
===============================

Loads configuration from .env file and provides centralized access.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """
    Application configuration loaded from environment variables.
    Provides centralized access to all settings.
    """

    def __init__(self):
        """Initialize configuration by loading from .env file."""

        # Project directories
        self.project_root = Path(__file__).parent.parent.parent
        self.data_dir = self.project_root / "data"
        self.raw_data_dir = self.data_dir / "raw"
        self.processed_data_dir = self.data_dir / "processed"
        self.config_dir = self.project_root / "config"

        self.logs_dir = self.project_root / "logs"

        # Create directories if they don't exist
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        # General settings
        self.environment = os.getenv('ENVIRONMENT', 'development')
        self.debug = os.getenv('DEBUG', 'False').lower() == 'true'

        # Scraping settings
        self.scraping_delay = int(os.getenv('SCRAPING_DELAY', '2'))
        self.request_timeout = int(os.getenv('REQUEST_TIMEOUT', '30'))

        # Telegram Configuration (PHASE-1.2)
        self.telegram_api_id = os.getenv('TELEGRAM_API_ID')
        self.telegram_api_hash = os.getenv('TELEGRAM_API_HASH')
        self.telegram_phone = os.getenv('TELEGRAM_PHONE')

        # LinkedIn Configuration (PHASE-1.5)
        self.linkedin_email = os.getenv('LINKEDIN_EMAIL')
        self.linkedin_password = os.getenv('LINKEDIN_PASSWORD')

        # Google Custom Search Configuration (PHASE-1.1 Enhanced)
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        self.google_search_engine_id = os.getenv('GOOGLE_SEARCH_ENGINE_ID')

        # OpenAI Configuration (PHASE-2.2 - Future)
        self.openai_api_key = os.getenv('OPENAI_API_KEY')

        self.openai_model = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')

        # Email / logging defaults
        self.email_sender = os.getenv('EMAIL_SENDER')
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        self.timezone = os.getenv('TIMEZONE', 'Asia/Baku')

    def validate(self):
        """
        Validate that required configuration is present.

        Returns:
            Tuple of (is_valid, missing_configs)
        """
        missing = []

        # Check Telegram config if being used
        if not self.telegram_api_id:
            missing.append('TELEGRAM_API_ID')
        if not self.telegram_api_hash:
            missing.append('TELEGRAM_API_HASH')
        if not self.telegram_phone:
            missing.append('TELEGRAM_PHONE')

        # Check Google Search config if being used
        if not self.google_api_key:
            missing.append('GOOGLE_API_KEY')
        if not self.google_search_engine_id:
            missing.append('GOOGLE_SEARCH_ENGINE_ID')

        return (len(missing) == 0, missing)


    def ensure_directories(self):
        """Create required directories used by the application."""
        self.project_root.mkdir(parents=True, exist_ok=True)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def get_config_summary(self):
        """Return a compact summary of important config values."""
        return {
            'environment': self.environment,
            'debug': self.debug,
            'data_dir': str(self.data_dir),
            'raw_data_dir': str(self.raw_data_dir),
            'processed_data_dir': str(self.processed_data_dir),
            'logs_dir': str(self.logs_dir),
            'openai_model': self.openai_model,
            'email_sender': self.email_sender,
            'log_level': self.log_level,
            'timezone': self.timezone,
        }

    def __repr__(self):
        """String representation of configuration."""
        return f"Config(environment={self.environment}, debug={self.debug})"


    def __repr__(self):
        """String representation of configuration."""
        return f"Config(environment={self.environment}, debug={self.debug})"


# Singleton instance
_config = None

def get_config():
    """
    Get the singleton Config instance.

    Returns:
        Config instance
    """
    global _config
    if _config is None:
        _config = Config()
    return _config
