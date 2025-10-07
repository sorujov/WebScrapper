from src.utils.logger import setup_logger, get_logger, LogContext

# Setup logging
setup_logger(log_level="DEBUG", log_dir="logs")

# Get logger
logger = get_logger(__name__)

# Test different log levels
logger.debug("This is a DEBUG message")
logger.info("This is an INFO message")
logger.warning("This is a WARNING message")
logger.error("This is an ERROR message")

# Test context manager
with LogContext(logger, "Testing PHASE-0 modules"):
    logger.info("Inside context manager - all systems operational")

print("\nLogging test completed!")
print("Check logs/ directory for output files.")