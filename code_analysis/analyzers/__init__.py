"""
Code analyzers for various programming languages.

This package provides backward-compatible re-exports for modules that have been
reorganized into subdirectories:
- doc_parsers/: Documentation parsing (XML, JSDoc, YARD, Python docstrings)
- type_parsers/: Type annotation parsing
- ruby_utils/: Ruby-specific utilities and pattern detectors
"""

# Backward-compatible re-exports for doc_parser.py (now in doc_parsers/)
from code_analysis.analyzers.doc_parsers import (
    DocParser,
    DocParserFactory,
    JSDocParser,
    XMLDocParser,
    YARDDocParser,
)

# Backward-compatible re-exports for python_docstring_parser.py (now in doc_parsers/)
from code_analysis.analyzers.doc_parsers import PythonDocstringParser

# Backward-compatible re-exports for type_parser.py (now in type_parsers/)
from code_analysis.analyzers.type_parsers import (
    TypeParser,
    TypeParserFactory,
    PythonTypeParser,
    CSharpTypeParser,
    JavaScriptTypeParser,
    TypeScriptTypeParser,
    RubyTypeParser,
)

# Backward-compatible re-exports for typescript_types.py (now in type_parsers/)
from code_analysis.analyzers.type_parsers import TypeScriptTypeExtractor

# Backward-compatible re-exports for ruby_metaprogramming_detector.py (now in ruby_utils/)
from code_analysis.analyzers.ruby_utils import (
    RubyMetaprogrammingDetector,
    MetaprogrammingInfo,
    MetaprogrammingLocation,
)

# Backward-compatible re-exports for ruby_decorator_patterns.py (now in ruby_utils/)
from code_analysis.analyzers.ruby_utils import (
    RubyFrameworkPatternDetector,
    FrameworkPatternInfo,
    FrameworkPatternsResult,
)

__all__ = [
    # Doc parsers
    "DocParser",
    "DocParserFactory",
    "JSDocParser",
    "XMLDocParser",
    "YARDDocParser",
    "PythonDocstringParser",
    # Type parsers
    "TypeParser",
    "TypeParserFactory",
    "PythonTypeParser",
    "CSharpTypeParser",
    "JavaScriptTypeParser",
    "TypeScriptTypeParser",
    "RubyTypeParser",
    "TypeScriptTypeExtractor",
    # Ruby utilities
    "RubyMetaprogrammingDetector",
    "MetaprogrammingInfo",
    "MetaprogrammingLocation",
    "RubyFrameworkPatternDetector",
    "FrameworkPatternInfo",
    "FrameworkPatternsResult",
]
