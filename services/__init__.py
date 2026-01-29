
# Services package for IoT Forensics Toolkit
"""
IoT Forensics Toolkit Services Package
"""

from .log_processor import LogProcessor
from .alert_system import AlertSystem

# Import MLAnalyzer lazily — if ML dependencies aren't installed, expose a None
try:
	from .ml_analyzer import MLAnalyzer
except Exception:
	MLAnalyzer = None

__all__ = ['LogProcessor', 'AlertSystem', 'MLAnalyzer']
