"""
Tests for ReadabilityExtractor - String literal analysis.

This module tests string formatting metrics including:
- Python f-strings vs legacy formatting
- JavaScript template literals vs concatenation
- Language detection from function signatures
- Modern vs legacy string formatting patterns
"""

from code_analysis.models import FunctionInfo
from code_analysis.metrics.extractors.readability import ReadabilityExtractor


class TestReadabilityStrings:
    """Test suite for string literal analysis."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = ReadabilityExtractor()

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
