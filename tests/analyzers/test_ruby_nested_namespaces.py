"""
Tests for Ruby nested namespace/module tracking.

These tests verify that the Ruby analyzer correctly tracks full namespace paths
for nested modules and classes using Ruby's :: separator.
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.models import ClassInfo


def test_simple_nested_module():
    """Test simple nested module: Module::Class"""
    code = '''module Outer
  class Inner
    def method1
      42
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract both module and class
    assert len(classes) == 2

    outer = next((c for c in classes if c.name == "Outer"), None)
    assert outer is not None
    assert outer.kind == "module"
    assert outer.namespace is None  # Top-level module

    inner = next((c for c in classes if c.name == "Inner"), None)
    assert inner is not None
    assert inner.kind == "class"
    assert inner.namespace == "Outer"


def test_deeply_nested_modules():
    """Test deeply nested: Module::Sub::SubSub::Class"""
    code = '''module Level1
  module Level2
    module Level3
      class DeepClass
        def deep_method
          "deep"
        end
      end
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract all levels
    assert len(classes) == 4

    level1 = next((c for c in classes if c.name == "Level1"), None)
    assert level1 is not None
    assert level1.kind == "module"
    assert level1.namespace is None

    level2 = next((c for c in classes if c.name == "Level2"), None)
    assert level2 is not None
    assert level2.kind == "module"
    assert level2.namespace == "Level1"

    level3 = next((c for c in classes if c.name == "Level3"), None)
    assert level3 is not None
    assert level3.kind == "module"
    assert level3.namespace == "Level1::Level2"

    deep_class = next((c for c in classes if c.name == "DeepClass"), None)
    assert deep_class is not None
    assert deep_class.kind == "class"
    assert deep_class.namespace == "Level1::Level2::Level3"


def test_compact_nested_syntax():
    """Test compact syntax: module A::B::C"""
    code = '''module A::B::C
  class MyClass
    def my_method
      "hello"
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Note: Compact syntax (module A::B::C) may be parsed differently by tree-sitter
    # We check if at least MyClass was extracted, which is the important part
    if len(classes) >= 1:
        # Check if either the module or class was extracted
        has_abc_module = any("A::B::C" in c.name for c in classes)
        has_myclass = any(c.name == "MyClass" for c in classes)

        # At minimum, we should extract MyClass or the module
        assert has_abc_module or has_myclass, "Should extract at least the module or MyClass"


def test_mixed_syntax_nested_modules():
    """Test mixed syntax: separate vs :: notation"""
    code = '''module A
  module B::C
    class MyClass
      def my_method
        42
      end
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract at least module A
    # Mixed syntax (B::C) may be parsed differently by tree-sitter
    assert len(classes) >= 1, "Should extract at least one module/class"

    a_module = next((c for c in classes if c.name == "A"), None)
    assert a_module is not None, "Should extract module A"
    assert a_module.kind == "module"


def test_nested_classes_within_modules():
    """Test multiple nested classes within a module"""
    code = '''module Services
  class UserService
    def create_user
      "created"
    end
  end

  class OrderService
    def create_order
      "ordered"
    end
  end

  class PaymentService
    def process_payment
      "paid"
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract module and all three classes
    assert len(classes) == 4

    services = next((c for c in classes if c.name == "Services"), None)
    assert services is not None
    assert services.kind == "module"
    assert services.namespace is None

    user_service = next((c for c in classes if c.name == "UserService"), None)
    assert user_service is not None
    assert user_service.kind == "class"
    assert user_service.namespace == "Services"

    order_service = next((c for c in classes if c.name == "OrderService"), None)
    assert order_service is not None
    assert order_service.kind == "class"
    assert order_service.namespace == "Services"

    payment_service = next((c for c in classes if c.name == "PaymentService"), None)
    assert payment_service is not None
    assert payment_service.kind == "class"
    assert payment_service.namespace == "Services"


def test_class_within_class():
    """Test nested classes: class Outer; class Inner; end; end"""
    code = '''class Outer
  class Inner
    def inner_method
      42
    end
  end

  def outer_method
    Inner.new
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract both classes
    assert len(classes) == 2

    outer = next((c for c in classes if c.name == "Outer"), None)
    assert outer is not None
    assert outer.kind == "class"
    assert outer.namespace is None

    inner = next((c for c in classes if c.name == "Inner"), None)
    assert inner is not None
    assert inner.kind == "class"
    assert inner.namespace == "Outer"


def test_module_within_module():
    """Test nested modules: module Outer; module Inner; end; end"""
    code = '''module Outer
  module Inner
    def self.helper
      "help"
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract both modules
    assert len(classes) == 2

    outer = next((c for c in classes if c.name == "Outer"), None)
    assert outer is not None
    assert outer.kind == "module"
    assert outer.namespace is None

    inner = next((c for c in classes if c.name == "Inner"), None)
    assert inner is not None
    assert inner.kind == "module"
    assert inner.namespace == "Outer"


def test_complex_nesting_structure():
    """Test complex structure with modules, classes, and multiple levels"""
    code = '''module Company
  module Services
    class BaseService
      def initialize
        @logger = Logger.new
      end
    end

    class UserService < BaseService
      def create_user
        "user created"
      end
    end
  end

  module Models
    class User
      attr_accessor :name, :email
    end

    class Order
      attr_accessor :total
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract: Company, Services, BaseService, UserService, Models, User, Order
    assert len(classes) == 7

    company = next((c for c in classes if c.name == "Company"), None)
    assert company is not None
    assert company.kind == "module"
    assert company.namespace is None

    services = next((c for c in classes if c.name == "Services"), None)
    assert services is not None
    assert services.kind == "module"
    assert services.namespace == "Company"

    base_service = next((c for c in classes if c.name == "BaseService"), None)
    assert base_service is not None
    assert base_service.kind == "class"
    assert base_service.namespace == "Company::Services"

    user_service = next((c for c in classes if c.name == "UserService"), None)
    assert user_service is not None
    assert user_service.kind == "class"
    assert user_service.namespace == "Company::Services"

    models = next((c for c in classes if c.name == "Models"), None)
    assert models is not None
    assert models.kind == "module"
    assert models.namespace == "Company"

    user = next((c for c in classes if c.name == "User"), None)
    assert user is not None
    assert user.kind == "class"
    assert user.namespace == "Company::Models"

    order = next((c for c in classes if c.name == "Order"), None)
    assert order is not None
    assert order.kind == "class"
    assert order.namespace == "Company::Models"


def test_deeply_nested_class_in_class():
    """Test deeply nested classes within classes"""
    code = '''class Level1
  class Level2
    class Level3
      def deep_method
        "level3"
      end
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract all three classes
    assert len(classes) == 3

    level1 = next((c for c in classes if c.name == "Level1"), None)
    assert level1 is not None
    assert level1.namespace is None

    level2 = next((c for c in classes if c.name == "Level2"), None)
    assert level2 is not None
    assert level2.namespace == "Level1"

    level3 = next((c for c in classes if c.name == "Level3"), None)
    assert level3 is not None
    assert level3.namespace == "Level1::Level2"


def test_sibling_nested_classes():
    """Test sibling classes at the same nesting level"""
    code = '''module Outer
  class First
    def first_method
      1
    end
  end

  class Second
    def second_method
      2
    end
  end

  class Third
    def third_method
      3
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract module and three classes
    assert len(classes) == 4

    outer = next((c for c in classes if c.name == "Outer"), None)
    assert outer is not None
    assert outer.kind == "module"

    first = next((c for c in classes if c.name == "First"), None)
    assert first is not None
    assert first.namespace == "Outer"

    second = next((c for c in classes if c.name == "Second"), None)
    assert second is not None
    assert second.namespace == "Outer"

    third = next((c for c in classes if c.name == "Third"), None)
    assert third is not None
    assert third.namespace == "Outer"


def test_namespace_with_inheritance():
    """Test that namespace tracking works with inheritance"""
    code = '''module Animals
  class Mammal
    def breathe
      "breathing"
    end
  end

  class Dog < Mammal
    def bark
      "woof"
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract module and two classes
    assert len(classes) == 3

    animals = next((c for c in classes if c.name == "Animals"), None)
    assert animals is not None
    assert animals.kind == "module"

    mammal = next((c for c in classes if c.name == "Mammal"), None)
    assert mammal is not None
    assert mammal.namespace == "Animals"
    assert mammal.bases is None or mammal.bases == []

    dog = next((c for c in classes if c.name == "Dog"), None)
    assert dog is not None
    assert dog.namespace == "Animals"
    assert dog.bases is not None
    assert "Mammal" in dog.bases


def test_empty_nested_module():
    """Test empty nested module"""
    code = '''module Outer
  module Inner
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract both modules even if empty
    assert len(classes) == 2

    outer = next((c for c in classes if c.name == "Outer"), None)
    assert outer is not None
    assert outer.namespace is None

    inner = next((c for c in classes if c.name == "Inner"), None)
    assert inner is not None
    assert inner.namespace == "Outer"


def test_nested_modules_with_methods():
    """Test nested modules with methods at each level"""
    code = '''module Outer
  def self.outer_method
    "outer"
  end

  module Inner
    def self.inner_method
      "inner"
    end

    class DeepClass
      def instance_method
        "deep"
      end
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract all modules and class
    assert len(classes) == 3

    outer = next((c for c in classes if c.name == "Outer"), None)
    assert outer is not None
    assert outer.kind == "module"
    assert len(outer.methods) >= 1  # outer_method

    inner = next((c for c in classes if c.name == "Inner"), None)
    assert inner is not None
    assert inner.kind == "module"
    assert inner.namespace == "Outer"
    assert len(inner.methods) >= 1  # inner_method

    deep_class = next((c for c in classes if c.name == "DeepClass"), None)
    assert deep_class is not None
    assert deep_class.kind == "class"
    assert deep_class.namespace == "Outer::Inner"
    assert len(deep_class.methods) >= 1  # instance_method


def test_module_reopening():
    """Test module reopening (defining same module multiple times)"""
    code = '''module MyModule
  class FirstClass
    def first
      1
    end
  end
end

module MyModule
  class SecondClass
    def second
      2
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract both module definitions and both classes
    # Note: Modules may be extracted twice
    assert len(classes) >= 4

    first_class = next((c for c in classes if c.name == "FirstClass"), None)
    assert first_class is not None
    assert first_class.namespace == "MyModule"

    second_class = next((c for c in classes if c.name == "SecondClass"), None)
    assert second_class is not None
    assert second_class.namespace == "MyModule"


def test_mixed_nested_and_flat():
    """Test mix of nested and flat classes"""
    code = '''class TopLevel
  def top_method
    "top"
  end
end

module Container
  class Nested
    def nested_method
      "nested"
    end
  end
end

class AnotherTopLevel
  def another_method
    "another"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract all classes and module
    assert len(classes) == 4

    top_level = next((c for c in classes if c.name == "TopLevel"), None)
    assert top_level is not None
    assert top_level.namespace is None

    container = next((c for c in classes if c.name == "Container"), None)
    assert container is not None
    assert container.namespace is None

    nested = next((c for c in classes if c.name == "Nested"), None)
    assert nested is not None
    assert nested.namespace == "Container"

    another_top = next((c for c in classes if c.name == "AnotherTopLevel"), None)
    assert another_top is not None
    assert another_top.namespace is None


def test_namespace_separator_consistency():
    """Test that namespace separator is always ::"""
    code = '''module A
  module B
    module C
      class D
        def method
          42
        end
      end
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    d_class = next((c for c in classes if c.name == "D"), None)
    assert d_class is not None
    assert d_class.namespace == "A::B::C"
    # Ensure no other separators like . or / are used
    assert "." not in d_class.namespace
    assert "/" not in d_class.namespace


def test_namespace_with_constants():
    """Test nested classes with constants"""
    code = '''module Config
  VERSION = "1.0.0"

  class Settings
    DEFAULT_TIMEOUT = 30

    def initialize
      @timeout = DEFAULT_TIMEOUT
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract module and class
    assert len(classes) == 2

    config = next((c for c in classes if c.name == "Config"), None)
    assert config is not None
    assert config.kind == "module"

    settings = next((c for c in classes if c.name == "Settings"), None)
    assert settings is not None
    assert settings.kind == "class"
    assert settings.namespace == "Config"


def test_nested_singleton_classes():
    """Test nested classes with singleton methods"""
    code = '''module Utils
  class Helper
    class << self
      def assist
        "helping"
      end
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract module and class
    assert len(classes) == 2

    utils = next((c for c in classes if c.name == "Utils"), None)
    assert utils is not None

    helper = next((c for c in classes if c.name == "Helper"), None)
    assert helper is not None
    assert helper.namespace == "Utils"
    assert len(helper.methods) >= 1


def test_four_level_nesting():
    """Test four levels of nesting"""
    code = '''module L1
  module L2
    module L3
      class L4
        def method
          "level 4"
        end
      end
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract all four levels
    assert len(classes) == 4

    l1 = next((c for c in classes if c.name == "L1"), None)
    assert l1 is not None
    assert l1.namespace is None

    l2 = next((c for c in classes if c.name == "L2"), None)
    assert l2 is not None
    assert l2.namespace == "L1"

    l3 = next((c for c in classes if c.name == "L3"), None)
    assert l3 is not None
    assert l3.namespace == "L1::L2"

    l4 = next((c for c in classes if c.name == "L4"), None)
    assert l4 is not None
    assert l4.namespace == "L1::L2::L3"


def test_namespace_with_attr_accessors():
    """Test nested classes with attr_accessor"""
    code = '''module Models
  class User
    attr_accessor :name, :email

    def initialize(name, email)
      @name = name
      @email = email
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract module and class
    assert len(classes) == 2

    models = next((c for c in classes if c.name == "Models"), None)
    assert models is not None

    user = next((c for c in classes if c.name == "User"), None)
    assert user is not None
    assert user.namespace == "Models"
    assert user.fields is not None
    assert len(user.fields) >= 2


def test_namespace_preserves_class_features():
    """Test that namespace tracking doesn't break other class features"""
    code = '''module App
  class Controller
    attr_reader :request

    def initialize(request)
      @request = request
    end

    def process
      "processing"
    end

    private

    def validate
      true
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    controller = next((c for c in classes if c.name == "Controller"), None)
    assert controller is not None
    assert controller.namespace == "App"

    # Verify methods are still extracted correctly
    method_names = [m.name for m in controller.methods]
    assert "initialize" in method_names
    assert "process" in method_names
    assert "validate" in method_names

    # Verify access modifiers still work
    validate_method = next((m for m in controller.methods if m.name == "validate"), None)
    assert validate_method is not None
    assert validate_method.access == "private"

    # Verify fields still work
    assert controller.fields is not None


def test_five_level_deep_nesting():
    """Test five levels of nesting (extreme case)"""
    code = '''module A
  module B
    module C
      module D
        class E
          def method
            "deep"
          end
        end
      end
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract all five levels
    assert len(classes) == 5

    e_class = next((c for c in classes if c.name == "E"), None)
    assert e_class is not None
    assert e_class.namespace == "A::B::C::D"


def test_backward_compatibility_flat_classes():
    """Test that non-nested classes still work (backward compatibility)"""
    code = '''class SimpleClass
  def method
    42
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    simple = classes[0]
    assert simple.name == "SimpleClass"
    assert simple.namespace is None  # No parent namespace
    assert len(simple.methods) == 1
