"""
Test Script for SC-WEB (Web Search Scraper)
============================================

Tests Google Custom Search integration for comprehensive
Azerbaijani web monitoring.
"""

from src.scrapers.web_search_scraper import WebSearchScraper
from src.utils.logger import setup_logger
import sys

def main():
    print("="*70)
    print("TESTING SC-WEB (Google Custom Search)")
    print("="*70)
    print()

    print("⚠️  REQUIREMENTS:")
    print("-" * 70)
    print("Before running this test, you MUST:")
    print("  1. Create Google Custom Search Engine")
    print("  2. Get Google API Key")
    print("  3. Add credentials to .env file:")
    print("     GOOGLE_API_KEY=your_api_key_here")
    print("     GOOGLE_SEARCH_ENGINE_ID=your_engine_id_here")
    print()
    print("📖 See GOOGLE_SEARCH_SETUP.md for detailed instructions")
    print("-" * 70)
    print()

    response = input("Have you completed the setup? (yes/no): ")
    if response.lower() != "yes":
        print("\nPlease complete setup first. See GOOGLE_SEARCH_SETUP.md")
        return 1

    print()

    # Setup logging
    setup_logger(log_level="INFO", log_dir="logs")

    print("Initializing WebSearchScraper...")
    scraper = WebSearchScraper()

    print(f"Loaded search topics: {len(scraper.search_topics)}")
    for topic_name, topic_config in list(scraper.search_topics.items())[:5]:
        queries = topic_config.get('queries', [])
        priority = topic_config.get('priority', 'medium')
        print(f"  - {topic_name} ({priority}): {len(queries)} queries")
    print()

    print("Starting comprehensive web search...")
    print("This will search the ENTIRE Azerbaijani web (.az domains)")
    print("Expected time: 30-60 seconds")
    print()

    try:
        summary = scraper.search_and_save()

        print()
        print("="*70)
        print("WEB SEARCH COMPLETED SUCCESSFULLY!")
        print("="*70)
        print()
        print("Summary:")
        print(f"  Total Results: {summary['total_results']}")
        print(f"  Topics Searched: {summary['topics_searched']}")
        print(f"  Duration: {summary['duration_seconds']:.2f} seconds")
        print(f"  Output File: {summary['output_file']}")
        print()

        if summary['output_file']:
            print(f"✓ Check the CSV file: {summary['output_file']}")
            print()
            print("Results include content from:")
            print("  - News websites (trend.az, apa.az, report.az, etc.)")
            print("  - Government sites (icta.az, *.gov.az)")
            print("  - Telecom company sites (azercell.com, nar.az, bakcell.az)")
            print("  - Forums, blogs, and other Azerbaijani websites")
            print()
            print("This is MUCH more comprehensive than scraping 3-4 news sites!")

        print()
        print("💡 TIP: Run this daily to monitor the entire Azerbaijani web")
        print("   With 20 queries/day, you stay within the FREE tier (100/day)")
        print("="*70)

        return 0

    except Exception as e:
        print()
        print("="*70)
        print("ERROR DURING WEB SEARCH")
        print("="*70)
        print(f"Error: {e}")
        print()
        print("Common issues:")
        print("  - Google API credentials not configured")
        print("  - API key or Search Engine ID incorrect")
        print("  - Custom Search API not enabled in Google Cloud")
        print("  - Daily quota exceeded (100 searches/day free tier)")
        print()
        print("See GOOGLE_SEARCH_SETUP.md for troubleshooting")
        print("="*70)
        return 1

if __name__ == "__main__":
    sys.exit(main())
