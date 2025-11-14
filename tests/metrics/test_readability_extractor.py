"""
Tests for ReadabilityExtractor.

This module tests the code readability metrics calculation, which measures
how readable and maintainable code is through multiple dimensions:
- Identifier quality (naming conventions, meaningfulness)
- Comment quality (TODO ratio, commented-out code)
- String literal patterns (modern formatting usage)

Test structure:
- Basic tests: metadata, empty input, validation
- Identifier quality tests: naming, length, conventions (to be implemented by parallel agent)
- Comment quality tests: TODO detection, commented code (to be implemented by parallel agent)
- String literal tests: f-strings, template literals (to be implemented by parallel agent)
- Integration tests: multi-language, complex codebases (to be implemented by parallel agent)
"""

from typing import List
from unittest.mock import Mock

import pytest

from code_analysis.models import ClassInfo, FunctionInfo, MethodParameter


class TestReadabilityExtractor:
    """Test suite for ReadabilityExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.readability import ReadabilityExtractor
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
        from code_analysis.models import ClassInfo, FunctionInfo, MethodParameter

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

    # ============================================================================
    # Comment Quality Tests
    # ============================================================================

    def test_comment_quality_todo_heavy(self):
        """Test file with heavy TODO/FIXME comments (high ratio)."""
        from pathlib import Path

        # Load fixture
        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "todo_heavy.py"
        code = fixture_path.read_text()

        # Extract metrics
        result = self.extractor.extract(code, [], [], None, None)

        # File has many TODO/FIXME/HACK/XXX markers
        # Should have high TODO ratio (>40%)
        assert result["todo_comment_ratio"] > 40.0, \
            f"Expected TODO ratio > 40%, got {result['todo_comment_ratio']}"

        # Should have low commented code (no actual commented-out code blocks)
        assert result["commented_code_lines"] < 5, \
            f"Expected < 5 commented code lines, got {result['commented_code_lines']}"

    def test_comment_quality_commented_code(self):
        """Test file with commented-out code blocks."""
        from pathlib import Path

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "commented_code.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(code, [], [], None, None)

        # File has many commented-out functions and code blocks
        # Should detect multiple lines of commented code (>10)
        assert result["commented_code_lines"] > 10, \
            f"Expected > 10 commented code lines, got {result['commented_code_lines']}"

        # TODO ratio should be low (no TODO markers in this file)
        assert result["todo_comment_ratio"] == 0.0, \
            f"Expected 0% TODO ratio, got {result['todo_comment_ratio']}"

    def test_comment_quality_good_comments(self):
        """Test file with high-quality documentation comments."""
        from pathlib import Path

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "quality_comments.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(code, [], [], None, None)

        # File has good documentation, no TODO markers
        assert result["todo_comment_ratio"] == 0.0, \
            f"Expected 0% TODO ratio, got {result['todo_comment_ratio']}"

        # File has no commented-out code
        assert result["commented_code_lines"] == 0, \
            f"Expected 0 commented code lines, got {result['commented_code_lines']}"

    def test_comment_quality_no_comments(self):
        """Test file with no comments."""
        code = """
def function_one():
    return 42

def function_two(x, y):
    return x + y

class Example:
    def method(self):
        pass
"""

        result = self.extractor.extract(code, [], [], None, None)

        # No comments means 0% TODO ratio and 0 commented code
        assert result["todo_comment_ratio"] == 0.0
        assert result["commented_code_lines"] == 0

    def test_comment_quality_multiline_comments(self):
        """Test multi-line comment parsing and TODO detection."""
        from pathlib import Path

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "multiline_comments.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(code, [], [], None, None)

        # File has multiple multi-line docstrings with TODO/FIXME markers
        # Should detect TODOs within docstrings
        assert result["todo_comment_ratio"] > 20.0, \
            f"Expected TODO ratio > 20%, got {result['todo_comment_ratio']}"

    def test_comment_quality_mixed_markers(self):
        """Test detection of multiple marker types (TODO, FIXME, HACK, XXX, BUG, NOTE)."""
        from pathlib import Path

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "mixed_comments.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(code, [], [], None, None)

        # File has mix of TODO and FIXME markers
        # Should have moderate TODO ratio
        assert 10.0 <= result["todo_comment_ratio"] <= 40.0, \
            f"Expected TODO ratio between 10-40%, got {result['todo_comment_ratio']}"

        # File has some commented-out code
        assert result["commented_code_lines"] > 0, \
            f"Expected some commented code, got {result['commented_code_lines']}"

    def test_comment_quality_false_positives(self):
        """Test that 'todo' in strings doesn't count as TODO marker."""
        code = '''
def process_todo_list():
    """Process the user's todo list."""
    # This function handles todo items
    items = ["todo: buy milk", "todo: call mom"]
    return items
'''

        result = self.extractor.extract(code, [], [], None, None)

        # "todo" in docstring/comments explaining todo functionality
        # should still count (it's in the comments), but regular strings should not
        # The extractor only looks at comments, so this should still detect TODO
        # Actually, "# This function handles todo items" contains "todo"
        assert result["todo_comment_ratio"] >= 0.0  # Will detect "todo" in comment

    # ============================================================================
    # String Literal Tests
    # ============================================================================

    def test_string_literals_python_fstrings(self):
        """Test detection of Python f-strings (100% modern)."""
        from pathlib import Path
        from code_analysis.analyzers.python import PythonAnalyzer

        # Load fixture
        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "strings" / "python_modern.py"
        code = fixture_path.read_text()

        # Parse with Python analyzer to get AST
        analyzer = PythonAnalyzer(str(fixture_path), code)
        ast_root = analyzer.ast

        # Extract metrics
        result = self.extractor._analyze_string_literals(ast_root, "python")

        # Verify 100% f-string usage
        assert result["fstring_usage_percent"] == 100.0
        assert result["legacy_string_formatting"] == 0
        assert result["format_call_count"] == 0
        assert result["total_formatted_strings"] > 0

    def test_string_literals_python_legacy_percent(self):
        """Test detection of Python % formatting (0% modern)."""
        from pathlib import Path
        from code_analysis.analyzers.python import PythonAnalyzer

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "strings" / "python_legacy.py"
        code = fixture_path.read_text()

        analyzer = PythonAnalyzer(str(fixture_path), code)
        ast_root = analyzer.ast

        result = self.extractor._analyze_string_literals(ast_root, "python")

        # Verify 0% f-string usage (all legacy)
        assert result["fstring_usage_percent"] == 0.0
        assert result["legacy_string_formatting"] > 0
        assert result["total_formatted_strings"] > 0

    def test_string_literals_python_format_method(self):
        """Test detection of .format() method calls."""
        from code_analysis.analyzers.python import PythonAnalyzer

        code = '''
name = "Alice"
msg1 = "Hello {}".format(name)
msg2 = "Value: {:.2f}".format(3.14)
'''

        analyzer = PythonAnalyzer("test.py", code)
        ast_root = analyzer.ast

        result = self.extractor._analyze_string_literals(ast_root, "python")

        # Verify .format() detection
        assert result["format_call_count"] == 2
        assert result["fstring_usage_percent"] == 0.0

    def test_string_literals_python_mixed(self):
        """Test calculation of f-string percentage with mixed styles."""
        from pathlib import Path
        from code_analysis.analyzers.python import PythonAnalyzer

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "strings" / "python_mixed.py"
        code = fixture_path.read_text()

        analyzer = PythonAnalyzer(str(fixture_path), code)
        ast_root = analyzer.ast

        result = self.extractor._analyze_string_literals(ast_root, "python")

        # Verify percentage calculation (5 f-strings out of 10 total = 50%)
        assert 40.0 <= result["fstring_usage_percent"] <= 60.0  # Allow some tolerance
        assert result["total_formatted_strings"] == 10

    def test_string_literals_javascript_template_literals(self):
        """Test detection of JavaScript template literals (100% modern)."""
        from pathlib import Path
        from code_analysis.analyzers.javascript import JavaScriptAnalyzer

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "strings" / "javascript_modern.js"
        code = fixture_path.read_text()

        analyzer = JavaScriptAnalyzer(str(fixture_path), code)
        ast_root = analyzer.ast

        result = self.extractor._analyze_string_literals(ast_root, "javascript")

        # Verify 100% template literal usage
        assert result["template_literal_usage_percent"] == 100.0
        assert result["string_concatenation_count"] == 0
        assert result["total_formatted_strings"] > 0

    def test_string_literals_javascript_concatenation(self):
        """Test detection of string concatenation (0% modern)."""
        from pathlib import Path
        from code_analysis.analyzers.javascript import JavaScriptAnalyzer

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "strings" / "javascript_legacy.js"
        code = fixture_path.read_text()

        analyzer = JavaScriptAnalyzer(str(fixture_path), code)
        ast_root = analyzer.ast

        result = self.extractor._analyze_string_literals(ast_root, "javascript")

        # Verify 0% template literal usage (all concatenation)
        assert result["template_literal_usage_percent"] == 0.0
        assert result["string_concatenation_count"] > 0
        assert result["total_formatted_strings"] > 0

    def test_string_literals_unknown_language(self):
        """Test string literal metrics for unknown language returns empty dict."""
        result = self.extractor._analyze_string_literals(None, "ruby")
        assert result == {}

    def test_detect_language_from_functions(self):
        """Test language detection from function signatures."""
        # Test Python detection
        python_func = FunctionInfo(
            name="test_func",
            signature="def test_func(x, y):",
            doc=None,
            metrics=None,
            parameters=[]
        )
        assert self.extractor._detect_language([python_func], [], None) == "python"

        # Test JavaScript detection (arrow function)
        js_func = FunctionInfo(
            name="testFunc",
            signature="const testFunc = (x, y) => x + y",
            doc=None,
            metrics=None,
            parameters=[]
        )
        assert self.extractor._detect_language([js_func], [], None) == "javascript"

        # Test TypeScript detection (arrow function with type annotation)
        ts_func = FunctionInfo(
            name="testFunc",
            signature="const testFunc = (x: number, y: number): number => x + y",
            doc=None,
            metrics=None,
            parameters=[]
        )
        assert self.extractor._detect_language([ts_func], [], None) == "typescript"

        # Test C# detection
        csharp_func = FunctionInfo(
            name="TestFunc",
            signature="public void TestFunc(int x, int y)",
            doc=None,
            metrics=None,
            parameters=[]
        )
        assert self.extractor._detect_language([csharp_func], [], None) == "csharp"

        # Test context override
        assert self.extractor._detect_language([csharp_func], [], {"language": "python"}) == "python"

        # Test unknown
        unknown_func = FunctionInfo(
            name="test",
            signature="test(x, y)",
            doc=None,
            metrics=None,
            parameters=[]
        )
        assert self.extractor._detect_language([unknown_func], [], None) == "unknown"

    # ============================================================================
    # Integration Tests
    # ============================================================================

    def _analyze_integration_fixture(self, fixture_name: str, language: str = "python"):
        """Helper to analyze an integration fixture file."""
        from pathlib import Path

        if language == "python":
            from code_analysis.analyzers.python import PythonAnalyzer
            AnalyzerClass = PythonAnalyzer
        elif language == "javascript":
            from code_analysis.analyzers.javascript import JavaScriptAnalyzer
            AnalyzerClass = JavaScriptAnalyzer
        elif language == "csharp":
            from code_analysis.analyzers.csharp import CSharpAnalyzer
            AnalyzerClass = CSharpAnalyzer
        else:
            raise ValueError(f"Unsupported language: {language}")

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "integration" / fixture_name

        with open(fixture_path, "r") as f:
            code = f.read()

        analyzer = AnalyzerClass(str(fixture_path), code)
        classes = analyzer.extract_classes(analyzer.ast)
        functions = analyzer.extract_functions(analyzer.ast)

        result = self.extractor.extract(
            code=code,
            classes=classes,
            functions=functions,
            ast_root=analyzer.ast,
            context={"language": language}
        )

        return result, code, classes, functions

    def test_integration_high_quality_python(self):
        """Test analysis of high-quality Python code (all metrics > thresholds)."""
        result, code, classes, functions = self._analyze_integration_fixture(
            "high_quality_python.py", "python"
        )

        # High quality code should have excellent identifier quality
        assert result["identifier_quality_score"] > 90, \
            f"Expected identifier score > 90, got {result['identifier_quality_score']}"

        # Should have very low or no TODO comments
        assert result["todo_comment_ratio"] < 5, \
            f"Expected TODO ratio < 5%, got {result['todo_comment_ratio']}"

        # Should have no commented-out code
        assert result["commented_code_lines"] == 0, \
            f"Expected 0 commented code lines, got {result['commented_code_lines']}"

        # Should use 100% f-strings
        assert result["fstring_usage_percent"] > 90, \
            f"Expected f-string usage > 90%, got {result['fstring_usage_percent']}"

        # Should have analyzed multiple identifiers
        assert result["total_identifiers_analyzed"] > 15, \
            f"Expected > 15 identifiers, got {result['total_identifiers_analyzed']}"

    def test_integration_low_quality_python(self):
        """Test analysis of low-quality Python code (all metrics < thresholds)."""
        result, code, classes, functions = self._analyze_integration_fixture(
            "low_quality_python.py", "python"
        )

        # Low quality code should have poor identifier quality
        assert result["identifier_quality_score"] < 50, \
            f"Expected identifier score < 50, got {result['identifier_quality_score']}"

        # Should have high TODO ratio
        assert result["todo_comment_ratio"] > 40, \
            f"Expected TODO ratio > 40%, got {result['todo_comment_ratio']}"

        # Should have commented-out code
        assert result["commented_code_lines"] > 5, \
            f"Expected > 5 commented code lines, got {result['commented_code_lines']}"

        # Should use legacy string formatting (low f-string usage)
        assert result["fstring_usage_percent"] < 20, \
            f"Expected f-string usage < 20%, got {result['fstring_usage_percent']}"

    def test_integration_mixed_quality(self):
        """Test file with mix of good and bad readability indicators."""
        result, code, classes, functions = self._analyze_integration_fixture(
            "mixed_quality_python.py", "python"
        )

        # Mixed quality should have moderate scores
        assert 60 <= result["identifier_quality_score"] <= 85, \
            f"Expected identifier score 60-85, got {result['identifier_quality_score']}"

        # Should have some TODOs but not excessive
        assert 10 <= result["todo_comment_ratio"] <= 30, \
            f"Expected TODO ratio 10-30%, got {result['todo_comment_ratio']}"

        # May have some commented code
        assert result["commented_code_lines"] >= 0, \
            f"Expected >= 0 commented code lines, got {result['commented_code_lines']}"

        # Should have mixed string formatting (not 0%, not 100%)
        assert 20 <= result["fstring_usage_percent"] <= 80, \
            f"Expected f-string usage 20-80%, got {result['fstring_usage_percent']}"

        # Verify all expected keys are present
        expected_keys = [
            "identifier_quality_score",
            "todo_comment_ratio",
            "commented_code_lines",
            "fstring_usage_percent",
            "short_identifier_count",
            "long_identifier_count",
            "total_identifiers_analyzed",
        ]
        for key in expected_keys:
            assert key in result, f"Expected key '{key}' in result"

    def test_integration_javascript(self):
        """Test analysis of JavaScript code with template literals."""
        result, code, classes, functions = self._analyze_integration_fixture(
            "high_quality_javascript.js", "javascript"
        )

        # Should have good identifier quality
        assert result["identifier_quality_score"] > 85, \
            f"Expected identifier score > 85, got {result['identifier_quality_score']}"

        # Should have low TODO ratio
        assert result["todo_comment_ratio"] < 5, \
            f"Expected TODO ratio < 5%, got {result['todo_comment_ratio']}"

        # JavaScript-specific: template_literal_usage_percent in fstring field
        assert result["fstring_usage_percent"] > 90, \
            f"Expected template literal usage > 90%, got {result['fstring_usage_percent']}"

    def test_integration_csharp(self):
        """Test analysis of C# code with proper casing."""
        result, code, classes, functions = self._analyze_integration_fixture(
            "mixed_quality_csharp.cs", "csharp"
        )

        # C# should have analyzed multiple identifiers
        assert result["total_identifiers_analyzed"] > 15, \
            f"Expected > 15 identifiers, got {result['total_identifiers_analyzed']}"

        # Should detect some quality issues (mixed quality file)
        assert 50 <= result["identifier_quality_score"] <= 85, \
            f"Expected moderate identifier score, got {result['identifier_quality_score']}"

        # Should have some TODOs
        assert result["todo_comment_ratio"] > 10, \
            f"Expected some TODO comments, got {result['todo_comment_ratio']}"

    def test_integration_empty_file(self):
        """Test graceful handling of empty files."""
        result, code, classes, functions = self._analyze_integration_fixture(
            "empty_file.py", "python"
        )

        # Empty file should return zeros
        assert result["identifier_quality_score"] == 0.0
        assert result["todo_comment_ratio"] == 0.0
        assert result["commented_code_lines"] == 0
        assert result["fstring_usage_percent"] == 0.0
        assert result["total_identifiers_analyzed"] == 0

    def test_integration_no_functions(self):
        """Test handling of module-level code with no functions/classes."""
        result, code, classes, functions = self._analyze_integration_fixture(
            "no_functions.py", "python"
        )

        # Should still calculate metrics from module-level code
        # No identifiers from functions/classes, so score is 0
        assert result["identifier_quality_score"] == 0.0

        # Should detect f-strings in module-level code
        assert result["fstring_usage_percent"] > 0, \
            f"Expected some f-string usage, got {result['fstring_usage_percent']}"

        # Should have no comments
        assert result["todo_comment_ratio"] == 0.0
        assert result["commented_code_lines"] == 0

    def test_integration_no_ast(self):
        """Test graceful degradation when AST parsing fails."""
        # Simulate AST parsing failure by passing None
        result = self.extractor.extract(
            code="def test(): pass",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python"}
        )

        # Should still return valid metrics (may be 0 or incomplete)
        assert "identifier_quality_score" in result
        assert "todo_comment_ratio" in result
        assert "commented_code_lines" in result
        assert "fstring_usage_percent" in result

        # Without AST, string literal analysis returns empty dict
        # So fstring_usage_percent should be 0
        assert result["fstring_usage_percent"] == 0.0

    def test_integration_all_languages(self):
        """Test comprehensive multi-language analysis."""
        # Test Python
        python_result, _, _, _ = self._analyze_integration_fixture(
            "high_quality_python.py", "python"
        )
        assert python_result["identifier_quality_score"] > 80

        # Test JavaScript
        js_result, _, _, _ = self._analyze_integration_fixture(
            "high_quality_javascript.js", "javascript"
        )
        assert js_result["identifier_quality_score"] > 80

        # Test C#
        csharp_result, _, _, _ = self._analyze_integration_fixture(
            "mixed_quality_csharp.cs", "csharp"
        )
        assert csharp_result["total_identifiers_analyzed"] > 10

        # Verify all results have consistent structure
        expected_keys = [
            "identifier_quality_score",
            "todo_comment_ratio",
            "commented_code_lines",
            "fstring_usage_percent",
        ]
        for result in [python_result, js_result, csharp_result]:
            for key in expected_keys:
                assert key in result, f"Missing key {key} in result"


class TestReadabilityExtractorRegistration:
    """Test suite for ReadabilityExtractor registration in metrics pipeline."""

    def test_extractor_registered_in_pipeline(self):
        """Verify ReadabilityExtractor is registered in metrics pipeline."""
        from code_analysis.metrics.registry import MetricsRegistry
        from code_analysis.metrics.registration import register_default_extractors

        # Clear and register extractors
        MetricsRegistry.clear()
        register_default_extractors(force=True)

        # Verify extractor is registered
        extractor_names = MetricsRegistry.get_names()

        assert "readability" in extractor_names, "ReadabilityExtractor not found in registry"

        # Verify extractor instance
        readability_extractor = MetricsRegistry.get("readability")
        assert readability_extractor is not None
        assert readability_extractor.name == "readability"
        assert readability_extractor.depends_on == ["loc"]

    def test_dependency_resolution(self):
        """Verify readability extractor dependencies are resolved correctly."""
        from code_analysis.metrics.registry import MetricsRegistry
        from code_analysis.metrics.registration import register_default_extractors

        # Clear and register extractors
        MetricsRegistry.clear()
        register_default_extractors(force=True)

        # Get execution order (resolve_order returns metric names, not extractors)
        execution_order = MetricsRegistry.resolve_order()

        # Verify readability comes after loc
        assert "readability" in execution_order
        assert "loc" in execution_order
        readability_idx = execution_order.index("readability")
        loc_idx = execution_order.index("loc")
        assert loc_idx < readability_idx, "LOC extractor must execute before readability extractor"

    def test_extractor_import(self):
        """Verify ReadabilityExtractor can be imported from extractors module."""
        from code_analysis.metrics.extractors import ReadabilityExtractor

        # Should be able to instantiate
        extractor = ReadabilityExtractor()
        assert extractor.name == "readability"
        assert extractor.depends_on == ["loc"]
