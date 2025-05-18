"""
Analyzer subpackage for Mercator.

Contains base and language-specific analyzers for code analysis tasks.
"""

from code_analysis.analyzers.dependency import DependencyAnalyzer

__all__ = ["DependencyAnalyzer"]
