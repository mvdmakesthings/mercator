"""
Tests for HalsteadExtractor - Language-specific extraction.

This module tests Halstead metrics for different programming languages:
- C# style code
- JavaScript style code
- Ruby style code
- String and numeric literals
- Fallback text-based extraction
"""

from code_analysis.metrics.extractors.halstead import HalsteadExtractor


class TestHalsteadLanguageSpecific:
    """Test suite for language-specific Halstead extraction."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = HalsteadExtractor()

    # ========================================================================
    # String and Literal Tests
    # ========================================================================

    def test_extract_with_string_literals(self):
        """Test with string literals."""
        code = """
        message = "Hello"
        greeting = 'World'
        """
        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # String literals should be counted as operands
        assert result["halstead_vocabulary"] > 4
        assert result["halstead_length"] > 4

    def test_extract_with_numeric_literals(self):
        """Test with various numeric literals."""
        code = """
        a = 42
        b = 3.14
        c = 0x1F
        d = 1e10
        """
        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # All numeric literals should be counted
        # Note: Hex and scientific notation may not be fully parsed by regex
        assert result["halstead_vocabulary"] >= 7  # At least: =, a, b, c, d, and some literals

    # ========================================================================
    # Language-Specific Tests
    # ========================================================================

    def test_extract_csharp_style_code(self):
        """Test with C#-style code."""
        code = """
        public int Calculate(int a, int b) {
            int result = a + b;
            return result;
        }
        """
        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["halstead_vocabulary"] > 8
        assert result["halstead_length"] > 8

    def test_extract_javascript_style_code(self):
        """Test with JavaScript-style code."""
        code = """
        const sum = (a, b) => {
            return a + b;
        };
        """
        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["halstead_vocabulary"] > 6
        assert result["halstead_length"] > 6

    def test_extract_ruby_style_code(self):
        """Test with Ruby-style code."""
        code = """
        def calculate(a, b)
            result = a + b
            return result
        end
        """
        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["halstead_vocabulary"] > 6
        assert result["halstead_length"] > 6

    # ========================================================================
    # Fallback Method Tests
    # ========================================================================

    def test_calculate_from_text_fallback(self):
        """Test the text-based fallback calculation method."""
        code = "x = a + b"
        result = self.extractor._calculate_from_text(code)

        assert result["halstead_vocabulary"] > 0
        assert result["halstead_length"] > 0
        assert "halstead_volume" in result
        assert "halstead_difficulty" in result
        assert "halstead_effort" in result

    def test_fallback_with_complex_code(self):
        """Test fallback with complex code."""
        code = """
        def factorial(n):
            if n <= 1:
                return 1
            else:
                return n * factorial(n - 1)
        """
        result = self.extractor._calculate_from_text(code)

        # Should identify multiple operators and operands
        assert result["halstead_vocabulary"] > 10
        assert result["halstead_length"] > 10
