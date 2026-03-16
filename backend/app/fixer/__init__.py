"""
Automated Fix Suggestion Engine

Provides automated code fixes for detected vulnerabilities.
"""

from .engine import FixEngine
from .patterns import FixPatternLibrary
from .generator import FixGenerator
from .validator import FixValidator

__all__ = [
    "FixEngine",
    "FixPatternLibrary",
    "FixGenerator",
    "FixValidator",
]
