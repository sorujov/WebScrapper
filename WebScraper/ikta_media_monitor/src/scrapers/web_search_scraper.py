"""
Web Search Scraper Module (SC-WEB)
===================================

Searches the entire Azerbaijani web using Google Custom Search API.
Much more comprehensive than scraping a few news websites.

Advantages over traditional scraping:
- Covers entire Azerbaijani web (.az domains)
- Finds content from ALL sources (news, forums, blogs, official sites)
- Google's powerful search algorithms and language processing
- Fresh content (configurable date ranges)
- No website-specific HTML parsing needed
- Reliable and maintained by Google

Requirements:
- Google Custom Search Engine ID (free to create)
- Google API Key (100 searches/day free, then $5 per 1000)

Usage:
    from src.scrapers.web_search_scraper import WebSearchScraper

    scraper = WebSearchScraper()
    results = scraper.search_all_topics()
"""

import requests
import yaml
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path
import csv
import time

from src.utils.logger import get_logger, LogContext
from src.utils.config import Config


class WebSearchScraper:
    """
    Searches Azerbaijani web using Google Custom Search API.
    Finds telecom-related content from across the entire web.
    """

    def __init__(self, config_file: str = "config/web_search_queries.yaml"):
        """
        Initialize web search scraper.

        Args:
            config_file: Path to search queries configuration file
        """
        self.logger = get_logger(__name__)
        self.config = Config()

        # Resolve config file relative to project root when a relative path is provided
        orig_path = Path(config_file)
        if orig_path.is_absolute():
            self.config_file = orig_path
        else:
            try:
                rel = orig_path.relative_to('config')
                self.config_file = self.config.config_dir / rel
            except Exception:
                self.config_file = self.config.config_dir / orig_path

        self.config_file = Path(config_file)


        # Load search queries
        self.search_topics = {}
        self.domains = {}
        self.settings = {}
        self._load_config()

        # Google Custom Search API endpoint
        self.api_url = "https://www.googleapis.com/customsearch/v1"

        # Get API credentials from config
        self.api_key = self.config.google_api_key
        self.search_engine_id = self.config.google_search_engine_id

        # Ensure output directory exists
        self.config.raw_data_dir.mkdir(parents=True, exist_ok=True)

        self.logger.info("WebSearchScraper initialized")

    def _load_config(self) -> None:
        """Load search queries from YAML configuration."""
        try:
            if not self.config_file.exists():
                self.logger.error(f"Configuration file not found: {self.config_file}")
                return

            with open(self.config_file, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)

            self.search_topics = config_data.get('search_topics', {})
            self.domains = config_data.get('domains', {})
            self.settings = config_data.get('settings', {})

            total_queries = sum(
                len(topic['queries']) 
                for topic in self.search_topics.values()
            )

            self.logger.info(
                f"Loaded {len(self.search_topics)} topics with {total_queries} queries"
            )

        except Exception as e:
            self.logger.error(f"Error loading search config: {e}", exc_info=True)

    def _build_site_filter(self) -> str:
        """Build site: filter for Google search."""
        included = self.domains.get('include', [])

        if not included:
            # No filter - search entire web
            return ""

        # Build OR query: site:trend.az OR site:apa.az OR site:*.gov.az
        site_parts = [f"site:{domain}" for domain in included]
        return f"({' OR '.join(site_parts)})"

    def search_query(
        self,
        query: str,
        start_index: int = 1,
        num_results: int = 10
    ) -> Dict:
        """
        Execute a single Google Custom Search query.

        Args:
            query: Search query string
            start_index: Starting result index (1-based)
            num_results: Number of results to return (max 10 per request)

        Returns:
            Dictionary with search results
        """
        try:
            # Check if API credentials are configured
            if not self.api_key or not self.search_engine_id:
                self.logger.error(
                    "Google API credentials not configured. "
                    "Please set GOOGLE_API_KEY and GOOGLE_SEARCH_ENGINE_ID in .env"
                )
                return {'items': []}

            # Build query with site filter
            site_filter = self._build_site_filter()
            full_query = f"{query} {site_filter}".strip() if site_filter else query

            # Build request parameters
            params = {
                'key': self.api_key,
                'cx': self.search_engine_id,
                'q': full_query,
                'lr': f"lang_{self.settings.get('language', 'az')}",
                'gl': self.settings.get('region', 'az'),
                'num': min(num_results, 10),  # Google max is 10
                'start': start_index,
                'safe': self.settings.get('safe_search', 'off'),
            }

            # Add date restriction if configured
            date_restrict = self.settings.get('date_restrict')
            if date_restrict:
                params['dateRestrict'] = date_restrict

            # Make API request
            response = requests.get(
                self.api_url,
                params=params,
                timeout=self.settings.get('timeout', 30)
            )
            response.raise_for_status()

            return response.json()

        except requests.RequestException as e:
            self.logger.error(f"Error executing search query '{query}': {e}")
            return {'items': []}
        except Exception as e:
            self.logger.error(f"Unexpected error in search_query: {e}", exc_info=True)
            return {'items': []}

    def search_topic(self, topic_name: str, topic_config: Dict) -> List[Dict]:
        """
        Search all queries for a specific topic.

        Args:
            topic_name: Name of the topic
            topic_config: Topic configuration with queries

        Returns:
            List of search result dictionaries
        """
        queries = topic_config.get('queries', [])
        priority = topic_config.get('priority', 'medium')

        all_results = []

        self.logger.info(f"Searching topic: {topic_name} ({len(queries)} queries)")

        for query in queries:
            with LogContext(self.logger, f"Searching: {query}", re_raise=False):
                # Execute search
                search_response = self.search_query(
                    query,
                    num_results=self.settings.get('results_per_query', 10)
                )

                # Extract results
                items = search_response.get('items', [])

                for item in items:
                    result = {
                        'topic': topic_name,
                        'priority': priority,
                        'query': query,
                        'title': item.get('title', ''),
                        'url': item.get('link', ''),
                        'snippet': item.get('snippet', ''),
                        'display_link': item.get('displayLink', ''),
                        'published_date': item.get('pagemap', {}).get('metatags', [{}])[0].get('article:published_time'),
                        'scraped_at': datetime.now().isoformat(),
                        'source': 'google_search'
                    }
                    all_results.append(result)

                self.logger.info(f"Found {len(items)} results for: {query}")

                # Rate limiting - be nice to Google API
                time.sleep(1)

        return all_results

    def search_all_topics(self) -> List[Dict]:
        """
        Search all configured topics.

        Returns:
            Combined list of all search results
        """
        all_results = []

        self.logger.info(f"Starting search across {len(self.search_topics)} topics")

        # Sort topics by priority
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}
        sorted_topics = sorted(
            self.search_topics.items(),
            key=lambda x: priority_order.get(x[1].get('priority', 'medium'), 2)
        )

        queries_executed = 0
        max_queries = self.settings.get('api', {}).get('queries_per_run', 20)

        for topic_name, topic_config in sorted_topics:
            # Check if we've hit query limit
            topic_queries = len(topic_config.get('queries', []))
            if queries_executed + topic_queries > max_queries:
                self.logger.warning(
                    f"Approaching query limit ({max_queries}). "
                    f"Stopping after {queries_executed} queries."
                )
                break

            results = self.search_topic(topic_name, topic_config)
            all_results.extend(results)
            queries_executed += topic_queries

        self.logger.info(
            f"Search complete: {len(all_results)} results from {queries_executed} queries"
        )

        return all_results

    def save_to_csv(self, results: List[Dict], filename: Optional[str] = None) -> Path:
        """
        Save search results to CSV file.

        Args:
            results: List of result dictionaries
            filename: Optional custom filename

        Returns:
            Path to saved CSV file
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"web_search_results_{timestamp}.csv"

        filepath = self.config.raw_data_dir / filename

        if not results:
            self.logger.warning("No results to save")
            return filepath

        # Define CSV columns
        fieldnames = ['topic', 'priority', 'query', 'title', 'url', 'snippet',
                     'display_link', 'published_date', 'scraped_at', 'source']

        try:
            # Write with UTF-8-BOM encoding
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(results)

            self.logger.info(f"Saved {len(results)} results to {filepath}")

            # Also save UTF-8 version
            filepath_utf8 = filepath.parent / f"{filepath.stem}_utf8.csv"
            with open(filepath_utf8, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(results)

            return filepath

        except Exception as e:
            self.logger.error(f"Error saving to CSV: {e}", exc_info=True)
            return filepath

    def search_and_save(self) -> Dict:
        """
        Execute searches and save results.

        Returns:
            Summary dictionary
        """
        start_time = datetime.now()

        with LogContext(self.logger, "Complete web search operation"):
            # Execute searches
            results = self.search_all_topics()

            # Save to CSV
            if results:
                filepath = self.save_to_csv(results)
            else:
                filepath = None

            # Calculate duration
            duration = (datetime.now() - start_time).total_seconds()

            summary = {
                'total_results': len(results),
                'topics_searched': len(self.search_topics),
                'duration_seconds': duration,
                'output_file': str(filepath) if filepath else None,
                'timestamp': datetime.now().isoformat()
            }

            self.logger.info(f"Web search complete: {summary}")

            return summary


# Example usage
if __name__ == "__main__":
    from src.utils.logger import setup_logger

    setup_logger(log_level="INFO")

    scraper = WebSearchScraper()
    summary = scraper.search_and_save()

    print(f"\nWeb Search Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")
