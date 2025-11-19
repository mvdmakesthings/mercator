"""
Tests for ReadabilityExtractor - Integration and registration tests.

This module tests:
- End-to-end integration with real code samples
- Multi-language support (Python, JavaScript, C#)
- Edge cases (empty files, no functions)
- Metrics registry registration
"""

from code_analysis.metrics.extractors.readability import ReadabilityExtractor


class TestReadabilityIntegration:
    """Test suite for readability integration tests."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = ReadabilityExtractor()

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
