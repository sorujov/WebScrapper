"""
News Scraper Module (SC-NEWS)
==============================

Scrapes Azerbaijani news websites for articles mentioning IKTA and telecom entities.
Fixed version with proper UTF-8-BOM encoding for Azerbaijani characters.

Usage:
    from src.scrapers.news_scraper import NewsScraper

    scraper = NewsScraper()
    articles = scraper.scrape_all_sources()
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from datetime import datetime
import time
from pathlib import Path
import yaml
import csv
from urllib.parse import urljoin, urlparse
import chardet

from src.utils.logger import get_logger, LogContext
from src.utils.config import Config


class NewsScraper:
    """
    Scrapes news articles from configured Azerbaijani news websites.
    Extracts title, content, author, date, and URL.
    """

    def __init__(self, config_file: str = "config/news_sources.yaml"):
        """
        Initialize news scraper.

        Args:
            config_file: Path to news sources configuration file
        """
        self.logger = get_logger(__name__)
        self.config = Config()
        self.config_file = Path(config_file)

        # Load news sources configuration
        self.sources = self._load_sources()

        # Setup session with headers
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'az,en-US;q=0.7,en;q=0.3',
            'Accept-Charset': 'utf-8',
        })

        # Ensure output directory exists
        self.config.raw_data_dir.mkdir(parents=True, exist_ok=True)

        self.logger.info("NewsScraper initialized")

    def _load_sources(self) -> List[Dict]:
        """Load news sources from YAML configuration file."""
        try:
            if not self.config_file.exists():
                self.logger.warning(f"Configuration file not found: {self.config_file}")
                return []

            with open(self.config_file, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)

            sources = config_data.get('sources', [])
            enabled_sources = [s for s in sources if s.get('enabled', True)]

            self.logger.info(f"Loaded {len(enabled_sources)} news sources")
            return enabled_sources

        except Exception as e:
            self.logger.error(f"Error loading news sources config: {e}", exc_info=True)
            return []

    def scrape_source(self, source: Dict) -> List[Dict]:
        """
        Scrape articles from a single news source.

        Args:
            source: Source configuration dictionary

        Returns:
            List of article dictionaries
        """
        source_name = source.get('name', 'Unknown')
        source_url = source.get('url', '')

        with LogContext(self.logger, f"Scraping {source_name}"):
            try:
                # Fetch the homepage
                response = self._make_request(source_url)
                if not response:
                    return []

                # Parse HTML with proper encoding handling
                soup = BeautifulSoup(response.content, 'html.parser', from_encoding=response.encoding)

                # Extract articles
                articles = self._extract_articles(soup, source)

                self.logger.info(f"Found {len(articles)} articles from {source_name}")

                # Add delay between sources
                time.sleep(self.config.scraping_delay)

                return articles

            except Exception as e:
                self.logger.error(f"Error scraping {source_name}: {e}", exc_info=True)
                return []

    def _make_request(self, url: str, retries: int = 3) -> Optional[requests.Response]:
        """
        Make HTTP request with retry logic and proper encoding handling.

        Args:
            url: URL to request
            retries: Number of retry attempts

        Returns:
            Response object or None if failed
        """
        for attempt in range(retries):
            try:
                response = self.session.get(
                    url,
                    timeout=self.config.request_timeout
                )
                response.raise_for_status()
                
                # Improve encoding detection for Azerbaijani websites
                if response.encoding is None or response.encoding.lower() in ['iso-8859-1', 'ascii']:
                    # Try to detect encoding from content
                    detected = chardet.detect(response.content)
                    if detected['encoding'] and detected['confidence'] > 0.7:
                        response.encoding = detected['encoding']
                        self.logger.debug(f"Detected encoding: {detected['encoding']} (confidence: {detected['confidence']})")
                    else:
                        # Default to UTF-8 for Azerbaijani sites
                        response.encoding = 'utf-8'
                        self.logger.debug("Using UTF-8 encoding as fallback")
                else:
                    self.logger.debug(f"Using response encoding: {response.encoding}")
                
                return response

            except requests.RequestException as e:
                self.logger.warning(f"Request attempt {attempt + 1} failed for {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    self.logger.error(f"All retries exhausted for {url}")
                    return None

    def _extract_articles(self, soup: BeautifulSoup, source: Dict) -> List[Dict]:
        """
        Extract article data from parsed HTML.

        Args:
            soup: BeautifulSoup object
            source: Source configuration

        Returns:
            List of article dictionaries
        """
        articles = []
        source_name = source.get('name', 'Unknown')
        source_url = source.get('url', '')
        selectors = source.get('selectors', {})

        # Find article containers
        article_selector = selectors.get('article_list', 'article')
        article_elements = soup.select(article_selector)

        if not article_elements:
            # Try alternative selectors
            article_elements = soup.find_all(['article', 'div'], class_=lambda x: x and 'news' in x.lower() if x else False)

        self.logger.debug(f"Found {len(article_elements)} article elements")

        for element in article_elements[:50]:  # Limit to 50 articles per source
            try:
                article = self._parse_article_element(element, source)
                if article and article.get('title'):
                    articles.append(article)
            except Exception as e:
                self.logger.debug(f"Error parsing article element: {e}")
                continue

        return articles

    def _parse_article_element(self, element, source: Dict) -> Optional[Dict]:
        """
        Parse a single article element.

        Args:
            element: BeautifulSoup element
            source: Source configuration

        Returns:
            Article dictionary or None
        """
        selectors = source.get('selectors', {})
        source_url = source.get('url', '')

        # Extract title
        title_element = element.select_one(selectors.get('title', 'h2, h3'))
        if not title_element:
            title_element = element.find(['h1', 'h2', 'h3', 'h4'])

        title = self._clean_text(title_element.get_text(strip=True)) if title_element else None

        if not title:
            return None

        # Extract link
        link_element = element.select_one(selectors.get('link', 'a'))
        if not link_element:
            link_element = element.find('a', href=True)

        url = None
        if link_element and link_element.get('href'):
            url = urljoin(source_url, link_element['href'])

        # Extract date
        date_element = element.select_one(selectors.get('date', 'time, span.date'))
        date_str = self._clean_text(date_element.get_text(strip=True)) if date_element else None

        # Extract snippet/summary
        content_preview = self._clean_text(element.get_text(strip=True)[:300])

        article = {
            'source': source.get('name', 'Unknown'),
            'title': title,
            'url': url,
            'date_str': date_str,
            'content_preview': content_preview,
            'scraped_at': datetime.now().isoformat(),
            'language': source.get('language', 'az')
        }

        return article

    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text, handling encoding issues for Azerbaijani characters.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned and normalized text
        """
        if not text:
            return ""
        
        # Normalize whitespace
        text = ' '.join(text.split())
        
        # Try to fix common encoding issues for Azerbaijani text
        try:
            # If text appears to be double-encoded, try to fix it
            if any(char in text for char in ['√', '…', 'ô', 'ñ', 'ü', 'ß', 'İ', 'ə']):
                # Try to decode as windows-1254 (Turkish/Azerbaijani encoding) then encode as UTF-8
                try:
                    text = text.encode('latin1').decode('windows-1254')
                except (UnicodeDecodeError, UnicodeEncodeError):
                    # If that fails, try other common encodings
                    try:
                        text = text.encode('latin1').decode('utf-8')
                    except (UnicodeDecodeError, UnicodeEncodeError):
                        pass  # Keep original text if no encoding fixes work
        except Exception:
            pass  # Keep original text if cleaning fails
        
        return text.strip()

    def scrape_all_sources(self) -> List[Dict]:
        """
        Scrape all enabled news sources.

        Returns:
            Combined list of articles from all sources
        """
        all_articles = []

        self.logger.info(f"Starting scrape of {len(self.sources)} news sources")

        for source in self.sources:
            articles = self.scrape_source(source)
            all_articles.extend(articles)

        self.logger.info(f"Total articles scraped: {len(all_articles)}")

        return all_articles

    def save_to_csv(self, articles: List[Dict], filename: Optional[str] = None) -> Path:
        """
        Save scraped articles to CSV file with proper UTF-8-BOM encoding.

        Args:
            articles: List of article dictionaries
            filename: Optional custom filename

        Returns:
            Path to saved CSV file
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"news_articles_{timestamp}.csv"

        filepath = self.config.raw_data_dir / filename

        if not articles:
            self.logger.warning("No articles to save")
            return filepath

        # Define CSV columns
        fieldnames = ['source', 'title', 'url', 'date_str', 'content_preview', 
                     'scraped_at', 'language']

        try:
            # Write with UTF-8-BOM encoding (ensures Excel opens correctly)
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(articles)

            self.logger.info(f"Saved {len(articles)} articles to {filepath}")

            # Also save a UTF-8 version (without BOM) for programming
            filepath_utf8 = filepath.parent / f"{filepath.stem}_utf8.csv"
            with open(filepath_utf8, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(articles)

            self.logger.info(f"Also saved UTF-8 version to {filepath_utf8}")

            return filepath

        except Exception as e:
            self.logger.error(f"Error saving to CSV: {e}", exc_info=True)
            return filepath

    def scrape_and_save(self) -> Dict:
        """
        Scrape all sources and save to CSV.

        Returns:
            Summary dictionary with results
        """
        start_time = datetime.now()

        with LogContext(self.logger, "Complete news scraping operation"):
            # Scrape articles
            articles = self.scrape_all_sources()

            # Save to CSV
            if articles:
                filepath = self.save_to_csv(articles)
            else:
                filepath = None

            # Calculate duration
            duration = (datetime.now() - start_time).total_seconds()

            summary = {
                'total_articles': len(articles),
                'sources_scraped': len(self.sources),
                'duration_seconds': duration,
                'output_file': str(filepath) if filepath else None,
                'timestamp': datetime.now().isoformat()
            }

            self.logger.info(f"Scraping complete: {summary}")

            return summary


# Example usage
if __name__ == "__main__":
    scraper = NewsScraper()
    summary = scraper.scrape_and_save()
    print(f"\nScraping Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")
