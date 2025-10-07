
# ============================================================================
# 7. src/utils/logger.py (UT-LOG)
# ============================================================================
logger_module = '''"""
Logging System (UT-LOG)
=======================

Centralized logging system for IKTA Media Monitor.
Provides structured logging with color-coded console output and file rotation.

Usage:
    from src.utils.logger import get_logger
    
    logger = get_logger(__name__)
    logger.info("Scraping started")
    logger.error("Failed to connect", exc_info=True)
"""

import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from datetime import datetime
from typing import Optional
import colorlog


class LoggerManager:
    """
    Manages loggers for different modules with consistent formatting.
    Implements singleton pattern to ensure consistent logging configuration.
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._loggers = {}
            self._log_dir = Path("logs")
            self._log_level = logging.INFO
            self._max_bytes = 10 * 1024 * 1024  # 10 MB
            self._backup_count = 5
            self._initialized = True
    
    def configure(
        self,
        log_level: str = "INFO",
        log_dir: str = "logs",
        max_size_mb: int = 10,
        backup_count: int = 5
    ) -> None:
        """
        Configure global logging settings.
        
        Args:
            log_level: Logging level (DEBUG/INFO/WARNING/ERROR/CRITICAL)
            log_dir: Directory for log files
            max_size_mb: Maximum log file size in MB
            backup_count: Number of backup files to keep
        """
        self._log_level = getattr(logging, log_level.upper(), logging.INFO)
        self._log_dir = Path(log_dir)
        self._max_bytes = max_size_mb * 1024 * 1024
        self._backup_count = backup_count
        
        # Create log directories
        self._log_dir.mkdir(parents=True, exist_ok=True)
        (self._log_dir / "scrapers").mkdir(exist_ok=True)
        (self._log_dir / "errors").mkdir(exist_ok=True)
        (self._log_dir / "sentiment").mkdir(exist_ok=True)
    
    def get_logger(
        self,
        name: str,
        log_file: Optional[str] = None,
        console_output: bool = True
    ) -> logging.Logger:
        """
        Get or create a logger with specified configuration.
        
        Args:
            name: Logger name (typically __name__ of the module)
            log_file: Optional specific log file name
            console_output: Whether to output to console (default: True)
            
        Returns:
            Configured logger instance
        """
        # Return existing logger if already created
        if name in self._loggers:
            return self._loggers[name]
        
        # Create new logger
        logger = logging.getLogger(name)
        logger.setLevel(self._log_level)
        logger.propagate = False
        
        # Remove existing handlers to avoid duplicates
        logger.handlers.clear()
        
        # Console handler with color formatting
        if console_output:
            console_handler = self._create_console_handler()
            logger.addHandler(console_handler)
        
        # File handler
        file_handler = self._create_file_handler(name, log_file)
        logger.addHandler(file_handler)
        
        # Error file handler (for ERROR and CRITICAL only)
        error_handler = self._create_error_handler()
        logger.addHandler(error_handler)
        
        # Store logger
        self._loggers[name] = logger
        
        return logger
    
    def _create_console_handler(self) -> logging.Handler:
        """Create color-coded console handler."""
        console_handler = colorlog.StreamHandler(sys.stdout)
        console_handler.setLevel(self._log_level)
        
        # Color formatter
        color_formatter = colorlog.ColoredFormatter(
            "%(log_color)s%(levelname)-8s%(reset)s %(blue)s[%(name)s]%(reset)s %(message)s",
            datefmt=None,
            reset=True,
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        )
        
        console_handler.setFormatter(color_formatter)
        return console_handler
    
    def _create_file_handler(
        self,
        logger_name: str,
        log_file: Optional[str] = None
    ) -> logging.Handler:
        """Create rotating file handler."""
        if log_file is None:
            # Determine log file path based on logger name
            if "scraper" in logger_name.lower():
                log_file = self._log_dir / "scrapers" / f"{logger_name.split('.')[-1]}.log"
            elif "sentiment" in logger_name.lower() or "analyzer" in logger_name.lower():
                log_file = self._log_dir / "sentiment" / f"{logger_name.split('.')[-1]}.log"
            else:
                log_file = self._log_dir / f"{logger_name.split('.')[-1]}.log"
        else:
            log_file = self._log_dir / log_file
        
        # Ensure parent directory exists
        log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Create rotating file handler
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=self._max_bytes,
            backupCount=self._backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(self._log_level)
        
        # Detailed file formatter
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(file_formatter)
        return file_handler
    
    def _create_error_handler(self) -> logging.Handler:
        """Create dedicated error log handler."""
        error_file = self._log_dir / "errors" / f"errors_{datetime.now().strftime('%Y%m%d')}.log"
        error_file.parent.mkdir(parents=True, exist_ok=True)
        
        error_handler = RotatingFileHandler(
            error_file,
            maxBytes=self._max_bytes,
            backupCount=self._backup_count,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        
        error_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(pathname)s:%(lineno)d\\n'
            'Function: %(funcName)s\\n'
            'Message: %(message)s\\n'
            '%(separator)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Add separator to error formatter
        error_formatter.separator = '-' * 80
        
        error_handler.setFormatter(error_formatter)
        return error_handler


# Global logger manager instance
_logger_manager = LoggerManager()


def setup_logger(
    log_level: str = "INFO",
    log_dir: str = "logs",
    max_size_mb: int = 10,
    backup_count: int = 5
) -> None:
    """
    Configure global logging settings.
    Should be called once at application startup.
    
    Args:
        log_level: Logging level (DEBUG/INFO/WARNING/ERROR/CRITICAL)
        log_dir: Directory for log files
        max_size_mb: Maximum log file size in MB
        backup_count: Number of backup files to keep
        
    Example:
        setup_logger(log_level="INFO", log_dir="logs", max_size_mb=10)
    """
    _logger_manager.configure(log_level, log_dir, max_size_mb, backup_count)


def get_logger(
    name: str,
    log_file: Optional[str] = None,
    console_output: bool = True
) -> logging.Logger:
    """
    Get a configured logger instance.
    
    Args:
        name: Logger name (typically __name__ of the calling module)
        log_file: Optional specific log file name
        console_output: Whether to output to console (default: True)
        
    Returns:
        Configured logger instance
        
    Example:
        logger = get_logger(__name__)
        logger.info("Starting scraper...")
    """
    return _logger_manager.get_logger(name, log_file, console_output)


class LogContext:
    """
    Context manager for logging operations with automatic exception handling.
    
    Example:
        logger = get_logger(__name__)
        with LogContext(logger, "Scraping news websites"):
            # scraping code here
            pass
    """
    
    def __init__(
        self,
        logger: logging.Logger,
        operation: str,
        log_start: bool = True,
        log_success: bool = True,
        re_raise: bool = True
    ):
        """
        Initialize log context.
        
        Args:
            logger: Logger instance
            operation: Description of the operation
            log_start: Whether to log operation start
            log_success: Whether to log operation success
            re_raise: Whether to re-raise exceptions after logging
        """
        self.logger = logger
        self.operation = operation
        self.log_start = log_start
        self.log_success = log_success
        self.re_raise = re_raise
    
    def __enter__(self):
        if self.log_start:
            self.logger.info(f"Starting: {self.operation}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.logger.error(
                f"Failed: {self.operation}",
                exc_info=(exc_type, exc_val, exc_tb)
            )
            return not self.re_raise  # Suppress exception if re_raise is False
        
        if self.log_success:
            self.logger.info(f"Completed: {self.operation}")
        
        return True


# Example usage
if __name__ == "__main__":
    # Setup logging
    setup_logger(log_level="DEBUG")
    
    # Get logger
    logger = get_logger(__name__)
    
    # Test logging levels
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    
    # Test context manager
    with LogContext(logger, "Testing context manager"):
        logger.info("Inside context manager")
    
    print("\\nLogging test completed. Check logs/ directory for output files.")
'''

with open('logger.py', 'w', encoding='utf-8') as f:
    f.write(logger_module)
print("✓ src/utils/logger.py (UT-LOG) created")

print("\nCreating documentation files...")
