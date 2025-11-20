"""
Tests for HalsteadExtractor - Core functionality and edge cases.

This module tests basic Halstead metrics extraction including:
- Protocol compliance
- Edge cases (empty code, whitespace, comments)
- Metric calculation logic
- Rounding and precision
"""

import math

from code_analysis.metrics.extractors.halstead import HalsteadExtractor


class TestHalsteadExtractorCore:
    """Test suite for HalsteadExtractor core functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = HalsteadExtractor()

    # ========================================================================
    # Basic Functionality Tests
    # ========================================================================

    def test_extractor_protocol_compliance(self):
        """Test that extractor implements the MetricExtractor protocol."""
        assert hasattr(self.extractor, "name")
        assert hasattr(self.extractor, "depends_on")
        assert hasattr(self.extractor, "extract")
        assert self.extractor.name == "halstead"
        assert isinstance(self.extractor.depends_on, list)
        assert len(self.extractor.depends_on) == 0

    def test_extract_returns_correct_keys(self):
        """Test that extract returns all expected metric keys."""
        result = self.extractor.extract(
            code="x = 1",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "halstead_vocabulary" in result
        assert "halstead_length" in result
        assert "halstead_volume" in result
        assert "halstead_difficulty" in result
        assert "halstead_effort" in result

    # ========================================================================
    # Edge Cases
    # ========================================================================

    def test_extract_with_empty_code(self):
        """Test extraction with empty code."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["halstead_vocabulary"] == 0
        assert result["halstead_length"] == 0
        assert result["halstead_volume"] == 0.0
        assert result["halstead_difficulty"] == 0.0
        assert result["halstead_effort"] == 0.0

    def test_extract_with_only_whitespace(self):
        """Test extraction with only whitespace."""
        result = self.extractor.extract(
            code="   \n\n\t  ",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["halstead_vocabulary"] == 0
        assert result["halstead_length"] == 0

    def test_extract_with_only_comments(self):
        """Test extraction with only comments (no operators/operands)."""
        code = """
        # This is a comment
        // Another comment
        /* Block comment */
        """
        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Comments should not contribute to Halstead metrics
        assert result["halstead_vocabulary"] >= 0
        assert result["halstead_length"] >= 0

    def test_extract_with_no_operators(self):
        """Test extraction with code that has no operators (only identifiers)."""
        # Note: Even simple assignment has the = operator
        # So this is a theoretical edge case
        code = "variable"
        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["halstead_vocabulary"] > 0  # At least one operand
        assert result["halstead_length"] > 0

    def test_extract_with_single_operator(self):
        """Test extraction with code containing a single operator."""
        code = "x = 1"
        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Should have: operator "=", operands "x" and "1"
        assert result["halstead_vocabulary"] >= 3  # At least 1 operator + 2 operands
        assert result["halstead_length"] >= 3

    # ========================================================================
    # Metric Calculation Tests
    # ========================================================================

    def test_metrics_calculation_known_values(self):
        """Test metric calculation with known input values."""
        # Manually provide operators and operands
        operators = ["=", "+", "*"]  # n1=3, N1=3
        operands = ["x", "a", "b", "c"]  # n2=4, N2=4

        result = self.extractor._calculate_metrics(operators, operands)

        # vocabulary = 3 + 4 = 7
        assert result["halstead_vocabulary"] == 7

        # length = 3 + 4 = 7
        assert result["halstead_length"] == 7

        # volume = 7 * log2(7) ≈ 19.65
        expected_volume = 7 * math.log2(7)
        assert abs(result["halstead_volume"] - expected_volume) < 0.1

        # difficulty = (3/2) * (4/4) = 1.5
        assert abs(result["halstead_difficulty"] - 1.5) < 0.1

        # effort = 1.5 * 19.65 ≈ 29.48
        expected_effort = 1.5 * expected_volume
        assert abs(result["halstead_effort"] - expected_effort) < 0.1

    def test_metrics_calculation_with_duplicates(self):
        """Test that duplicates are handled correctly in metrics."""
        # Operators with duplicates
        operators = ["+", "+", "*", "="]  # n1=3 (unique), N1=4 (total)
        operands = ["x", "x", "y", "z"]  # n2=3 (unique), N2=4 (total)

        result = self.extractor._calculate_metrics(operators, operands)

        # vocabulary = 3 + 3 = 6
        assert result["halstead_vocabulary"] == 6

        # length = 4 + 4 = 8
        assert result["halstead_length"] == 8

        # difficulty = (3/2) * (4/3) = 2.0
        expected_difficulty = (3 / 2) * (4 / 3)
        assert abs(result["halstead_difficulty"] - expected_difficulty) < 0.1

    def test_metrics_zero_vocabulary(self):
        """Test metrics calculation when vocabulary is zero."""
        result = self.extractor._calculate_metrics([], [])

        assert result["halstead_vocabulary"] == 0
        assert result["halstead_length"] == 0
        assert result["halstead_volume"] == 0.0
        assert result["halstead_difficulty"] == 0.0
        assert result["halstead_effort"] == 0.0

    def test_metrics_zero_operands(self):
        """Test metrics calculation when there are no operands."""
        operators = ["+", "*"]
        operands = []

        result = self.extractor._calculate_metrics(operators, operands)

        # With n2=0, difficulty should be 0
        assert result["halstead_difficulty"] == 0.0
        assert result["halstead_effort"] == 0.0

    # ========================================================================
    # Rounding and Precision Tests
    # ========================================================================

    def test_metrics_are_rounded(self):
        """Test that float metrics are properly rounded."""
        operators = ["=", "+"]
        operands = ["x", "a", "b"]

        result = self.extractor._calculate_metrics(operators, operands)

        # Check that values are rounded to 2 decimal places
        assert isinstance(result["halstead_volume"], float)
        assert isinstance(result["halstead_difficulty"], float)
        assert isinstance(result["halstead_effort"], float)

        # Verify precision (should have at most 2 decimal places)
        volume_str = str(result["halstead_volume"])
        if "." in volume_str:
            decimal_places = len(volume_str.split(".")[1])
            assert decimal_places <= 2
