"""
Tests for ReadabilityExtractor - Identifier quality analysis.

This module tests identifier quality metrics including:
- Naming conventions
- Identifier length analysis
- Abbreviation detection
- Casing conventions (PascalCase, snake_case, camelCase)
- Loop variable special handling
"""

from code_analysis.models import FunctionInfo, ClassInfo
from code_analysis.metrics.extractors.readability import ReadabilityExtractor


class TestReadabilityIdentifiers:
    """Test suite for identifier quality analysis."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = ReadabilityExtractor()

    def test_extractor_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "readability"
        assert self.extractor.depends_on == ["loc"]

    def test_empty_code(self):
        """Test extraction with empty code string."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["identifier_quality_score"] == 0.0
        assert result["todo_comment_ratio"] == 0.0
        assert result["commented_code_lines"] == 0
        assert result["fstring_usage_percent"] == 0.0

    def test_whitespace_only_code(self):
        """Test extraction with whitespace-only code."""
        result = self.extractor.extract(
            code="   \n\n  \t  \n",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["identifier_quality_score"] == 0.0
        assert result["todo_comment_ratio"] == 0.0
        assert result["commented_code_lines"] == 0
        assert result["fstring_usage_percent"] == 0.0

    def test_missing_context(self):
        """Test extraction without context (should handle gracefully)."""
        result = self.extractor.extract(
            code="def foo(): pass",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Should return valid results even without context
        assert "identifier_quality_score" in result
        assert "todo_comment_ratio" in result
        assert "commented_code_lines" in result
        assert "fstring_usage_percent" in result

    def test_no_functions_or_classes(self):
        """Test extraction with code but no functions or classes."""
        result = self.extractor.extract(
            code="x = 1\ny = 2",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Should return valid results
        assert isinstance(result["identifier_quality_score"], (int, float))
        assert isinstance(result["todo_comment_ratio"], (int, float))
        assert isinstance(result["commented_code_lines"], int)
        assert isinstance(result["fstring_usage_percent"], (int, float))

    # ============================================================================
    # Identifier Quality Tests
    # ============================================================================

    def _analyze_fixture(self, fixture_name: str):
        """Helper to analyze a Python fixture file."""
        from code_analysis.analyzers.python import PythonAnalyzer
        import os

        fixture_path = os.path.join(
            os.path.dirname(__file__),
            "../code_samples/readability/identifiers",
            fixture_name
        )

        with open(fixture_path, "r") as f:
            code = f.read()

        analyzer = PythonAnalyzer(fixture_path, code)
        classes = analyzer.extract_classes(analyzer.ast)
        functions = analyzer.extract_functions(analyzer.ast)

        result = self.extractor.extract(
            code=code,
            classes=classes,
            functions=functions,
            ast_root=analyzer.ast,
            context={"language": "python"}
        )

        return result, classes, functions

    def test_identifier_quality_good_names(self):
        """Test high-quality identifier names score well (>80)."""
        result, classes, functions = self._analyze_fixture("good_identifiers.py")

        # Good identifiers should score high
        # Note: Some identifiers are 21-26 chars (slightly verbose but acceptable)
        # so score will be slightly < 100 but still high
        assert result["identifier_quality_score"] > 80, \
            f"Expected score > 80, got {result['identifier_quality_score']}"

        # Should have few short identifiers (excluding loop vars)
        assert result["short_identifier_count"] < 5, \
            f"Expected < 5 short identifiers, got {result['short_identifier_count']}"

        # May have a few slightly long identifiers (21-30 chars), but not extremely long
        # These are acceptable: validate_email_address, calculate_user_total_price
        assert result["long_identifier_count"] < 15, \
            f"Expected < 15 long identifiers, got {result['long_identifier_count']}"

        # Should have analyzed many identifiers (classes + functions + parameters)
        assert result["total_identifiers_analyzed"] > 30, \
            f"Expected > 30 identifiers analyzed, got {result['total_identifiers_analyzed']}"

    def test_identifier_quality_poor_names(self):
        """Test low-quality identifier names score poorly (<50)."""
        result, classes, functions = self._analyze_fixture("poor_identifiers.py")

        # Poor identifiers should score low
        assert result["identifier_quality_score"] < 50, \
            f"Expected score < 50, got {result['identifier_quality_score']}"

        # Should have many short identifiers
        assert result["short_identifier_count"] > 20, \
            f"Expected > 20 short identifiers, got {result['short_identifier_count']}"

        # Should have analyzed many identifiers
        assert result["total_identifiers_analyzed"] > 40, \
            f"Expected > 40 identifiers analyzed, got {result['total_identifiers_analyzed']}"

    def test_identifier_quality_mixed_names(self):
        """Test realistic mix of good and poor names scores moderately (65-85)."""
        result, classes, functions = self._analyze_fixture("mixed_identifiers.py")

        # Mixed identifiers should score in the middle range
        # Adjusted range: mixed code has some good names which pull up the average
        assert 65 <= result["identifier_quality_score"] <= 85, \
            f"Expected score between 65-85, got {result['identifier_quality_score']}"

        # Should have some short identifiers
        assert 5 <= result["short_identifier_count"] <= 15, \
            f"Expected 5-15 short identifiers, got {result['short_identifier_count']}"

        # Should have analyzed many identifiers
        assert result["total_identifiers_analyzed"] > 30, \
            f"Expected > 30 identifiers analyzed, got {result['total_identifiers_analyzed']}"

    def test_identifier_quality_loop_variables_ignored(self):
        """Test that loop variables i, j, k are not penalized in loops."""
        result, classes, functions = self._analyze_fixture("loop_variables.py")

        # Loop variables should NOT significantly lower the score
        # Even though file uses i, j, k extensively, they're in loops
        assert result["identifier_quality_score"] > 75, \
            f"Expected score > 75 (loop vars not penalized), got {result['identifier_quality_score']}"

        # Short identifier count should be low despite i, j, k usage
        # because they're in loop contexts
        assert result["short_identifier_count"] < 10, \
            f"Expected < 10 short non-loop identifiers, got {result['short_identifier_count']}"

    def test_identifier_quality_abbreviations_detected(self):
        """Test that abbreviations are detected and penalized."""
        result, classes, functions = self._analyze_fixture("poor_identifiers.py")

        # File has many abbreviations (usr, btn, tmp, cfg, db, etc.)
        # Score should be low due to abbreviation penalties
        assert result["identifier_quality_score"] < 50, \
            f"Expected score < 50 due to abbreviations, got {result['identifier_quality_score']}"

        # Check specific patterns
        # The poor_identifiers.py has: usr, btn, tmp, cfg, mgr, proc, db, auth, pwd, str, arr, num
        # These should all be penalized

    def test_identifier_quality_casing_conventions(self):
        """Test that casing conventions are enforced (PascalCase for classes)."""
        # Test case with violated casing conventions
        # Class with lowercase name (should be penalized)
        bad_class = ClassInfo(
            name="user_account",  # Should be UserAccount (PascalCase)
            namespace="",
            doc=None,
            methods=[],
            fields=[],
            base_classes=[],
        )

        # Function with uppercase first letter (should be penalized)
        bad_function = FunctionInfo(
            name="Calculate_Total",  # Should be calculate_total
            signature="def Calculate_Total()",
            doc=None,
            parameters=[],
            return_type=None,
            cyclomatic_complexity=1,
            line_count=1,
            metrics={},
        )

        result = self.extractor.extract(
            code="",
            classes=[bad_class],
            functions=[bad_function],
            ast_root=None,
            context={"language": "python"}
        )

        # Should be penalized for casing violations
        assert result["identifier_quality_score"] < 100, \
            f"Expected score < 100 for casing violations, got {result['identifier_quality_score']}"

        # Now test good casing
        good_class = ClassInfo(
            name="UserAccount",  # Correct PascalCase
            namespace="",
            doc=None,
            methods=[],
            fields=[],
            base_classes=[],
        )

        good_function = FunctionInfo(
            name="calculate_total",  # Correct snake_case
            signature="def calculate_total()",
            doc=None,
            parameters=[],
            return_type=None,
            cyclomatic_complexity=1,
            line_count=1,
            metrics={},
        )

        result = self.extractor.extract(
            code="",
            classes=[good_class],
            functions=[good_function],
            ast_root=None,
            context={"language": "python"}
        )

        # Should get perfect score (100)
        assert result["identifier_quality_score"] == 100.0, \
            f"Expected perfect score for good casing, got {result['identifier_quality_score']}"
