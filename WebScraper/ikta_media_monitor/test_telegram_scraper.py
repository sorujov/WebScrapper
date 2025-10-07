"""
Test Script for SC-TELE (Telegram Scraper)
===========================================

Tests the Telegram scraper module with Azerbaijani channels.
IMPORTANT: Requires Telegram API credentials in .env file.
"""

import asyncio
from src.scrapers.telegram_scraper import TelegramScraper
from src.utils.logger import setup_logger

async def main():
    print("="*70)
    print("TESTING SC-TELE (Telegram Scraper Module)")
    print("="*70)
    print()

    # Setup logging
    setup_logger(log_level="INFO", log_dir="logs")

    print("IMPORTANT: Before running this test:")
    print("1. Get Telegram API credentials from: https://my.telegram.org/apps")
    print("2. Add to .env file:")
    print("   TELEGRAM_API_ID=your_api_id")
    print("   TELEGRAM_API_HASH=your_api_hash")
    print("   TELEGRAM_PHONE=+994xxxxxxxxx")
    print()
    input("Press Enter when credentials are configured...")
    print()

    print("Initializing TelegramScraper...")
    scraper = TelegramScraper()

    print(f"Configured channels: {len(scraper.channels)}")
    for channel in scraper.channels:
        status = "✓ Enabled" if channel.get('enabled') else "✗ Disabled"
        print(f"  {status} - {channel['name']} (@{channel['username']})")
    print()

    print("Starting Telegram scraping operation...")
    print("NOTE: First run will require phone verification code from Telegram.")
    print("This may take 30-60 seconds depending on number of channels.")
    print()

    try:
        summary = await scraper.scrape_and_save()

        print()
        print("="*70)
        print("SCRAPING COMPLETED SUCCESSFULLY!")
        print("="*70)
        print()
        print("Summary:")
        print(f"  Total Messages: {summary['total_messages']}")
        print(f"  Channels Scraped: {summary['channels_scraped']}")
        print(f"  Duration: {summary['duration_seconds']:.2f} seconds")
        print(f"  Output File: {summary['output_file']}")
        print()

        if summary['output_file']:
            print(f"✓ Check the CSV file: {summary['output_file']}")

        print()
        print("Logs saved in: logs/scrapers/")
        print("Session saved in: data/.sessions/")
        print("="*70)

        return 0

    except Exception as e:
        print()
        print("="*70)
        print("ERROR DURING SCRAPING")
        print("="*70)
        print(f"Error: {e}")
        print()
        print("Common issues:")
        print("  - Missing Telegram API credentials in .env")
        print("  - Invalid phone number format")
        print("  - Network connection issues")
        print("  - Channel username doesn't exist")
        print()
        print("Check logs/errors/ for detailed error information")
        print("="*70)
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
