"""
Tests for MaintainabilityIndexExtractor.

This module tests the maintainability index calculation,
focusing on error handling and edge cases.
"""

import pytest

from code_analysis.metrics.extractors.maintainability_index import MaintainabilityIndexExtractor


class TestMaintainabilityIndexExtractor:
    """Test suite for MaintainabilityIndexExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = MaintainabilityIndexExtractor()

    def test_extract_no_context(self):
        """Test extraction with no context provided."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=None  # No context
        )

        assert "maintainability_index" in result
        assert result["maintainability_index"] == 0.0

    def test_extract_empty_context(self):
        """Test extraction with empty context dict."""
        result = self.extractor.extract(
            code="def foo(): pass",
            classes=[],
            functions=[],
            ast_root=None,
            context={}  # Empty context
        )

        assert "maintainability_index" in result
        assert result["maintainability_index"] == 0.0

    def test_extract_invalid_types_in_context(self):
        """Test extraction with non-numeric values in context."""
        context = {
            "halstead_volume": "invalid_string",  # Should be float
            "max_cyclomatic_complexity": None,     # Should be float
            "loc": "not_a_number"                  # Should be float
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context
        )

        assert "maintainability_index" in result
        assert result["maintainability_index"] == 0.0

    def test_extract_partial_invalid_types(self):
        """Test extraction with mix of valid and invalid types."""
        context = {
            "halstead_volume": 100.0,              # Valid
            "max_cyclomatic_complexity": "bad",    # Invalid
            "loc": 50                              # Valid (will be converted)
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context
        )

        assert "maintainability_index" in result
        assert result["maintainability_index"] == 0.0

    def test_extract_math_errors_zero_values(self):
        """Test extraction with zero values that cause math errors."""
        context = {
            "halstead_volume": 0,  # log(0) would cause error
            "max_cyclomatic_complexity": 0,
            "loc": 0  # log(0) would cause error
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context
        )

        assert "maintainability_index" in result
        # Should use max(value, 1) to prevent log(0)
        assert isinstance(result["maintainability_index"], float)
        assert result["maintainability_index"] >= 0

    def test_extract_math_errors_infinity(self):
        """Test extraction with infinity values."""
        context = {
            "halstead_volume": float('inf'),
            "max_cyclomatic_complexity": 5,
            "loc": 50
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context
        )

        assert "maintainability_index" in result
        # Should handle overflow gracefully
        assert result["maintainability_index"] == 0.0

    def test_extract_valid_metrics(self):
        """Test extraction with valid metric values."""
        context = {
            "halstead_volume": 100.0,
            "max_cyclomatic_complexity": 5.0,
            "loc": 50.0
        }

        result = self.extractor.extract(
            code="def foo(): pass",
            classes=[],
            functions=[],
            ast_root=None,
            context=context
        )

        assert "maintainability_index" in result
        assert isinstance(result["maintainability_index"], float)
        assert 0 <= result["maintainability_index"] <= 100

    def test_extract_missing_dependencies(self):
        """Test extraction when some dependencies are missing."""
        context = {
            "halstead_volume": 100.0,
            # missing max_cyclomatic_complexity
            "loc": 50.0
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context
        )

        assert "maintainability_index" in result
        # Should use 0 for missing values
        assert isinstance(result["maintainability_index"], float)

    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "maintainability_index"
        assert "halstead_volume" in self.extractor.depends_on
        assert "max_cyclomatic_complexity" in self.extractor.depends_on
        assert "loc" in self.extractor.depends_on
        assert len(self.extractor.depends_on) == 3
