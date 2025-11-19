"""
Tests for TypeSafetyExtractor - Ruby.

This module tests Ruby type safety coverage through YARD annotations.

Tests cover:
- YARD type annotation coverage
"""

import pytest

from code_analysis.metrics.extractors.type_safety import TypeSafetyExtractor


class TestTypeSafetyRuby:
    """Test suite for TypeSafetyExtractor - Ruby/YARD."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = TypeSafetyExtractor()

    def test_ruby_yard_typed(self):
        """Test Ruby with YARD type annotations."""
        result = self.extractor.extract(
            code="# @param x [Integer] input\n# @return [String] output\ndef test(x); x.to_s; end",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "ruby"},
        )

        # Ruby returns type coverage metrics
        assert "type_coverage_overall" in result or "yard_coverage" in result
