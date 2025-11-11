"""
Metric extractors for the Mercator metrics system.

This package contains all metric extractor implementations.
Each extractor implements the MetricExtractor protocol.

Current Extractors:
- LocExtractor: Lines of code metrics
- CyclomaticComplexityExtractor: Cyclomatic complexity metrics
- MaintainabilityIndexExtractor: Maintainability index metric

TODO: Migrate remaining extractors from code_analysis/extractors/metrics_extractors/:
- HalsteadExtractor (halstead.py)
- LCOMExtractor (lcom.py)
- CBOExtractor (cbo.py)
- RFCExtractor (rfc.py)
- InheritanceExtractor (inheritance.py)
- NestingDepthExtractor (nesting_depth.py)
- MethodLengthExtractor (method_length.py)
- CommentDensityExtractor (comment_density.py)
- DeadCodeExtractor (dead_code.py)
- DuplicationExtractor (duplication.py)
- APISurfaceExtractor (api_surface.py)
- FanInOutExtractor (fan.py)

When migrating extractors:
1. Remove test-specific code
2. Use extracted ClassInfo/FunctionInfo instead of regex parsing
3. Add comprehensive type hints
4. Add detailed docstrings
5. Update tests to work with clean implementation
"""

from code_analysis.metrics.extractors.cyclomatic import CyclomaticComplexityExtractor
from code_analysis.metrics.extractors.loc import LocExtractor
from code_analysis.metrics.extractors.maintainability_index import MaintainabilityIndexExtractor

__all__ = [
    "LocExtractor",
    "CyclomaticComplexityExtractor",
    "MaintainabilityIndexExtractor",
]
