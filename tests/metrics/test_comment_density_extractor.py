"""
Tests for CommentDensityExtractor.

This module tests comment density calculation, which relies on
LocExtractor's comment and line counts passed via context.
"""

import pytest

from code_analysis.metrics.extractors.comment_density import CommentDensityExtractor
from code_analysis.models import ClassInfo, FunctionInfo


class TestCommentDensityExtractor:
    """Test suite for CommentDensityExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = CommentDensityExtractor()

    def test_extract_with_no_context(self):
        """Test extraction when context is not provided."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["comment_density"] == 0.0

    def test_extract_with_empty_context(self):
        """Test extraction with empty context dict."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context={},
        )

        assert result["comment_density"] == 0.0

    def test_extract_with_zero_lines(self):
        """Test extraction when total_lines is zero."""
        context = {
            "comment_lines": 0,
            "total_lines": 0,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 0.0

    def test_extract_with_no_comments(self):
        """Test extraction when there are no comment lines."""
        context = {
            "comment_lines": 0,
            "total_lines": 100,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 0.0

    def test_extract_with_all_comments(self):
        """Test extraction when all lines are comments."""
        context = {
            "comment_lines": 50,
            "total_lines": 50,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 100.0

    def test_extract_with_typical_density(self):
        """Test extraction with typical comment density (25%)."""
        context = {
            "comment_lines": 25,
            "total_lines": 100,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 25.0

    def test_extract_with_low_density(self):
        """Test extraction with low comment density (5%)."""
        context = {
            "comment_lines": 5,
            "total_lines": 100,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 5.0

    def test_extract_with_high_density(self):
        """Test extraction with high comment density (75%)."""
        context = {
            "comment_lines": 75,
            "total_lines": 100,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 75.0

    def test_extract_rounds_to_two_decimals(self):
        """Test that density is rounded to 2 decimal places."""
        context = {
            "comment_lines": 33,
            "total_lines": 100,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 33.0
        assert isinstance(result["comment_density"], float)

    def test_extract_with_complex_ratio(self):
        """Test extraction with non-round percentage (33.33%)."""
        context = {
            "comment_lines": 10,
            "total_lines": 30,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # 10/30 * 100 = 33.333... should round to 33.33
        assert result["comment_density"] == 33.33

    def test_extract_with_small_file(self):
        """Test extraction with small file (10 lines)."""
        context = {
            "comment_lines": 3,
            "total_lines": 10,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 30.0

    def test_extract_with_large_file(self):
        """Test extraction with large file (10000 lines)."""
        context = {
            "comment_lines": 2500,
            "total_lines": 10000,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 25.0

    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "comment_density"
        assert self.extractor.depends_on == ["loc"]

    def test_extract_ignores_code_parameter(self):
        """Test that extractor doesn't use the code parameter."""
        context = {
            "comment_lines": 20,
            "total_lines": 100,
        }

        # Even with actual code passed, it should use context values
        result = self.extractor.extract(
            code="# Comment\nprint('hello')\n# Another comment",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 20.0

    def test_extract_ignores_classes_and_functions(self):
        """Test that extractor doesn't use classes/functions parameters."""
        context = {
            "comment_lines": 15,
            "total_lines": 100,
        }

        cls = ClassInfo(name="TestClass", doc=None, methods=[], fields=None, bases=None)
        func = FunctionInfo(name="test_func", signature="def test_func(): pass", doc=None, metrics=None, parameters=[])

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[func],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 15.0

    def test_extract_context_missing_comment_lines(self):
        """Test extraction when context is missing comment_lines key."""
        context = {
            "total_lines": 100,
            # comment_lines missing
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Should default to 0 for missing comment_lines
        assert result["comment_density"] == 0.0

    def test_extract_context_missing_total_lines(self):
        """Test extraction when context is missing total_lines key."""
        context = {
            "comment_lines": 25,
            # total_lines missing
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Should handle gracefully (total_lines defaults to 0, so density = 0)
        assert result["comment_density"] == 0.0

    def test_extract_with_realistic_csharp_file(self):
        """Test extraction simulating a typical C# file."""
        # Typical C# file might have:
        # - 200 total lines
        # - 50 comment lines (25% - good documentation)
        context = {
            "comment_lines": 50,
            "total_lines": 200,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 25.0

    def test_extract_with_realistic_python_file(self):
        """Test extraction simulating a typical Python file."""
        # Typical Python file might have:
        # - 150 total lines
        # - 60 comment lines (40% - well documented with docstrings)
        context = {
            "comment_lines": 60,
            "total_lines": 150,
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["comment_density"] == 40.0
