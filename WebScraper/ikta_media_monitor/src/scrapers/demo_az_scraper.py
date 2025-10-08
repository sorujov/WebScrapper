"""Demo Azerbaijani news scraper
--------------------------------

Simple demonstration script that fetches a small list of Azerbaijani
news sites, extracts article links, titles and a short snippet and
saves results to `data/raw/demo_az_scrape.csv`.

This script deliberately uses `requests` + `BeautifulSoup` with the
built-in ``html.parser`` to avoid native dependencies (lxml).

Run with::

    venv/Scripts/python -m src.scrapers.demo_az_scraper

"""
from datetime import datetime, timezone
from pathlib import Path
import csv
import time
import requests
from urllib.parse import urljoin, urlparse
from urllib import robotparser
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import yaml
import re

from bs4 import BeautifulSoup
from src.utils.config import get_config
from src.utils.logger import get_logger


logger = get_logger(__name__)


class DemoAzScraper:
    def __init__(self, sites=None, max_per_site=5):
        self.config = get_config()
        # Load sites from config file if present, otherwise use default list
        self.sites = self._load_sites_from_config() or sites or [
            'https://apa.az',
            'https://trend.az',
        ]
        self.max_per_site = max_per_site
        self.output_dir = self.config.raw_data_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Requests session with retries and backoff
        self.session = requests.Session()
        retries = Retry(total=3, backoff_factor=0.5, status_forcelist=(500, 502, 504))
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)

        # Robots.txt parsers cache
        self._robots_cache = {}

        # Precompiled regexes
        self._skip_href = re.compile(r'^(mailto:|tel:|javascript:|#)')
        self._skip_ext = re.compile(r'\.(jpg|jpeg|png|gif|svg|css|js|pdf|zip|mp4)(?:\?.*)?$')

    def fetch(self, url, timeout=15, site=None):
        try:
            # Check robots
            if site and not self._can_fetch(site, url):
                logger.info(f"Blocked by robots.txt: {url}")
                return None

            resp = self.session.get(url, timeout=timeout, headers={'User-Agent': 'ikta-demo/1.0'})
            resp.raise_for_status()
            return resp
        except Exception as e:
            logger.warning(f"Failed to fetch {url}: {e}")
            return None

    def _load_sites_from_config(self):
        """Load optional demo sites list from `config/demo_sites.yaml`.

        Expected format:
        sites:
          - https://apa.az
          - https://trend.az
        """
        try:
            cfg_file = Path(self.config.config_dir) / 'demo_sites.yaml'
            if not cfg_file.exists():
                return None
            with open(cfg_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            sites = data.get('sites') if isinstance(data, dict) else None
            return sites
        except Exception:
            return None

    def _get_robots_parser(self, site):
        """Return a RobotFileParser for the given site, cached."""
        try:
            if site in self._robots_cache:
                return self._robots_cache[site]

            parsed = urlparse(site)
            robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
            rp = robotparser.RobotFileParser()
            rp.set_url(robots_url)
            try:
                rp.read()
            except Exception:
                # If robots can't be read, assume permissive
                rp = None

            self._robots_cache[site] = rp
            return rp
        except Exception:
            return None

    def _can_fetch(self, site, url):
        rp = self._get_robots_parser(site)
        if not rp:
            return True
        try:
            # Prefer specific user-agent; fall back to '*'
            ua = 'ikta-demo'
            return rp.can_fetch(ua, url) or rp.can_fetch('*', url)
        except Exception:
            return True

    def _get_crawl_delay(self, site):
        rp = self._get_robots_parser(site)
        if not rp:
            return None
        try:
            ua = 'ikta-demo'
            delay = rp.crawl_delay(ua)
            if delay is None:
                delay = rp.crawl_delay('*')
            return delay
        except Exception:
            return None

    def parse_article(self, url):
        resp = self.fetch(url)
        if not resp:
            return None

        soup = BeautifulSoup(resp.content, 'html.parser')

        title_tag = soup.find('h1') or soup.find('title')
        title = title_tag.get_text(strip=True) if title_tag else ''

        # Try common paragraph selectors
        p = soup.find('p')
        snippet = p.get_text(strip=True) if p else ''

        return {'url': url, 'title': title, 'snippet': snippet}

    def collect_links(self, base_url):
        resp = self.fetch(base_url, site=base_url)
        if not resp:
            return []

        soup = BeautifulSoup(resp.content, 'html.parser')
        anchors = soup.find_all('a', href=True)
        links = []
        seen = set()

        for a in anchors:
            href = a['href'].strip()
            if not href or self._skip_href.match(href):
                continue
            # Build absolute url
            abs_url = urljoin(base_url, href)
            # Skip files / different host
            if self._skip_ext.search(abs_url):
                continue

            parsed = urlparse(abs_url)
            if not parsed.netloc.endswith(urlparse(base_url).netloc):
                continue

            if abs_url in seen:
                continue

            text = a.get_text(strip=True)
            # Heuristic: link has some text and length threshold
            if len(text) < 10:
                continue

            links.append(abs_url)
            seen.add(abs_url)

            if len(links) >= self.max_per_site * 3:
                break

        # Return unique links (limit to reasonable number)
        return list(links)[: self.max_per_site]

    def run(self):
        results = []

        for site in self.sites:
            logger.info(f"Collecting links from {site}")
            # Respect crawl-delay if provided by robots
            crawl = self._get_crawl_delay(site) or 1
            links = self.collect_links(site)
            logger.info(f"Found {len(links)} candidate links on {site}")

            for link in links[: self.max_per_site]:
                time.sleep(crawl)
                article = self.parse_article(link)
                if article:
                    results.append({
                        'source': site,
                        'url': article['url'],
                        'title': article['title'],
                        'snippet': article['snippet'],
                        'scraped_at': datetime.now(timezone.utc).isoformat(),
                    })

        # Save CSV
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        out_file = self.output_dir / f"demo_az_scrape_{timestamp}.csv"

        if results:
            with open(out_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=['source', 'url', 'title', 'snippet', 'scraped_at'])
                writer.writeheader()
                writer.writerows(results)

            logger.info(f"Saved {len(results)} articles to {out_file}")
        else:
            logger.warning("No articles scraped")


def main():
    scraper = DemoAzScraper()
    scraper.run()

    # Example: print output files in the raw dir (helpful after run)
    try:
        files = list(scraper.output_dir.glob('demo_az_scrape_*.csv'))
        if files:
            logger.info(f"Latest demo file: {files[-1]}")
    except Exception:
        pass


if __name__ == '__main__':
    main()
