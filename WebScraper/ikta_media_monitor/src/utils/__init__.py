"""
Utilities Package
=================

Core utilities for IKTA Media Monitor:
- Configuration management (UT-CONF)
- Logging system (UT-LOG)
- Visualization tools (VZ-CHART)
- Scheduler (UT-SCHED)
"""

from .config import Config, get_config

# Avoid importing `logger` at package import time to prevent heavy
# optional dependencies being required when only `config` is needed.
# Import logger functions lazily in callers via `from src.utils import get_logger`
__all__ = ['Config', 'get_config']
