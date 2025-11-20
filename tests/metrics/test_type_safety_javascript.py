"""
Tests for TypeSafetyExtractor - JavaScript.

This module tests JavaScript type safety coverage through JSDoc annotations.

Tests cover:
- JSDoc type annotation coverage
"""

import pytest

from code_analysis.metrics.extractors.type_safety import TypeSafetyExtractor


class TestTypeSafetyJavaScript:
    """Test suite for TypeSafetyExtractor - JavaScript/JSDoc."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = TypeSafetyExtractor()

    def test_javascript_jsdoc_typed(self):
        """Test JavaScript with JSDoc type annotations."""
        # JavaScript with JSDoc would have types in documentation
        result = self.extractor.extract(
            code="/** @param {number} x @returns {string} */ function test(x) { return String(x); }",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "javascript"},
        )

        # JavaScript returns type coverage metrics
        assert "type_coverage_overall" in result or "jsdoc_coverage" in result
