"""
Keyword Matcher Module (AN-KEYW)
=================================

Filters scraped content for relevant mentions of IKTA, telecom companies,
and related keywords in Azerbaijani language.

Scoring system:
- Entity match (IKTA, Azercell, etc.): 2 points
- Keyword match (internet, tarif, etc.): 1 point
- Minimum confidence score: configurable threshold

Usage:
    from src.analyzers.keyword_matcher import KeywordMatcher

    matcher = KeywordMatcher()
    filtered_data = matcher.filter_data(articles)
"""

import yaml
import re
from typing import List, Dict, Optional, Set
from pathlib import Path
from datetime import datetime
import csv
import pandas as pd

from src.utils.logger import get_logger, LogContext
from src.utils.config import Config


class KeywordMatcher:
    """
    Matches content against configured entities and keywords.
    Filters data for relevant telecom and IKTA mentions.
    """

    def __init__(self, config_file: str = "config/keywords.yaml"):
        """
        Initialize keyword matcher.

        Args:
            config_file: Path to keywords configuration file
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


        # Load keywords configuration
        self.entities = {}
        self.keywords = {}
        self.settings = {}
        self._load_keywords()

        # Compile regex patterns for efficiency
        self._compile_patterns()

        self.logger.info("KeywordMatcher initialized")

    def _load_keywords(self) -> None:
        """Load keywords and entities from YAML configuration."""
        try:
            if not self.config_file.exists():
                self.logger.error(f"Configuration file not found: {self.config_file}")
                return

            with open(self.config_file, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)

            self.entities = config_data.get('entities', {})
            self.keywords = config_data.get('keywords', {})
            self.settings = config_data.get('settings', {})

            entity_count = len(self.entities)
            keyword_count = sum(len(kws) for kws in self.keywords.values())

            self.logger.info(
                f"Loaded {entity_count} entities and {keyword_count} keywords"
            )

        except Exception as e:
            self.logger.error(f"Error loading keywords config: {e}", exc_info=True)

    def _compile_patterns(self) -> None:
        """Compile regex patterns for efficient matching."""
        self.entity_patterns = {}
        self.keyword_patterns = {}

        flags = re.IGNORECASE if not self.settings.get('case_sensitive', False) else 0

        # Compile entity patterns
        for entity_id, entity_data in self.entities.items():
            patterns = []

            # Add main names
            for name in entity_data.get('names', []):
                # Word boundary matching for exact entity names
                pattern = r'\b' + re.escape(name) + r'\b'
                patterns.append(pattern)

            # Add aliases
            for alias in entity_data.get('aliases', []):
                pattern = r'\b' + re.escape(alias) + r'\b'
                patterns.append(pattern)

            if patterns:
                combined = '|'.join(patterns)
                self.entity_patterns[entity_id] = re.compile(combined, flags)

        # Compile keyword patterns by category
        for category, keyword_list in self.keywords.items():
            patterns = []
            for keyword in keyword_list:
                # More flexible matching for keywords
                pattern = re.escape(keyword)
                patterns.append(pattern)

            if patterns:
                combined = '|'.join(patterns)
                self.keyword_patterns[category] = re.compile(combined, flags)

        self.logger.info(
            f"Compiled {len(self.entity_patterns)} entity patterns and "
            f"{len(self.keyword_patterns)} keyword category patterns"
        )

    def match_text(self, text: str) -> Dict:
        """
        Match text against entities and keywords.

        Args:
            text: Text to analyze

        Returns:
            Dictionary with match results and confidence score
        """
        if not text:
            return {
                'matched_entities': [],
                'matched_keywords': {},
                'total_matches': 0,
                'confidence_score': 0.0,
                'is_relevant': False
            }

        matched_entities = []
        matched_keywords = {}
        entity_score = 0.0
        keyword_score = 0.0

        # Match entities
        for entity_id, pattern in self.entity_patterns.items():
            matches = pattern.findall(text)
            if matches:
                entity_data = self.entities[entity_id]
                matched_entities.append({
                    'entity_id': entity_id,
                    'entity_name': entity_data.get('names', [''])[0],
                    'category': entity_data.get('category', 'unknown'),
                    'priority': entity_data.get('priority', 'medium'),
                    'match_count': len(matches),
                    'matches': list(set(matches))[:5]  # Unique matches, max 5
                })
                entity_score += len(matches) * self.settings.get('entity_weight', 2.0)

        # Match keywords by category
        for category, pattern in self.keyword_patterns.items():
            matches = pattern.findall(text)
            if matches:
                unique_matches = list(set(matches))
                matched_keywords[category] = {
                    'count': len(matches),
                    'keywords': unique_matches[:10]  # Max 10 unique keywords
                }
                keyword_score += len(matches) * self.settings.get('keyword_weight', 1.0)

        # Calculate total score and confidence
        total_score = entity_score + keyword_score
        total_matches = len(matched_entities) + sum(
            kw['count'] for kw in matched_keywords.values()
        )

        # Normalize confidence score (0-1)
        # More matches = higher confidence, with diminishing returns
        confidence_score = min(1.0, total_score / (total_score + 10))

        # Determine relevance
        min_confidence = self.settings.get('min_confidence_score', 0.3)
        is_relevant = (
            confidence_score >= min_confidence and
            (len(matched_entities) > 0 or total_matches >= self.settings.get('min_keyword_matches', 1))
        )

        return {
            'matched_entities': matched_entities,
            'matched_keywords': matched_keywords,
            'total_matches': total_matches,
            'entity_score': entity_score,
            'keyword_score': keyword_score,
            'confidence_score': round(confidence_score, 3),
            'is_relevant': is_relevant
        }

    def filter_articles(self, articles: List[Dict]) -> List[Dict]:
        """
        Filter articles for relevance.

        Args:
            articles: List of article dictionaries

        Returns:
            List of relevant articles with match data
        """
        relevant_articles = []

        self.logger.info(f"Filtering {len(articles)} articles...")

        for article in articles:
            # Combine title and content for matching
            text_parts = []

            if article.get('title'):
                text_parts.append(article['title'])
            if article.get('text'):
                text_parts.append(article['text'])
            if article.get('content_preview'):
                text_parts.append(article['content_preview'])

            text = ' '.join(text_parts)

            # Match against keywords
            match_result = self.match_text(text)

            if match_result['is_relevant']:
                # Add match data to article
                article_with_matches = article.copy()
                article_with_matches['keyword_analysis'] = match_result
                relevant_articles.append(article_with_matches)

        self.logger.info(
            f"Found {len(relevant_articles)} relevant articles "
            f"({len(relevant_articles)/len(articles)*100:.1f}%)"
        )

        return relevant_articles

    def process_csv(self, input_file: Path, output_file: Optional[Path] = None) -> Dict:
        """
        Process a CSV file and filter for relevant content.

        Args:
            input_file: Path to input CSV file
            output_file: Path to output CSV file (auto-generated if None)

        Returns:
            Summary dictionary
        """
        try:
            # Read CSV
            df = pd.read_csv(input_file, encoding='utf-8-sig')
            original_count = len(df)

            self.logger.info(f"Processing {original_count} rows from {input_file}")

            # Convert to list of dicts
            articles = df.to_dict('records')

            # Filter for relevance
            filtered_articles = self.filter_articles(articles)

            if not filtered_articles:
                self.logger.warning("No relevant articles found")
                return {
                    'input_file': str(input_file),
                    'output_file': None,
                    'total_input': original_count,
                    'total_relevant': 0,
                    'relevance_rate': 0.0
                }

            # Create output dataframe
            filtered_df = pd.DataFrame(filtered_articles)

            # Generate output filename if not provided
            if output_file is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                output_file = (
                    self.config.processed_data_dir / 
                    f"filtered_{input_file.stem}_{timestamp}.csv"
                )

            # Ensure output directory exists
            output_file.parent.mkdir(parents=True, exist_ok=True)

            # Save filtered data
            filtered_df.to_csv(output_file, index=False, encoding='utf-8-sig')

            self.logger.info(f"Saved {len(filtered_articles)} relevant articles to {output_file}")

            return {
                'input_file': str(input_file),
                'output_file': str(output_file),
                'total_input': original_count,
                'total_relevant': len(filtered_articles),
                'relevance_rate': round(len(filtered_articles) / original_count * 100, 2)
            }

        except Exception as e:
            self.logger.error(f"Error processing CSV: {e}", exc_info=True)
            return {
                'error': str(e),
                'input_file': str(input_file)
            }

    def get_statistics(self, articles: List[Dict]) -> Dict:
        """
        Get statistics about matched entities and keywords.

        Args:
            articles: List of articles with keyword analysis

        Returns:
            Statistics dictionary
        """
        stats = {
            'total_articles': len(articles),
            'entity_mentions': {},
            'keyword_categories': {},
            'high_confidence': 0,
            'medium_confidence': 0,
            'low_confidence': 0
        }

        for article in articles:
            analysis = article.get('keyword_analysis', {})
            confidence = analysis.get('confidence_score', 0)

            # Count confidence levels
            if confidence >= 0.7:
                stats['high_confidence'] += 1
            elif confidence >= 0.5:
                stats['medium_confidence'] += 1
            else:
                stats['low_confidence'] += 1

            # Count entity mentions
            for entity in analysis.get('matched_entities', []):
                entity_name = entity['entity_name']
                if entity_name not in stats['entity_mentions']:
                    stats['entity_mentions'][entity_name] = 0
                stats['entity_mentions'][entity_name] += entity['match_count']

            # Count keyword categories
            for category, data in analysis.get('matched_keywords', {}).items():
                if category not in stats['keyword_categories']:
                    stats['keyword_categories'][category] = 0
                stats['keyword_categories'][category] += data['count']

        return stats


# Example usage
if __name__ == "__main__":
    from src.utils.logger import setup_logger

    setup_logger(log_level="INFO")

    matcher = KeywordMatcher()

    # Test with sample text
    sample_text = """
    IKTA Azercell operatoruna qarşı şikayət qəbul etdi. 
    İnternet sürəti və tarif məsələləri ilə bağlı müraciətlər daxil olub.
    """

    result = matcher.match_text(sample_text)

    print("\nKeyword Matching Test:")
    print(f"  Confidence Score: {result['confidence_score']}")
    print(f"  Is Relevant: {result['is_relevant']}")
    print(f"  Matched Entities: {len(result['matched_entities'])}")
    print(f"  Matched Keywords: {len(result['matched_keywords'])}")
