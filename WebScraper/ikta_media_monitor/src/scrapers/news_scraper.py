"""
Compatibility shim: expose `NewsScraper` at `src.scrapers.news_scraper`
This module imports the implementation from `src.scrapers.deprecated.news_scraper`
so that legacy tests and scripts continue to work without changing their imports.
"""
from src.scrapers.deprecated.news_scraper import NewsScraper

__all__ = ['NewsScraper']
