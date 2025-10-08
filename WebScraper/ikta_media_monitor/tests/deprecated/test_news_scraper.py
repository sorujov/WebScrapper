"""
Test Script for SC-NEWS (News Scraper)
=======================================

Tests the news scraper module with Azerbaijani news websites.
"""

from src.scrapers.news_scraper import NewsScraper
from src.utils.logger import setup_logger
import sys

def main():
    print("="*70)
    print("TESTING SC-NEWS (News Scraper Module)")
    print("="*70)
    print()

    # Setup logging
    setup_logger(log_level="INFO", log_dir="logs")

    print("Initializing NewsScraper...")
    scraper = NewsScraper()

    print(f"Configured sources: {len(scraper.sources)}")
    for source in scraper.sources:
        print(f"  - {source['name']}: {source['url']}")
    print()

    # Test scraping
    print("Starting scraping operation...")
    print("This may take 10-30 seconds depending on network speed.")
    print()

    try:
        summary = scraper.scrape_and_save()

        print()
        print("="*70)
        print("SCRAPING COMPLETED SUCCESSFULLY!")
        print("="*70)
        print()
        print("Summary:")
        print(f"  Total Articles: {summary['total_articles']}")
        print(f"  Sources Scraped: {summary['sources_scraped']}")
        print(f"  Duration: {summary['duration_seconds']:.2f} seconds")
        print(f"  Output File: {summary['output_file']}")
        print()

        if summary['output_file']:
            print(f"✓ Check the CSV file: {summary['output_file']}")

        print()
        print("Logs saved in: logs/scrapers/")
        print("="*70)

        return 0

    except Exception as e:
        print()
        print("="*70)
        print("ERROR DURING SCRAPING")
        print("="*70)
        print(f"Error: {e}")
        print()
        print("Check logs/errors/ for detailed error information")
        print("="*70)
        return 1

if __name__ == "__main__":
    sys.exit(main())
