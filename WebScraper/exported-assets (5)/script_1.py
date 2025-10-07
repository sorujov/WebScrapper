
# ============================================================================
# 4. src/__init__.py
# ============================================================================
src_init = '''"""
IKTA Media Monitor - Source Package
====================================

Main package for IKTA Media Monitoring System.
Monitors Azerbaijani digital media for mentions of IKTA and regulated entities.

Author: IKTA Statistics Unit
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "IKTA Statistics Unit"
'''

with open('src__init__.py', 'w', encoding='utf-8') as f:
    f.write(src_init)
print("✓ src/__init__.py created")

# ============================================================================
# 5. src/utils/__init__.py
# ============================================================================
utils_init = '''"""
Utilities Package
=================

Core utilities for IKTA Media Monitor:
- Configuration management (UT-CONF)
- Logging system (UT-LOG)
- Visualization tools (VZ-CHART)
- Scheduler (UT-SCHED)
"""

from .config import Config
from .logger import setup_logger, get_logger

__all__ = ['Config', 'setup_logger', 'get_logger']
'''

with open('src_utils__init__.py', 'w', encoding='utf-8') as f:
    f.write(utils_init)
print("✓ src/utils/__init__.py created")

# ============================================================================
# 6. src/utils/config.py (UT-CONF)
# ============================================================================
config_module = '''"""
Configuration Manager (UT-CONF)
================================

Centralized configuration management for IKTA Media Monitor.
Loads settings from environment variables and provides type-safe access.

Usage:
    from src.utils.config import Config
    
    config = Config()
    api_key = config.openai_api_key
    email = config.email_sender
"""

import os
from typing import List, Optional
from pathlib import Path
from dotenv import load_dotenv


class Config:
    """
    Configuration manager for IKTA Media Monitor.
    
    Loads configuration from .env file and provides typed access to settings.
    Validates required configurations on initialization.
    """
    
    def __init__(self, env_file: str = ".env"):
        """
        Initialize configuration.
        
        Args:
            env_file: Path to .env file (default: ".env")
            
        Raises:
            ValueError: If required configuration is missing
        """
        # Load environment variables
        env_path = Path(env_file)
        if env_path.exists():
            load_dotenv(env_path)
        else:
            print(f"Warning: {env_file} not found. Using system environment variables.")
        
        # Validate required configurations
        self._validate_config()
    
    # ========================================================================
    # OpenAI Configuration
    # ========================================================================
    
    @property
    def openai_api_key(self) -> str:
        """OpenAI API key for sentiment analysis."""
        return os.getenv("OPENAI_API_KEY", "")
    
    @property
    def openai_model(self) -> str:
        """OpenAI model to use (default: gpt-4o-mini)."""
        return os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    @property
    def openai_max_tokens(self) -> int:
        """Maximum tokens for OpenAI responses."""
        return int(os.getenv("OPENAI_MAX_TOKENS", "10"))
    
    @property
    def openai_temperature(self) -> float:
        """Temperature for OpenAI API (0 = deterministic)."""
        return float(os.getenv("OPENAI_TEMPERATURE", "0"))
    
    # ========================================================================
    # Email Configuration
    # ========================================================================
    
    @property
    def email_sender(self) -> str:
        """Email address for sending reports."""
        return os.getenv("EMAIL_SENDER", "")
    
    @property
    def email_password(self) -> str:
        """Email password or app-specific password."""
        return os.getenv("EMAIL_PASSWORD", "")
    
    @property
    def email_recipients(self) -> List[str]:
        """List of email recipients."""
        recipients_str = os.getenv("EMAIL_RECIPIENTS", "")
        return [email.strip() for email in recipients_str.split(",") if email.strip()]
    
    @property
    def email_smtp_server(self) -> str:
        """SMTP server address."""
        return os.getenv("EMAIL_SMTP_SERVER", "smtp.office365.com")
    
    @property
    def email_smtp_port(self) -> int:
        """SMTP server port."""
        return int(os.getenv("EMAIL_SMTP_PORT", "587"))
    
    # ========================================================================
    # Telegram Configuration
    # ========================================================================
    
    @property
    def telegram_api_id(self) -> Optional[str]:
        """Telegram API ID."""
        return os.getenv("TELEGRAM_API_ID")
    
    @property
    def telegram_api_hash(self) -> Optional[str]:
        """Telegram API hash."""
        return os.getenv("TELEGRAM_API_HASH")
    
    @property
    def telegram_phone(self) -> Optional[str]:
        """Telegram phone number."""
        return os.getenv("TELEGRAM_PHONE")
    
    # ========================================================================
    # Social Media Configuration
    # ========================================================================
    
    @property
    def linkedin_email(self) -> Optional[str]:
        """LinkedIn account email."""
        return os.getenv("LINKEDIN_EMAIL")
    
    @property
    def linkedin_password(self) -> Optional[str]:
        """LinkedIn account password."""
        return os.getenv("LINKEDIN_PASSWORD")
    
    @property
    def twitter_bearer_token(self) -> Optional[str]:
        """Twitter/X Bearer token."""
        return os.getenv("TWITTER_BEARER_TOKEN")
    
    @property
    def facebook_access_token(self) -> Optional[str]:
        """Facebook access token."""
        return os.getenv("FACEBOOK_ACCESS_TOKEN")
    
    @property
    def instagram_username(self) -> Optional[str]:
        """Instagram username."""
        return os.getenv("INSTAGRAM_USERNAME")
    
    @property
    def instagram_password(self) -> Optional[str]:
        """Instagram password."""
        return os.getenv("INSTAGRAM_PASSWORD")
    
    # ========================================================================
    # Application Settings
    # ========================================================================
    
    @property
    def app_name(self) -> str:
        """Application name."""
        return os.getenv("APP_NAME", "IKTA Media Monitor")
    
    @property
    def app_version(self) -> str:
        """Application version."""
        return os.getenv("APP_VERSION", "1.0.0")
    
    @property
    def environment(self) -> str:
        """Environment (development/production)."""
        return os.getenv("ENVIRONMENT", "development")
    
    @property
    def debug_mode(self) -> bool:
        """Debug mode flag."""
        return os.getenv("DEBUG_MODE", "False").lower() == "true"
    
    # ========================================================================
    # Logging Configuration
    # ========================================================================
    
    @property
    def log_level(self) -> str:
        """Logging level (DEBUG/INFO/WARNING/ERROR/CRITICAL)."""
        return os.getenv("LOG_LEVEL", "INFO")
    
    @property
    def log_max_size_mb(self) -> int:
        """Maximum log file size in MB."""
        return int(os.getenv("LOG_MAX_SIZE_MB", "10"))
    
    @property
    def log_backup_count(self) -> int:
        """Number of backup log files to keep."""
        return int(os.getenv("LOG_BACKUP_COUNT", "5"))
    
    # ========================================================================
    # Scraping Configuration
    # ========================================================================
    
    @property
    def scraping_delay(self) -> float:
        """Delay between scraping requests in seconds."""
        return float(os.getenv("SCRAPING_DELAY_SECONDS", "2"))
    
    @property
    def max_retries(self) -> int:
        """Maximum number of retry attempts for failed requests."""
        return int(os.getenv("MAX_RETRIES", "3"))
    
    @property
    def request_timeout(self) -> int:
        """Request timeout in seconds."""
        return int(os.getenv("REQUEST_TIMEOUT", "30"))
    
    # ========================================================================
    # Data Storage Paths
    # ========================================================================
    
    @property
    def data_dir(self) -> Path:
        """Root data directory."""
        return Path(os.getenv("DATA_DIR", "data"))
    
    @property
    def raw_data_dir(self) -> Path:
        """Raw scraped data directory."""
        return Path(os.getenv("RAW_DATA_DIR", "data/raw"))
    
    @property
    def processed_data_dir(self) -> Path:
        """Processed data directory."""
        return Path(os.getenv("PROCESSED_DATA_DIR", "data/processed"))
    
    @property
    def archive_data_dir(self) -> Path:
        """Archive data directory."""
        return Path(os.getenv("ARCHIVE_DATA_DIR", "data/archive"))
    
    @property
    def reports_dir(self) -> Path:
        """Reports output directory."""
        return Path(os.getenv("REPORTS_DIR", "reports"))
    
    @property
    def database_path(self) -> Path:
        """SQLite database path (future use)."""
        return Path(os.getenv("DATABASE_PATH", "data/processed/ikta_monitor.db"))
    
    # ========================================================================
    # Scheduler Configuration
    # ========================================================================
    
    @property
    def daily_run_time(self) -> str:
        """Daily scheduled run time (HH:MM format)."""
        return os.getenv("DAILY_RUN_TIME", "08:00")
    
    @property
    def timezone(self) -> str:
        """Timezone for scheduling."""
        return os.getenv("TIMEZONE", "Asia/Baku")
    
    # ========================================================================
    # Rate Limiting
    # ========================================================================
    
    @property
    def max_requests_per_minute(self) -> int:
        """Maximum requests per minute for scrapers."""
        return int(os.getenv("MAX_REQUESTS_PER_MINUTE", "30"))
    
    @property
    def openai_max_requests_per_day(self) -> int:
        """Maximum OpenAI API requests per day."""
        return int(os.getenv("OPENAI_MAX_REQUESTS_PER_DAY", "1000"))
    
    # ========================================================================
    # Validation
    # ========================================================================
    
    def _validate_config(self) -> None:
        """
        Validate required configuration settings.
        
        Raises:
            ValueError: If required configuration is missing
        """
        required_fields = {
            "OPENAI_API_KEY": self.openai_api_key,
            "EMAIL_SENDER": self.email_sender,
            "EMAIL_PASSWORD": self.email_password,
        }
        
        missing_fields = [
            field for field, value in required_fields.items() 
            if not value
        ]
        
        if missing_fields and not self.debug_mode:
            raise ValueError(
                f"Missing required configuration: {', '.join(missing_fields)}\\n"
                f"Please create .env file from .env.template and fill in values."
            )
    
    def ensure_directories(self) -> None:
        """Create all required directories if they don't exist."""
        directories = [
            self.data_dir,
            self.raw_data_dir,
            self.processed_data_dir,
            self.archive_data_dir,
            self.reports_dir,
            self.reports_dir / "daily",
            self.reports_dir / "visualizations",
            Path("logs"),
            Path("logs/scrapers"),
            Path("logs/errors"),
            Path("logs/sentiment"),
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def get_config_summary(self) -> dict:
        """
        Get a summary of current configuration (excluding sensitive data).
        
        Returns:
            Dictionary with non-sensitive configuration values
        """
        return {
            "app_name": self.app_name,
            "app_version": self.app_version,
            "environment": self.environment,
            "debug_mode": self.debug_mode,
            "log_level": self.log_level,
            "openai_model": self.openai_model,
            "timezone": self.timezone,
            "daily_run_time": self.daily_run_time,
            "max_retries": self.max_retries,
            "scraping_delay": self.scraping_delay,
        }


# Example usage
if __name__ == "__main__":
    config = Config()
    print("Configuration loaded successfully!")
    print("\\nConfiguration Summary:")
    for key, value in config.get_config_summary().items():
        print(f"  {key}: {value}")
'''

with open('config.py', 'w', encoding='utf-8') as f:
    f.write(config_module)
print("✓ src/utils/config.py (UT-CONF) created")

print("\nPhase continues...")
