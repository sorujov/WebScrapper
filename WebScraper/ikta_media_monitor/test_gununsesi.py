# Test script for gununsesi.info specifically
import requests
from src.utils.config import Config
from src.utils.logger import get_logger

config = Config()
logger = get_logger(__name__)

# Direct search for gununsesi.info
api_url = "https://www.googleapis.com/customsearch/v1"

test_queries = [
    "site:gununsesi.info İKTA",
    "site:gununsesi.info Aztelekom",
    "site:gununsesi.info tarif",
    "site:gununsesi.info internet",
]

print("Testing gununsesi.info direct search...")
print("="*70)

for query in test_queries:
    params = {
        'key': config.google_api_key,
        'cx': config.google_search_engine_id,
        'q': query,
        'lr': 'lang_az',
        'gl': 'az',
        'num': 10,
    }

    response = requests.get(api_url, params=params)
    data = response.json()

    items = data.get('items', [])
    print(f"\nQuery: {query}")
    print(f"Results: {len(items)}")

    for item in items[:3]:
        print(f"  - {item['title'][:60]}...")
        print(f"    {item['link']}")

print("\n" + "="*70)
