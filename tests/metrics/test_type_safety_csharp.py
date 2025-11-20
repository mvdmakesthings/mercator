"""
Tests for TypeSafetyExtractor - C#.

This module tests C# type safety (always 100% - statically typed).

Tests cover:
- C# always reports 100% type coverage
- Nullability annotations (future enhancement)
"""

import pytest

from code_analysis.models import (
    FunctionInfo,
    MethodParameter,
)
from code_analysis.metrics.extractors.type_safety import TypeSafetyExtractor


class TestTypeSafetyCSharp:
    """Test suite for TypeSafetyExtractor - C# (statically typed)."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = TypeSafetyExtractor()

    def test_csharp_always_100_percent(self):
        """Test that C# always reports 100% type coverage (statically typed)."""
        func = FunctionInfo(
            name="Add",
            signature="public int Add(int x, int y) { return x + y; }",
            parameters=[
                MethodParameter(name="x", type="int"),
                MethodParameter(name="y", type="int"),
            ],
            return_type="int",
            doc=None,
            metrics={},
        )

        result = self.extractor.extract(
            code="public int Add(int x, int y) { return x + y; }",
            classes=[],
            functions=[func],
            ast_root=None,
            context={"language": "csharp"},
        )

        assert result["type_coverage_overall"] == pytest.approx(100.0)
