# Comprehensive Ruby Refinements Test Fixture
# This file contains diverse refinement patterns for testing detection
# Ruby 2.0+ feature for scoped monkey-patching

# 1. Simple refinement - extending String class
module StringExtensions
  refine String do
    def shouting
      self.upcase + "!"
    end

    def whispering
      self.downcase + "..."
    end
  end
end

# 2. Multiple refinements in one module
module NumericExtensions
  # Refine Integer
  refine Integer do
    def even_or_odd
      even? ? "even" : "odd"
    end

    def square
      self * self
    end
  end

  # Refine Float in the same module
  refine Float do
    def rounded_to_cents
      (self * 100).round / 100.0
    end
  end
end

# 3. Refinement with complex methods
module ArrayExtensions
  refine Array do
    def second
      self[1]
    end

    def third
      self[2]
    end

    # Method with parameters
    def chunk_by_size(size)
      each_slice(size).to_a
    end

    # Method with block parameter
    def apply_to_each(&block)
      map(&block)
    end
  end
end

# 4. Refinement of custom classes
class Person
  attr_accessor :name, :age

  def initialize(name, age)
    @name = name
    @age = age
  end
end

module PersonExtensions
  refine Person do
    def formal_name
      "Mr./Ms. #{name}"
    end

    def is_adult?
      age >= 18
    end
  end
end

# 5. Namespaced class refinement
module Company
  class Employee
    attr_accessor :employee_id, :department

    def initialize(id, dept)
      @employee_id = id
      @department = dept
    end
  end
end

module EmployeeExtensions
  refine Company::Employee do
    def badge_number
      "BADGE-#{employee_id}"
    end
  end
end

# 6. Using statements to activate refinements
using StringExtensions

def test_string_refinements
  puts "hello".shouting       # => "HELLO!"
  puts "WORLD".whispering     # => "world..."
end

# 7. Multiple using statements
using NumericExtensions
using ArrayExtensions

def test_multiple_refinements
  puts 5.even_or_odd          # => "odd"
  puts 4.square               # => 16
  puts [1, 2, 3, 4].second    # => 2
end

# 8. Refinement scope demonstration
class RefinementScope
  using StringExtensions

  def self.in_scope
    "test".shouting           # Works: refinement is active
  end

  def instance_method
    "test".shouting           # Works: refinement is active in class scope
  end
end

def out_of_scope
  # "test".shouting           # Would fail: refinement not active here
  "test".upcase               # Use regular method instead
end

# 9. Refinement with method chaining
module ChainableExtensions
  refine String do
    def exclaim
      self + "!"
    end

    def question
      self + "?"
    end

    def double
      self + self
    end
  end
end

using ChainableExtensions

def test_chaining
  "hello".exclaim.double      # => "hello!hello!"
end

# 10. Refinement with class methods (singleton methods)
module HashExtensions
  refine Hash do
    def deep_symbolize_keys
      transform_keys(&:to_sym)
    end

    def extract(*keys)
      slice(*keys)
    end
  end
end

# 11. Refinement that uses super (calling original method)
module EnhancedString
  refine String do
    def upcase
      # Call original upcase and add emphasis
      super + "!!!"
    end

    def reverse
      # Add brackets around reversed string
      "[" + super + "]"
    end
  end
end

# 12. Refinement with private methods
module PrivateRefinement
  refine String do
    def formatted
      sanitize(self)
    end

    private

    def sanitize(str)
      str.strip.gsub(/\s+/, ' ')
    end
  end
end

# 13. Refinement with attr_accessor
module AccessorRefinement
  refine Object do
    def add_attribute(name, value)
      instance_variable_set("@#{name}", value)
      self.class.send(:attr_accessor, name)
    end
  end
end

# 14. Conditional refinement usage
module ConditionalExtensions
  if RUBY_VERSION >= "2.0"
    refine String do
      def fancy_format
        "✨ #{self} ✨"
      end
    end
  end
end

# 15. Refinement with nested blocks
module BlockExtensions
  refine Array do
    def transform_with
      map do |item|
        yield(item) if block_given?
      end
    end

    def select_and_transform(&selector)
      select(&selector).map { |x| x * 2 }
    end
  end
end

# 16. Multiple using in different scopes
module Scope1
  using StringExtensions

  def self.test
    "local".shouting
  end
end

module Scope2
  using NumericExtensions

  def self.test
    10.square
  end
end

# 17. Refinement activation in a class definition
class WithRefinement
  using HashExtensions

  def process_options(opts)
    opts.deep_symbolize_keys
  end
end

# 18. Commented refinement (should not be detected as active)
# using CommentedExtensions

# 19. Refinement in a method definition (lexical scope)
def method_with_refinement
  using StringExtensions   # Active only in this method
  "test".shouting
end

# 20. Documented refinement with YARD comments
# Provides time-related extensions for numeric classes
#
# @example Using time extensions
#   using TimeExtensions
#   5.minutes.from_now
#
module TimeExtensions
  # Refines Integer to add time helpers
  #
  # @example
  #   10.seconds # => 10
  refine Integer do
    # Returns the number as seconds
    # @return [Integer] the value in seconds
    def seconds
      self
    end

    # Returns the number as minutes (in seconds)
    # @return [Integer] the value in seconds
    def minutes
      self * 60
    end

    # Returns the number as hours (in seconds)
    # @return [Integer] the value in seconds
    def hours
      self * 3600
    end
  end
end
