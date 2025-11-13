# Comprehensive test fixture for Ruby nested namespace/module tracking
# Tests various nesting patterns and syntax styles

# Simple nested module: Module::Class
module Outer
  class Inner
    def method1
      42
    end
  end
end

# Deeply nested modules: Module::Sub::SubSub::Class
module Level1
  module Level2
    module Level3
      class DeepClass
        def deep_method
          "deep"
        end
      end
    end
  end
end

# Compact syntax: module A::B::C
module A::B::C
  class MyClass
    def my_method
      "hello"
    end
  end
end

# Mixed syntax: separate vs :: notation
module MixedOuter
  module MixedInner::Nested
    class MixedClass
      def mixed_method
        42
      end
    end
  end
end

# Multiple classes in a module
module Services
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
end

# Class within class
class OuterClass
  class InnerClass
    def inner_method
      42
    end
  end

  def outer_method
    InnerClass.new
  end
end

# Module within module
module OuterModule
  module InnerModule
    def self.helper
      "help"
    end
  end
end

# Complex nesting structure
module Company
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
end

# Deeply nested class in class
class Class1
  class Class2
    class Class3
      def deep_method
        "level3"
      end
    end
  end
end

# Sibling nested classes
module Container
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
end

# Namespace with inheritance
module Animals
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
end

# Empty nested module
module EmptyOuter
  module EmptyInner
  end
end

# Nested modules with methods at each level
module MethodOuter
  def self.outer_method
    "outer"
  end

  module MethodInner
    def self.inner_method
      "inner"
    end

    class MethodDeepClass
      def instance_method
        "deep"
      end
    end
  end
end

# Module reopening (defining same module multiple times)
module ReopenedModule
  class FirstClass
    def first
      1
    end
  end
end

module ReopenedModule
  class SecondClass
    def second
      2
    end
  end
end

# Mix of nested and flat classes
class FlatTopLevel
  def top_method
    "top"
  end
end

module NestedContainer
  class NestedClass
    def nested_method
      "nested"
    end
  end
end

class AnotherFlatTopLevel
  def another_method
    "another"
  end
end

# Four level nesting
module L1
  module L2
    module L3
      class L4
        def method
          "level 4"
        end
      end
    end
  end
end

# Namespace with attr_accessors
module ModelsNS
  class User
    attr_accessor :name, :email

    def initialize(name, email)
      @name = name
      @email = email
    end
  end
end

# Namespace preserves class features
module App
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
end

# Five level deep nesting (extreme case)
module A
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
end

# Backward compatibility: flat classes
class SimpleClass
  def method
    42
  end
end

# Nested classes with constants
module Config
  VERSION = "1.0.0"

  class Settings
    DEFAULT_TIMEOUT = 30

    def initialize
      @timeout = DEFAULT_TIMEOUT
    end
  end
end

# Nested singleton classes
module Utils
  class Helper
    class << self
      def assist
        "helping"
      end
    end
  end
end
