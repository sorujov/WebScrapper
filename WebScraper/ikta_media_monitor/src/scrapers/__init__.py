"""
Scrapers Package
================

Web scraping modules for different platforms:
- SC-NEWS: News websites scraper
- SC-TELE: Telegram scraper (Phase 1.2)
- SC-FB: Facebook scraper (Phase 1.3)
- SC-IG: Instagram scraper (Phase 1.4)
- SC-LNKD: LinkedIn scraper (Phase 1.5)
- SC-TWTR: Twitter/X scraper (Phase 1.6)
"""

from .news_scraper import NewsScraper

__all__ = ['NewsScraper']
