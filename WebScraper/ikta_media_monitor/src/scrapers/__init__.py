"""
Scrapers Package
================

Active scrapers:
- SC-WEB: Google Custom Search
- SC-TELE: Telegram channels
"""

from .web_search_scraper import WebSearchScraper
from .telegram_scraper import TelegramScraper

__all__ = ['WebSearchScraper', 'TelegramScraper']

