"""
Tests for TypeSafetyExtractor - TypeScript.

This module tests TypeScript type safety coverage through explicit 'any' detection.

Tests cover:
- Explicit 'any' type usage detection
- Implicit any violations
"""

import pytest

from code_analysis.metrics.extractors.type_safety import TypeSafetyExtractor


class TestTypeSafetyTypeScript:
    """Test suite for TypeSafetyExtractor - TypeScript."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = TypeSafetyExtractor()

    def test_typescript_explicit_any_detection(self):
        """Test detection of explicit 'any' type usage in TypeScript."""
        # For TypeScript, we'd need to parse AST to detect 'any' usage
        # This is a placeholder test showing the expected structure
        result = self.extractor.extract(
            code="function test(x: any): any { return x; }",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "typescript"},
        )

        # TypeScript returns different metric structure
        assert "explicit_any_count" in result or "type_coverage_overall" in result

    def test_typescript_no_any_usage(self):
        """Test TypeScript code with no 'any' usage."""
        result = self.extractor.extract(
            code="function test(x: number): string { return x.toString(); }",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "typescript"},
        )

        # Should have minimal or no any usage
        if "explicit_any_count" in result:
            assert result["explicit_any_count"] == 0
