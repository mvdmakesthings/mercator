"""
Ruby-specific utilities and pattern detectors.

This package provides specialized utilities for Ruby analysis:
- RubyMetaprogrammingDetector: Detects metaprogramming patterns
- Framework pattern detectors: Rails, RSpec, etc.
"""

from code_analysis.analyzers.ruby_utils.metaprogramming_detector import (
    RubyMetaprogrammingDetector,
    MetaprogrammingInfo,
    MetaprogrammingLocation,
)
from code_analysis.analyzers.ruby_utils.framework_patterns import (
    RubyFrameworkPatternDetector,
    FrameworkPatternInfo,
    FrameworkPatternsResult,
)

__all__ = [
    "RubyMetaprogrammingDetector",
    "MetaprogrammingInfo",
    "MetaprogrammingLocation",
    "RubyFrameworkPatternDetector",
    "FrameworkPatternInfo",
    "FrameworkPatternsResult",
]
