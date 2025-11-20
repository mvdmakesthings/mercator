"""Tests for LCOM extractor Ruby module and static class filtering."""

import pytest

from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.metrics.extractors.lcom import LCOMExtractor
from code_analysis.models import ClassInfo, FieldInfo, FunctionInfo


class TestLCOMRubyModuleFiltering:
    """Test that LCOM skips Ruby modules."""

    def test_ruby_module_excluded_from_lcom(self):
        """Test that Ruby modules are not included in LCOM calculation."""
        code = """
module Utilities
  def self.helper
    puts "helping"
  end

  def self.formatter
    puts "formatting"
  end
end
"""
        analyzer = RubyAnalyzer("test.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        # Verify module was extracted with kind="module"
        assert len(classes) == 1
        assert classes[0].kind == "module"
        assert classes[0].name == "Utilities"

        extractor = LCOMExtractor()
        result = extractor.extract(code, classes, [])

        # Module should be skipped - no LCOM calculated
        assert "Utilities" not in result["lcom_per_class"]
        assert result["max_lcom"] == 0
        assert result["avg_lcom"] == 0.0

    def test_ruby_class_included_in_lcom(self):
        """Test that Ruby classes ARE included in LCOM calculation."""
        code = """
class Customer
  attr_accessor :name, :age

  def initialize(name, age)
    @name = name
    @age = age
  end

  def greet
    puts "Hello, \#{@name}"
  end

  def birthday
    @age += 1
  end
end
"""
        analyzer = RubyAnalyzer("test.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        # Verify class was extracted with kind="class" or None
        assert len(classes) == 1
        assert classes[0].kind != "module"
        assert classes[0].name == "Customer"

        extractor = LCOMExtractor()
        result = extractor.extract(code, classes, [])

        # Class should be included in LCOM calculation
        assert "Customer" in result["lcom_per_class"]


class TestLCOMStaticClassFiltering:
    """Test that LCOM skips classes with only static methods."""

    def test_all_static_methods_excluded(self):
        """Test that classes with only static methods are excluded."""
        # Create a mock class with only static methods
        cls = ClassInfo(
            name="StaticHelper",
            doc=None,
            methods=[
                FunctionInfo(
                    name="helper1",
                    signature="def self.helper1",
                    doc=None,
                    metrics=None,
                    is_static=True
                ),
                FunctionInfo(
                    name="helper2",
                    signature="def self.helper2",
                    doc=None,
                    metrics=None,
                    is_static=True
                ),
            ],
            fields=[
                FieldInfo(name="CONSTANT", type="String")
            ],
            kind="class"
        )

        extractor = LCOMExtractor()
        result = extractor.extract("", [cls], [])

        # Static-only class should be skipped
        assert "StaticHelper" not in result["lcom_per_class"]
        assert result["max_lcom"] == 0
        assert result["avg_lcom"] == 0.0

    def test_mixed_static_instance_methods_included(self):
        """Test that classes with both static and instance methods are included."""
        cls = ClassInfo(
            name="MixedClass",
            doc=None,
            methods=[
                FunctionInfo(
                    name="class_method",
                    signature="def self.class_method",
                    doc=None,
                    metrics=None,
                    is_static=True
                ),
                FunctionInfo(
                    name="instance_method",
                    signature="def instance_method",
                    doc=None,
                    metrics=None,
                    is_static=False
                ),
            ],
            fields=[
                FieldInfo(name="instance_var", type="String")
            ],
            kind="class"
        )

        extractor = LCOMExtractor()
        result = extractor.extract("", [cls], [])

        # Mixed class should be included (has instance methods)
        assert "MixedClass" in result["lcom_per_class"]

    def test_all_instance_methods_included(self):
        """Test that classes with only instance methods are included."""
        cls = ClassInfo(
            name="InstanceClass",
            doc=None,
            methods=[
                FunctionInfo(
                    name="method1",
                    signature="def method1",
                    doc=None,
                    metrics=None,
                    is_static=False
                ),
                FunctionInfo(
                    name="method2",
                    signature="def method2",
                    doc=None,
                    metrics=None,
                    is_static=False
                ),
            ],
            fields=[
                FieldInfo(name="field1", type="String"),
                FieldInfo(name="field2", type="Integer"),
            ],
            kind="class"
        )

        extractor = LCOMExtractor()
        result = extractor.extract("", [cls], [])

        # Instance-only class should be included
        assert "InstanceClass" in result["lcom_per_class"]


class TestLCOMFilteringIntegration:
    """Integration tests for LCOM filtering with real Ruby code."""

    def test_mixed_modules_and_classes(self):
        """Test LCOM with a mix of modules and classes."""
        code = """
module Logger
  def self.log(message)
    puts message
  end
end

class User
  attr_reader :name

  def initialize(name)
    @name = name
  end

  def greet
    puts "Hi, \#{@name}"
  end
end

module Formatter
  def self.format(text)
    text.upcase
  end
end
"""
        analyzer = RubyAnalyzer("test.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        # Should have 3 items: 2 modules + 1 class
        assert len(classes) == 3

        extractor = LCOMExtractor()
        result = extractor.extract(code, classes, [])

        # Only User class should have LCOM calculated
        assert "User" in result["lcom_per_class"]
        assert "Logger" not in result["lcom_per_class"]
        assert "Formatter" not in result["lcom_per_class"]

        # Only 1 class with LCOM
        assert len(result["lcom_per_class"]) == 1

    def test_ruby_class_with_class_methods(self):
        """Test Ruby class that has both class and instance methods."""
        code = """
class Configuration
  @settings = {}

  def self.set(key, value)
    @settings[key] = value
  end

  def self.get(key)
    @settings[key]
  end

  def initialize
    @local_config = {}
  end

  def set_local(key, value)
    @local_config[key] = value
  end

  def get_local(key)
    @local_config[key]
  end
end
"""
        analyzer = RubyAnalyzer("test.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        assert len(classes) == 1
        assert classes[0].name == "Configuration"

        extractor = LCOMExtractor()
        result = extractor.extract(code, classes, [])

        # Class has both static and instance methods, should be included
        assert "Configuration" in result["lcom_per_class"]


class TestLCOMHelperMethod:
    """Test the _should_skip_lcom helper method directly."""

    def test_should_skip_module(self):
        """Test that modules are marked for skipping."""
        cls = ClassInfo(
            name="TestModule",
            doc=None,
            methods=[],
            kind="module"
        )

        extractor = LCOMExtractor()
        assert extractor._should_skip_lcom(cls) is True

    def test_should_skip_all_static(self):
        """Test that all-static classes are marked for skipping."""
        cls = ClassInfo(
            name="StaticUtil",
            doc=None,
            methods=[
                FunctionInfo(
                    name="util1",
                    signature="def self.util1",
                    doc=None,
                    metrics=None,
                    is_static=True
                ),
            ],
            kind="class"
        )

        extractor = LCOMExtractor()
        assert extractor._should_skip_lcom(cls) is True

    def test_should_not_skip_instance_class(self):
        """Test that instance classes are NOT marked for skipping."""
        cls = ClassInfo(
            name="NormalClass",
            doc=None,
            methods=[
                FunctionInfo(
                    name="method1",
                    signature="def method1",
                    doc=None,
                    metrics=None,
                    is_static=False
                ),
            ],
            kind="class"
        )

        extractor = LCOMExtractor()
        assert extractor._should_skip_lcom(cls) is False

    def test_should_not_skip_mixed_class(self):
        """Test that mixed static/instance classes are NOT marked for skipping."""
        cls = ClassInfo(
            name="MixedClass",
            doc=None,
            methods=[
                FunctionInfo(
                    name="class_method",
                    signature="def self.class_method",
                    doc=None,
                    metrics=None,
                    is_static=True
                ),
                FunctionInfo(
                    name="instance_method",
                    signature="def instance_method",
                    doc=None,
                    metrics=None,
                    is_static=False
                ),
            ],
            kind="class"
        )

        extractor = LCOMExtractor()
        assert extractor._should_skip_lcom(cls) is False

    def test_should_not_skip_empty_methods(self):
        """Test that classes with no methods are NOT skipped (edge case)."""
        cls = ClassInfo(
            name="EmptyClass",
            doc=None,
            methods=[],
            kind="class"
        )

        extractor = LCOMExtractor()
        # Empty methods list should not trigger all_static=True
        assert extractor._should_skip_lcom(cls) is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
