"""
Analyzers Package
=================

Analysis modules for processing scraped content:
- AN-KEYW: Keyword matcher for entity and topic detection
- AN-SENT: Sentiment analyzer (Phase 2.2)
"""

from .keyword_matcher import KeywordMatcher

__all__ = ['KeywordMatcher']
