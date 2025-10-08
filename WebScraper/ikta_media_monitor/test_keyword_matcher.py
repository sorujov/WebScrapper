"""
Test Script for AN-KEYW (Keyword Matcher)
==========================================

Tests the keyword matcher with real scraped data.
"""

from src.analyzers.keyword_matcher import KeywordMatcher
from src.utils.logger import setup_logger
from pathlib import Path
import sys

def main():
    print("="*70)
    print("TESTING AN-KEYW (Keyword Matcher Module)")
    print("="*70)
    print()

    # Setup logging
    setup_logger(log_level="INFO", log_dir="logs")

    print("Initializing KeywordMatcher...")
    matcher = KeywordMatcher()

    print(f"Loaded entities: {len(matcher.entities)}")
    for entity_id, entity_data in list(matcher.entities.items())[:5]:
        print(f"  - {entity_data['names'][0]} ({entity_data['category']})")
    print()

    print(f"Loaded keyword categories: {len(matcher.keywords)}")
    for category in matcher.keywords.keys():
        count = len(matcher.keywords[category])
        print(f"  - {category}: {count} keywords")
    print()

    # Test with sample texts
    print("="*70)
    print("TESTING WITH SAMPLE TEXTS")
    print("="*70)
    print()

    test_texts = [
        {
            'name': 'IKTA + Azercell mention',
            'text': 'IKTA Azercell operatoruna qarşı şikayət qəbul etdi. İnternet sürəti problemləri var.'
        },
        {
            'name': 'Tarif + şikayət',
            'text': 'Nar mobile tariflərində bahalaşma oldu. Müştərilər narazıdır və şikayət edirlər.'
        },
        {
            'name': 'Generic tech news',
            'text': 'Yeni texnologiyalar dünyada inkişaf edir. Elektron xidmətlər genişlənir.'
        },
        {
            'name': 'Bakcell coverage',
            'text': 'Bakcell şəbəkəsinin əhatə dairəsi genişlənir. 4G və 5G texnologiyası rayonlara çatır.'
        },
        {
            'name': 'Irrelevant content',
            'text': 'Bakıda hava şəraiti yaxşıdır. Temperatür 20 dərəcədir.'
        }
    ]

    for i, test in enumerate(test_texts, 1):
        print(f"Test {i}: {test['name']}")
        print(f"Text: {test['text'][:80]}...")

        result = matcher.match_text(test['text'])

        print(f"  Confidence Score: {result['confidence_score']:.3f}")
        print(f"  Relevant: {'✓ YES' if result['is_relevant'] else '✗ NO'}")
        print(f"  Entities: {len(result['matched_entities'])}")

        for entity in result['matched_entities']:
            print(f"    - {entity['entity_name']} ({entity['match_count']} matches)")

        if result['matched_keywords']:
            print(f"  Keywords: {sum(kw['count'] for kw in result['matched_keywords'].values())} total")
            for category, data in list(result['matched_keywords'].items())[:3]:
                print(f"    - {category}: {data['keywords'][:3]}")

        print()

    # Test with real CSV files
    print("="*70)
    print("PROCESSING REAL CSV FILES")
    print("="*70)
    print()

    data_dir = Path("data/raw")

    # Find CSV files
    csv_files = list(data_dir.glob("*.csv"))

    if not csv_files:
        print("⚠ No CSV files found in data/raw/")
        print("Please run news or Telegram scrapers first:")
        print("  python test_news_scraper.py")
        print("  python test_telegram_scraper.py")
        return 1

    print(f"Found {len(csv_files)} CSV file(s):")
    for i, csv_file in enumerate(csv_files, 1):
        print(f"  {i}. {csv_file.name}")
    print()

    # Process each CSV
    for csv_file in csv_files:
        print(f"\nProcessing: {csv_file.name}")
        print("-" * 70)

        summary = matcher.process_csv(csv_file)

        if 'error' in summary:
            print(f"✗ Error: {summary['error']}")
            continue

        print(f"  Total input rows: {summary['total_input']}")
        print(f"  Relevant rows: {summary['total_relevant']}")
        print(f"  Relevance rate: {summary['relevance_rate']}%")

        if summary['output_file']:
            print(f"  ✓ Filtered data saved to:")
            print(f"    {summary['output_file']}")

    print()
    print("="*70)
    print("KEYWORD MATCHING TEST COMPLETE!")
    print("="*70)
    print()
    print("Next steps:")
    print("  1. Check filtered CSV files in data/processed/")
    print("  2. Review relevance scores and adjust thresholds if needed")
    print("  3. Proceed to PHASE-2.2 (Sentiment Analysis)")
    print()

    return 0

if __name__ == "__main__":
    sys.exit(main())
