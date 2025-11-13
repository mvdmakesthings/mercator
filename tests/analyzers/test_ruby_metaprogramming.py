"""
Comprehensive tests for Ruby metaprogramming pattern detection.

Tests cover all major metaprogramming patterns:
- define_method
- method_missing
- eval/class_eval/instance_eval/module_eval
- send/public_send/__send__
- Nested and complex combinations
- Edge cases and security anti-patterns
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.analyzers.ruby_metaprogramming_detector import (
    RubyMetaprogrammingDetector,
    MetaprogrammingInfo,
    MetaprogrammingLocation,
)


class TestDefineMethodDetection:
    """Tests for define_method pattern detection."""

    def test_simple_define_method(self):
        """Test detection of simple define_method call."""
        code = '''class Test
  define_method(:hello) do
    "world"
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.define_method_count == 1
        assert len(info.define_method_locations) == 1
        assert info.define_method_locations[0].line == 2

    def test_multiple_define_methods(self):
        """Test detection of multiple define_method calls."""
        code = '''class Test
  define_method(:method1) { "one" }
  define_method(:method2) { "two" }
  define_method(:method3) { "three" }
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.define_method_count == 3
        assert len(info.define_method_locations) == 3

    def test_define_method_in_loop(self):
        """Test detection of define_method in loop."""
        code = '''class Test
  [:add, :subtract].each do |op|
    define_method(op) do |a, b|
      a.send(op, b)
    end
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.define_method_count == 1
        assert len(info.define_method_locations) == 1

    def test_nested_define_method(self):
        """Test detection of nested define_method calls."""
        code = '''class Test
  define_method(:outer) do
    define_method(:inner) { "nested" }
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.define_method_count == 2
        assert len(info.define_method_locations) == 2

    def test_define_method_with_arguments(self):
        """Test detection of define_method with arguments."""
        code = '''class Test
  define_method(:greet) do |name, title = "Mr"|
    "Hello, #{title} #{name}"
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.define_method_count == 1


class TestMethodMissingDetection:
    """Tests for method_missing pattern detection."""

    def test_simple_method_missing(self):
        """Test detection of simple method_missing definition."""
        code = '''class Test
  def method_missing(method_name, *args)
    "dynamic"
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.method_missing_count == 1
        assert len(info.method_missing_locations) == 1
        assert info.method_missing_locations[0].line == 2

    def test_method_missing_with_block(self):
        """Test detection of method_missing with block parameter."""
        code = '''class Test
  def method_missing(method_name, *args, &block)
    yield if block_given?
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.method_missing_count == 1

    def test_multiple_method_missing(self):
        """Test detection of method_missing in multiple classes."""
        code = '''class Test1
  def method_missing(name, *args)
    "test1"
  end
end

class Test2
  def method_missing(name, *args)
    "test2"
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.method_missing_count == 2

    def test_method_missing_with_super(self):
        """Test detection of method_missing calling super."""
        code = '''class Test
  def method_missing(method_name, *args, &block)
    if method_name.to_s.start_with?('find_')
      "finding"
    else
      super
    end
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.method_missing_count == 1


class TestEvalPatternDetection:
    """Tests for eval/class_eval/instance_eval/module_eval pattern detection."""

    def test_basic_eval(self):
        """Test detection of basic eval call."""
        code = '''class Test
  def run_code(code)
    eval(code)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.eval_count == 1
        assert len(info.eval_locations) == 1

    def test_class_eval(self):
        """Test detection of class_eval."""
        code = '''class Test
  class_eval do
    def dynamic_method
      "dynamic"
    end
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.eval_count == 1

    def test_instance_eval(self):
        """Test detection of instance_eval."""
        code = '''class Test
  def configure(&block)
    instance_eval(&block)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.eval_count == 1

    def test_module_eval(self):
        """Test detection of module_eval."""
        code = '''module Test
  module_eval("def test_method; end")
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.eval_count == 1

    def test_multiple_eval_types(self):
        """Test detection of multiple eval types."""
        code = '''class Test
  def test
    eval("code")
    class_eval { }
    instance_eval { }
    module_eval("code")
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.eval_count == 4

    def test_eval_with_binding(self):
        """Test detection of eval with binding."""
        code = '''class Test
  def run(code)
    eval(code, binding)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.eval_count == 1


class TestSendPatternDetection:
    """Tests for send/public_send/__send__ pattern detection."""

    def test_basic_send(self):
        """Test detection of basic send call."""
        code = '''class Test
  def call_method(name)
    send(name)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.send_count == 1
        assert len(info.send_locations) == 1

    def test_public_send(self):
        """Test detection of public_send."""
        code = '''class Test
  def safe_call(name)
    public_send(name)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.send_count == 1

    def test_double_underscore_send(self):
        """Test detection of __send__."""
        code = '''class Test
  def force_call(name)
    __send__(name)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.send_count == 1

    def test_multiple_send_variants(self):
        """Test detection of all send variants."""
        code = '''class Test
  def test
    send(:method1)
    public_send(:method2)
    __send__(:method3)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.send_count == 3

    def test_send_with_arguments(self):
        """Test detection of send with arguments."""
        code = '''class Test
  def call(method, *args)
    send(method, *args)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.send_count == 1

    def test_send_in_loop(self):
        """Test detection of send in loop."""
        code = '''class Test
  def batch_call(methods)
    methods.map { |m| send(m) }
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.send_count == 1


class TestCombinedPatterns:
    """Tests for complex combinations of metaprogramming patterns."""

    def test_define_method_with_send(self):
        """Test detection of define_method containing send."""
        code = '''class Test
  define_method(:dynamic) do |method|
    send(method)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.define_method_count == 1
        assert info.send_count == 1
        assert info.total_patterns == 2

    def test_method_missing_with_send(self):
        """Test detection of method_missing containing send."""
        code = '''class Test
  def method_missing(method, *args)
    send(:handle, method, *args)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.method_missing_count == 1
        assert info.send_count == 1

    def test_class_eval_with_define_method(self):
        """Test detection of class_eval containing define_method."""
        code = '''class Test
  class_eval do
    define_method(:dynamic) { "result" }
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.eval_count == 1
        assert info.define_method_count == 1

    def test_all_patterns_combined(self):
        """Test detection of all pattern types in one class."""
        code = '''class Test
  define_method(:method1) { "one" }

  def method_missing(name, *args)
    "missing"
  end

  def test
    eval("code")
    send(:method1)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.define_method_count == 1
        assert info.method_missing_count == 1
        assert info.eval_count == 1
        assert info.send_count == 1
        assert info.total_patterns == 4


class TestLocationTracking:
    """Tests for accurate location tracking of patterns."""

    def test_location_has_line_number(self):
        """Test that locations include line numbers."""
        code = '''class Test
  define_method(:test) { "test" }
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert len(info.define_method_locations) == 1
        location = info.define_method_locations[0]
        assert location.line == 2
        assert location.column >= 0

    def test_location_has_context(self):
        """Test that locations include code context."""
        code = '''class Test
  define_method(:greet) { "hello" }
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        location = info.define_method_locations[0]
        assert location.context is not None
        assert "define_method" in location.context

    def test_multiple_locations_tracked(self):
        """Test that all pattern locations are tracked."""
        code = '''class Test
  define_method(:method1) { "one" }
  define_method(:method2) { "two" }
  define_method(:method3) { "three" }
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert len(info.define_method_locations) == 3
        lines = [loc.line for loc in info.define_method_locations]
        assert len(set(lines)) == 3  # All different lines


class TestCodeSmellDetection:
    """Tests for code smell detection based on metaprogramming usage."""

    def test_no_smell_with_few_patterns(self):
        """Test that moderate metaprogramming doesn't trigger smell."""
        code = '''class Test
  define_method(:test) { "test" }

  def call(method)
    send(method)
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert not RubyMetaprogrammingDetector.should_flag_as_smell(info)
        assert RubyMetaprogrammingDetector.get_smell_description(info) is None

    def test_smell_with_excessive_patterns(self):
        """Test that excessive metaprogramming triggers smell."""
        code = '''class Test
  define_method(:m1) { }
  define_method(:m2) { }
  define_method(:m3) { }

  def method_missing(name, *args)
    send(:handle, name)
  end

  def test
    eval("code")
    class_eval { }
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert RubyMetaprogrammingDetector.should_flag_as_smell(info)
        smell = RubyMetaprogrammingDetector.get_smell_description(info)
        assert smell is not None
        assert "metaprogramming" in smell.lower()

    def test_smell_with_multiple_method_missing(self):
        """Test that multiple method_missing triggers smell."""
        code = '''class Test1
  def method_missing(name, *args)
    "test1"
  end
end

class Test2
  def method_missing(name, *args)
    "test2"
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert RubyMetaprogrammingDetector.should_flag_as_smell(info)

    def test_smell_with_excessive_eval(self):
        """Test that excessive eval usage triggers smell."""
        code = '''class Test
  def test
    eval("code1")
    eval("code2")
    eval("code3")
    eval("code4")
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert RubyMetaprogrammingDetector.should_flag_as_smell(info)


class TestIntegrationWithAnalyzer:
    """Tests for integration with RubyAnalyzer."""

    def test_analyzer_includes_metaprogramming_info(self):
        """Test that analyzer result includes metaprogramming patterns."""
        code = '''class Test
  define_method(:test) { "test" }
end'''
        analyzer = RubyAnalyzer("/test.rb", code)
        result = analyzer.analyze()

        assert result.metaprogramming_patterns is not None
        assert "define_method_count" in result.metaprogramming_patterns
        assert result.metaprogramming_patterns["define_method_count"] == 1

    def test_analyzer_adds_code_smell_for_excessive_patterns(self):
        """Test that analyzer adds code smell for excessive metaprogramming."""
        code = '''class Test
  define_method(:m1) { }
  define_method(:m2) { }
  define_method(:m3) { }
  define_method(:m4) { }

  def method_missing(name, *args)
    "missing"
  end

  def test
    eval("code")
    send(:method)
  end
end'''
        analyzer = RubyAnalyzer("/test.rb", code)
        result = analyzer.analyze()

        # Should have code smell due to excessive metaprogramming
        assert len(result.code_smells) > 0
        has_metaprogramming_smell = any(
            "metaprogramming" in smell.lower() for smell in result.code_smells
        )
        assert has_metaprogramming_smell

    def test_analyzer_handles_no_metaprogramming(self):
        """Test that analyzer works fine with no metaprogramming."""
        code = '''class Test
  def regular_method
    "regular"
  end
end'''
        analyzer = RubyAnalyzer("/test.rb", code)
        result = analyzer.analyze()

        assert result.metaprogramming_patterns is not None
        assert result.metaprogramming_patterns["total_patterns"] == 0

    def test_full_analysis_with_test_fixture(self):
        """Test full analysis with comprehensive test fixture."""
        # Read the comprehensive test fixture
        import os
        fixture_path = os.path.join(
            os.path.dirname(__file__),
            "..", "code_samples", "ruby", "metaprogramming.rb"
        )

        if os.path.exists(fixture_path):
            with open(fixture_path, 'r') as f:
                code = f.read()

            analyzer = RubyAnalyzer(fixture_path, code)
            result = analyzer.analyze()

            # Should detect many patterns
            assert result.metaprogramming_patterns is not None
            mp = result.metaprogramming_patterns

            # Verify all pattern types are detected
            assert mp["define_method_count"] > 0
            assert mp["method_missing_count"] > 0
            assert mp["eval_count"] > 0
            assert mp["send_count"] > 0

            # Should have locations tracked
            assert len(mp["define_method_locations"]) > 0
            assert len(mp["method_missing_locations"]) > 0
            assert len(mp["eval_locations"]) > 0
            assert len(mp["send_locations"]) > 0

            # Should flag excessive metaprogramming
            assert mp["total_patterns"] > 10


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_empty_code(self):
        """Test handling of empty code."""
        code = ""
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.total_patterns == 0

    def test_syntax_error_handling(self):
        """Test that analyzer handles syntax errors gracefully."""
        code = '''class Test
  define_method(:test) { "test"
end'''  # Missing closing brace
        analyzer = RubyAnalyzer("/test.rb", code)
        result = analyzer.analyze()

        # Should not crash, may have errors
        assert result is not None

    def test_no_false_positives_in_strings(self):
        """Test that patterns in strings aren't detected."""
        code = '''class Test
  def test
    str = "define_method(:fake)"
    puts "send(:not_real)"
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        # Should not detect patterns in strings
        assert info.define_method_count == 0
        assert info.send_count == 0

    def test_no_false_positives_in_comments(self):
        """Test that patterns in comments aren't detected."""
        code = '''class Test
  # This uses define_method
  # Also uses send
  def regular_method
    "regular"
  end
end'''
        detector = RubyMetaprogrammingDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        info = detector.detect_all_patterns(analyzer.ast)

        assert info.define_method_count == 0
        assert info.send_count == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
