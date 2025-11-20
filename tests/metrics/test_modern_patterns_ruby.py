"""
Tests for ModernPatternsExtractor - Ruby patterns.

This module tests Ruby 2.3+ and 3.0+ modern pattern detection:
- String interpolation (#{}) - modern string formatting
- Safe navigation operator (&.) - nil-safe chaining (Ruby 2.3+)
- Symbol-to-proc (&:method_name) - idiomatic block shorthand
- Frozen strings (.freeze) - immutable constants
- Keyword arguments - named parameters
- Endless methods - single-expression syntax (Ruby 3.0+)
- Pattern matching (case/in) - structural matching (Ruby 2.7+/3.0+)
"""

import os
from typing import List
from unittest.mock import Mock

from code_analysis.models import ClassInfo, FunctionInfo


def create_mock_node(node_type: str, children: List = None, text: bytes = b""):
    """
    Create a mock Tree-sitter node for testing.

    Args:
        node_type: The type of AST node (e.g., "call", "keyword_parameter")
        children: Optional list of child nodes
        text: Optional text content as bytes

    Returns:
        Mock object representing a Tree-sitter AST node
    """
    node = Mock()
    node.type = node_type
    node.children = children if children is not None else []
    node.text = text
    return node


class TestModernPatternsRuby:
    """Test suite for Ruby modern pattern detection."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
        self.extractor = ModernPatternsExtractor()

    # ========================================================================
    # Ruby Pattern Tests (10 unit tests)
    # ========================================================================

    def test_ruby_safe_navigation_detection(self):
        """Test detection of safe navigation operator (&.)."""
        call_node = create_mock_node("call", text=b"user&.profile")
        ast_root = create_mock_node("program", [call_node])

        result = self.extractor.extract(
            code="user&.profile",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["safe_navigation"] == 1

    def test_ruby_symbol_to_proc_detection(self):
        """Test detection of symbol-to-proc (&:method_name)."""
        simple_symbol = create_mock_node("simple_symbol")
        block_arg = create_mock_node("block_argument", [simple_symbol])
        ast_root = create_mock_node("program", [block_arg])

        result = self.extractor.extract(
            code="users.map(&:name)",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["symbol_to_proc"] == 1

    def test_ruby_keyword_argument_detection(self):
        """Test detection of keyword arguments."""
        kw_param1 = create_mock_node("keyword_parameter")
        kw_param2 = create_mock_node("keyword_parameter")
        method_def = create_mock_node("method", [kw_param1, kw_param2])
        ast_root = create_mock_node("program", [method_def])

        result = self.extractor.extract(
            code="def test(name:, age:); end",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["keyword_args"] == 2

    def test_ruby_pattern_matching_detection(self):
        """Test detection of pattern matching (case/in)."""
        case_match = create_mock_node("case_match")
        ast_root = create_mock_node("program", [case_match])

        result = self.extractor.extract(
            code="case x\nin { a: 1 }\n  true\nend",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["pattern_matching"] == 1

    def test_ruby_endless_method_detection(self):
        """Test detection of endless methods (Ruby 3.0+)."""
        method = FunctionInfo(
            name="double",
            signature="def double(n) = n * 2",
            parameters=[],
            doc=None,
            metrics={},
            attributes=["endless_method"],
        )

        result = self.extractor.extract(
            code="def double(n) = n * 2",
            classes=[],
            functions=[method],
            ast_root=create_mock_node("program", []),
            context={"language": "ruby"},
        )

        assert result["endless_methods"] == 1

    def test_ruby_chained_safe_navigation(self):
        """Test multiple chained safe navigation operators."""
        call1 = create_mock_node("call", text=b"user&.profile")
        call2 = create_mock_node("call", text=b"profile&.email")
        ast_root = create_mock_node("program", [call1, call2])

        result = self.extractor.extract(
            code="user&.profile&.email",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["safe_navigation"] == 2

    def test_ruby_modernization_score(self):
        """Test Ruby modernization score calculation."""
        # Build AST with multiple modern patterns
        safe_nav = create_mock_node("call", text=b"user&.name")
        simple_symbol = create_mock_node("simple_symbol")
        block_arg = create_mock_node("block_argument", [simple_symbol])
        kw_param = create_mock_node("keyword_parameter")
        case_match = create_mock_node("case_match")

        ast_root = create_mock_node("program", [
            safe_nav, block_arg, kw_param, case_match
        ])

        method = FunctionInfo(
            name="test",
            signature="def test = 42",
            parameters=[],
            doc=None,
            metrics={},
            attributes=["endless_method"],
        )

        result = self.extractor.extract(
            code="# Ruby modern patterns",
            classes=[],
            functions=[method],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        # Should have positive modernization score
        assert result["modernization_score"] > 0
        assert result["modern_pattern_diversity"] == 5

    def test_ruby_pattern_diversity_metric(self):
        """Test modern pattern diversity calculation."""
        # Only one type of pattern used (multiple times)
        safe_nav1 = create_mock_node("call", text=b"a&.b")
        safe_nav2 = create_mock_node("call", text=b"c&.d")
        safe_nav3 = create_mock_node("call", text=b"e&.f")
        ast_root = create_mock_node("program", [safe_nav1, safe_nav2, safe_nav3])

        result = self.extractor.extract(
            code="a&.b; c&.d; e&.f",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        # Only 1 pattern type used despite 3 occurrences
        assert result["modern_pattern_diversity"] == 1

    def test_ruby_endless_method_in_class(self):
        """Test endless method detection in class methods."""
        method = FunctionInfo(
            name="value",
            signature="def value = @value",
            parameters=[],
            doc=None,
            metrics={},
            attributes=["endless_method"],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method],
        )

        result = self.extractor.extract(
            code="class TestClass\n  def value = @value\nend",
            classes=[cls],
            functions=[],
            ast_root=create_mock_node("program", []),
            context={"language": "ruby"},
        )

        assert result["endless_methods"] == 1

    def test_ruby_multiple_keyword_args_in_method(self):
        """Test multiple keyword arguments in single method."""
        kw1 = create_mock_node("keyword_parameter")
        kw2 = create_mock_node("keyword_parameter")
        kw3 = create_mock_node("keyword_parameter")
        method_node = create_mock_node("method", [kw1, kw2, kw3])
        ast_root = create_mock_node("program", [method_node])

        result = self.extractor.extract(
            code="def process(name:, age:, email:); end",
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        assert result["keyword_args"] == 3

    def test_ruby_string_interpolation_detection(self):
        """Test detection of string interpolation #{}."""
        code = '''
        name = "Alice"
        puts "Hello #{name}"
        puts "User #{user.id}: #{user.name}"
        '''

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=create_mock_node("program", []),
            context={"language": "ruby"},
        )

        # Should detect 3 interpolations total
        assert result["string_interpolation"] == 3

    def test_ruby_string_interpolation_excludes_comments(self):
        """Test that string interpolation in comments is excluded."""
        code = '''
        # This is a comment with #{fake_interpolation}
        puts "Real #{interpolation}"
        # Another comment #{not_counted}
        '''

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=create_mock_node("program", []),
            context={"language": "ruby"},
        )

        # Should only count the real interpolation, not comments
        assert result["string_interpolation"] == 1

    def test_ruby_frozen_strings_detection(self):
        """Test detection of .freeze for frozen strings."""
        code = '''
        CONSTANT = 'value'.freeze
        TAGS = %i[tag1 tag2 tag3].freeze
        DEFAULT_CONFIG = { key: 'value' }.freeze
        '''

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=create_mock_node("program", []),
            context={"language": "ruby"},
        )

        # Should detect 3 .freeze usages
        assert result["frozen_strings"] == 3

    def test_ruby_frozen_strings_excludes_comments(self):
        """Test that .freeze in comments is excluded."""
        code = '''
        # Comment about .freeze
        CONSTANT = 'value'.freeze
        # Another .freeze comment
        '''

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=create_mock_node("program", []),
            context={"language": "ruby"},
        )

        # Should only count the real .freeze, not comments
        assert result["frozen_strings"] == 1

    def test_ruby_all_modern_patterns_combined(self):
        """Test all Ruby modern patterns detected together."""
        code = '''
        CONSTANT = 'value'.freeze
        puts "Hello #{name}"
        user&.profile&.email
        users.map(&:name)
        def process(name:, age:); end
        '''

        # Create AST with various pattern nodes
        safe_nav1 = create_mock_node("call", text=b"user&.profile")
        safe_nav2 = create_mock_node("call", text=b"profile&.email")
        simple_symbol = create_mock_node("simple_symbol")
        block_arg = create_mock_node("block_argument", [simple_symbol])
        kw_param1 = create_mock_node("keyword_parameter")
        kw_param2 = create_mock_node("keyword_parameter")

        ast_root = create_mock_node("program", [
            safe_nav1, safe_nav2, block_arg, kw_param1, kw_param2
        ])

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        # Verify all patterns detected
        assert result["string_interpolation"] == 1
        assert result["frozen_strings"] == 1
        assert result["safe_navigation"] == 2
        assert result["symbol_to_proc"] == 1
        assert result["keyword_args"] == 2

        # Diversity should be 5 (5 different pattern types)
        assert result["modern_pattern_diversity"] == 5

        # Score should be positive
        assert result["modernization_score"] > 0

    def test_ruby_modernization_score_weighted_calculation(self):
        """Test that modernization score uses weighted calculation."""
        code = '''
        # String interpolation has weight 1.5 (highest)
        puts "Hello #{name}"
        # Safe navigation has weight 1.2
        user&.name
        '''

        safe_nav = create_mock_node("call", text=b"user&.name")
        ast_root = create_mock_node("program", [safe_nav])

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=ast_root,
            context={"language": "ruby"},
        )

        # Should have positive score
        assert result["modernization_score"] > 0
        # With 2 patterns, score should be moderate
        assert result["modernization_score"] < 100
        # Diversity is 2
        assert result["modern_pattern_diversity"] == 2

    # ========================================================================
    # Integration Tests (1 test)
    # ========================================================================

    def _analyze_ruby_fixture(self, fixture_name: str):
        """Helper to analyze a Ruby fixture file."""
        from code_analysis.analyzers.ruby import RubyAnalyzer

        fixture_path = os.path.join(
            os.path.dirname(__file__),
            "../code_samples/modern_patterns/ruby",
            fixture_name
        )

        with open(fixture_path, "r") as f:
            code = f.read()

        analyzer = RubyAnalyzer(fixture_path, code)
        classes = analyzer.extract_classes(analyzer.ast)
        functions = analyzer.extract_functions(analyzer.ast)

        result = self.extractor.extract(
            code=code,
            classes=classes,
            functions=functions,
            ast_root=analyzer.ast,
            context={"language": "ruby"}
        )

        return result, classes, functions

    def test_integration_ruby_complex_example(self):
        """Test analysis of Ruby file with complex modern patterns."""
        result, classes, functions = self._analyze_ruby_fixture("complex_example.rb")

        # Verify all Ruby modern patterns
        assert result["string_interpolation"] >= 5, "Expected at least 5 string interpolations"
        assert result["safe_navigation"] >= 6, "Expected at least 6 safe navigation uses"
        assert result["symbol_to_proc"] >= 4, "Expected at least 4 symbol-to-proc uses"
        assert result["frozen_strings"] >= 3, "Expected at least 3 frozen strings"
        assert result["keyword_args"] >= 6, "Expected at least 6 keyword arguments"
        assert result["endless_methods"] >= 3, "Expected at least 3 endless methods"
        assert result["pattern_matching"] >= 2, "Expected at least 2 pattern matches"
        assert result["modern_pattern_diversity"] >= 5, "Expected diverse pattern usage"
        assert result["modernization_score"] > 50, "Expected high modernization score"
