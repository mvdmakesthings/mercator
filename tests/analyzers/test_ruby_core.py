"""
Consolidated tests for core Ruby analyzer functionality.

This file consolidates:
- test_ruby_analyzer.py - Core functionality, class/module extraction
- test_ruby_dependencies.py - Require/import detection
- test_ruby_constants.py - Constant extraction
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.language_extractors.dependency_ruby import RubyDependencyExtractor


# =============================================================================
# CORE ANALYZER TESTS (from test_ruby_analyzer.py)
# =============================================================================

def test_ruby_analyzer_initialization():
    """Test Ruby analyzer initialization."""
    analyzer = RubyAnalyzer("/test/file.rb", "")
    assert analyzer.get_language() == "ruby"
    assert analyzer.get_class_node_types() == ["class", "module"]


def test_class_extraction():
    """Test extraction of Ruby classes."""
    code = '''class Person
  def initialize(name)
    @name = name
  end

  def greet
    puts "Hello, #{@name}"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    person_class = classes[0]
    assert person_class.name == "Person"
    assert len(person_class.methods) >= 2


def test_class_with_comments():
    """Test extraction of Ruby classes with documentation comments."""
    code = '''# Person class documentation
# This class represents a person
class Person
  # Initialize method
  def initialize(name)
    @name = name
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    person_class = classes[0]
    assert person_class.name == "Person"
    assert person_class.doc is not None
    assert "Person class documentation" in person_class.doc.summary


def test_function_extraction():
    """Test extraction of Ruby functions."""
    code = '''def calculate(a, b)
  a + b
end

def greet(name)
  "Hello, #{name}"
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 2

    calc = next(f for f in functions if f.name == "calculate")
    assert calc.name == "calculate"
    assert len(calc.parameters) == 2

    greet = next(f for f in functions if f.name == "greet")
    assert greet.name == "greet"
    assert len(greet.parameters) == 1


def test_function_with_comments():
    """Test extraction of Ruby functions with documentation."""
    code = '''# Calculate the sum
# Returns the sum of two numbers
def calculate(a, b)
  a + b
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    calc = functions[0]
    assert calc.name == "calculate"
    assert calc.doc is not None
    assert "Calculate the sum" in calc.doc.summary


def test_multiple_classes():
    """Test extraction of multiple Ruby classes."""
    code = '''class Animal
  def speak
    puts "Some sound"
  end
end

class Dog
  def speak
    puts "Woof"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 2
    class_names = [c.name for c in classes]
    assert "Animal" in class_names
    assert "Dog" in class_names


def test_class_with_multiple_methods():
    """Test extraction of classes with multiple methods."""
    code = '''class Calculator
  def add(a, b)
    a + b
  end

  def subtract(a, b)
    a - b
  end

  def multiply(a, b)
    a * b
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    calc_class = classes[0]
    assert len(calc_class.methods) == 3

    method_names = [m.name for m in calc_class.methods]
    assert "add" in method_names
    assert "subtract" in method_names
    assert "multiply" in method_names


def test_method_with_no_parameters():
    """Test extraction of methods with no parameters."""
    code = '''class Test
  def no_params
    42
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    test_class = classes[0]
    assert len(test_class.methods) == 1

    method = test_class.methods[0]
    assert method.name == "no_params"
    assert len(method.parameters) == 0


def test_complete_analysis():
    """Test complete analysis of a Ruby file."""
    code = '''# Person class
class Person
  # Constructor
  def initialize(name)
    @name = name
  end

  def greet
    "Hello, #{@name}"
  end
end

# Helper function
def create_person(name)
  Person.new(name)
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    assert result.language == "ruby"
    assert result.filepath == "/test/file.rb"

    # Check classes
    assert len(result.classes) == 1
    person_class = result.classes[0]
    assert person_class.name == "Person"
    assert len(person_class.methods) >= 2

    # Check functions
    assert len(result.functions) == 1
    create_fn = result.functions[0]
    assert create_fn.name == "create_person"

    # Check metrics and code smells
    assert result.metrics is not None
    assert isinstance(result.code_smells, list)


def test_error_handling():
    """Test error handling in Ruby analyzer."""
    code = '''class Test
  def method
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    assert result is not None
    assert isinstance(result.classes, list)
    assert isinstance(result.functions, list)


def test_empty_class():
    """Test extraction of empty Ruby class."""
    code = '''class EmptyClass
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    empty_class = classes[0]
    assert empty_class.name == "EmptyClass"
    assert len(empty_class.methods) == 0


def test_class_with_instance_variables():
    """Test extraction of Ruby classes with instance variables."""
    code = '''class Counter
  def initialize
    @count = 0
  end

  def increment
    @count += 1
  end

  def value
    @count
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    counter_class = classes[0]
    assert counter_class.name == "Counter"
    assert len(counter_class.methods) == 3


def test_nested_classes():
    """Test handling of nested classes (may not be fully supported)."""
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

    # Should find at least the outer class
    assert len(classes) >= 1
    class_names = [c.name for c in classes]
    assert "Outer" in class_names


def test_class_methods_vs_instance_methods():
    """Test extraction of class methods and instance methods."""
    code = '''class MyClass
  def instance_method
    "instance"
  end

  def self.class_method
    "class"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    my_class = classes[0]

    # Should extract both types of methods
    assert len(my_class.methods) >= 1
    method_names = [m.name for m in my_class.methods]
    assert "instance_method" in method_names


def test_methods_with_blocks():
    """Test extraction of methods that use blocks."""
    code = '''def process_items(items)
  items.each do |item|
    puts item
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    process_fn = functions[0]
    assert process_fn.name == "process_items"
    assert len(process_fn.parameters) == 1


def test_refactored_analyzer_works():
    """Test that the refactored Ruby analyzer works correctly."""
    code = '''# Test class
class Test
  # Test method
  def test_method(arg1, arg2)
    arg1 + arg2
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    assert result is not None
    assert result.language == "ruby"
    assert len(result.classes) == 1

    test_class = result.classes[0]
    assert test_class.name == "Test"
    assert len(test_class.methods) == 1

    method = test_class.methods[0]
    assert method.name == "test_method"
    assert len(method.parameters) == 2


def test_class_methods():
    """Test extraction of Ruby class methods (static methods)."""
    code = '''class MathUtils
  # Instance method
  def add(a, b)
    a + b
  end

  # Class method using self.method_name
  def self.multiply(a, b)
    a * b
  end

  # Class method using ClassName.method_name
  def MathUtils.divide(a, b)
    a / b
  end
end

class StringUtils
  # Singleton class syntax for class methods
  class << self
    def upcase(str)
      str.upcase
    end

    def downcase(str)
      str.downcase
    end
  end

  # Instance method
  def reverse(str)
    str.reverse
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Find MathUtils class
    math_utils = next((c for c in classes if c.name == "MathUtils"), None)
    assert math_utils is not None, "MathUtils class should be extracted"

    # Check instance method
    add_method = next((m for m in math_utils.methods if "add" in m.name), None)
    assert add_method is not None, "add method should be extracted"
    assert add_method.is_static is False, "add should be an instance method"

    # Check self.method_name class method
    multiply_method = next((m for m in math_utils.methods if "multiply" in m.name), None)
    assert multiply_method is not None, "multiply method should be extracted"
    assert multiply_method.is_static is True, "self.multiply should be a class method"

    # Check ClassName.method_name class method
    divide_method = next((m for m in math_utils.methods if "divide" in m.name), None)
    assert divide_method is not None, "divide method should be extracted"
    assert divide_method.is_static is True, "MathUtils.divide should be a class method"

    # Find StringUtils class
    string_utils = next((c for c in classes if c.name == "StringUtils"), None)
    assert string_utils is not None, "StringUtils class should be extracted"

    # Check instance method
    reverse_method = next((m for m in string_utils.methods if "reverse" in m.name), None)
    assert reverse_method is not None, "reverse method should be extracted"
    assert reverse_method.is_static is False, "reverse should be an instance method"


def test_module_mixins():
    """Test extraction of modules and mixins (include/extend)."""
    code = '''module Walkable
  def walk
    puts "Walking"
  end
end

module Flyable
  def fly
    puts "Flying"
  end
end

class Bird
  include Walkable
  include Flyable

  def chirp
    puts "Chirp"
  end
end

class Penguin
  include Walkable
  # Penguins can't fly

  def swim
    puts "Swimming"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract classes (modules may or may not be extracted as classes)
    bird = next((c for c in classes if c.name == "Bird"), None)
    assert bird is not None, "Bird class should be extracted"
    assert len(bird.methods) >= 1  # At least chirp method

    penguin = next((c for c in classes if c.name == "Penguin"), None)
    assert penguin is not None, "Penguin class should be extracted"
    assert len(penguin.methods) >= 1  # At least swim method


def test_attr_accessor():
    """Test extraction of attr_accessor, attr_reader, attr_writer."""
    code = '''class Person
  attr_accessor :name, :age
  attr_reader :id
  attr_writer :password

  def initialize(id)
    @id = id
    @name = ""
    @age = 0
    @password = ""
  end

  def details
    "#{@name}, #{@age}"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    person = classes[0]
    assert person.name == "Person"

    # Should extract initialize and details methods at minimum
    method_names = [m.name for m in person.methods]
    assert "initialize" in method_names
    assert "details" in method_names

    # attr_accessor/reader/writer may or may not create additional methods
    # depending on how the analyzer handles them


def test_complex_inheritance_chain():
    """Test complex inheritance chains in Ruby."""
    code = '''class LivingThing
  def alive?
    true
  end
end

class Animal < LivingThing
  def eat
    "Eating"
  end
end

class Mammal < Animal
  def warm_blooded?
    true
  end
end

class Dog < Mammal
  def bark
    "Woof"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    assert len(result.classes) == 4

    # Check inheritance chain is captured
    class_dict = {c.name: c for c in result.classes}

    living_thing = class_dict.get("LivingThing")
    assert living_thing is not None

    animal = class_dict.get("Animal")
    assert animal is not None
    # Note: Ruby analyzer may or may not capture bases

    mammal = class_dict.get("Mammal")
    assert mammal is not None

    dog = class_dict.get("Dog")
    assert dog is not None


def test_block_parameters():
    """Test extraction of methods with block parameters."""
    code = '''class Collection
  def initialize(items)
    @items = items
  end

  def each(&block)
    @items.each(&block)
  end

  def map(&block)
    @items.map(&block)
  end

  def select(&block)
    @items.select(&block)
  end

  def process
    yield if block_given?
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    collection = classes[0]
    assert collection.name == "Collection"

    # Should extract all methods
    method_names = [m.name for m in collection.methods]
    assert "each" in method_names
    assert "map" in method_names
    assert "select" in method_names
    assert "process" in method_names

    # Block parameters may or may not be captured depending on implementation
    each_method = next((m for m in collection.methods if m.name == "each"), None)
    assert each_method is not None


def test_operator_overloading():
    """Test extraction of operator overloading methods."""
    code = '''class Vector
  attr_reader :x, :y

  def initialize(x, y)
    @x = x
    @y = y
  end

  def +(other)
    Vector.new(@x + other.x, @y + other.y)
  end

  def -(other)
    Vector.new(@x - other.x, @y - other.y)
  end

  def ==(other)
    @x == other.x && @y == other.y
  end

  def to_s
    "(#{@x}, #{@y})"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    vector = classes[0]
    assert vector.name == "Vector"

    # Should extract operator methods
    method_names = [m.name for m in vector.methods]
    assert len(method_names) >= 4  # initialize, to_s, and operators


def test_singleton_class():
    """Test extraction of singleton class methods."""
    code = '''class Configuration
  @settings = {}

  class << self
    def set(key, value)
      @settings[key] = value
    end

    def get(key)
      @settings[key]
    end

    def reset
      @settings = {}
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract Configuration class
    config = next((c for c in classes if c.name == "Configuration"), None)
    assert config is not None


def test_method_visibility():
    """Test extraction of methods with different visibility levels."""
    code = '''class Account
  def initialize(balance)
    @balance = balance
  end

  def deposit(amount)
    @balance += amount
  end

  def withdraw(amount)
    return false if amount > @balance
    @balance -= amount
    true
  end

  private

  def calculate_interest
    @balance * 0.05
  end

  def audit_log(message)
    puts "[AUDIT] #{message}"
  end

  protected

  def internal_transfer(other_account, amount)
    withdraw(amount)
    other_account.deposit(amount)
  end

  public

  def balance
    @balance
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    account = classes[0]
    assert account.name == "Account"

    # Should extract all methods regardless of visibility
    method_names = [m.name for m in account.methods]
    assert "initialize" in method_names
    assert "deposit" in method_names
    assert "withdraw" in method_names
    assert len(method_names) >= 6  # All methods should be extracted

    # Check access modifiers are correctly assigned
    initialize_method = next((m for m in account.methods if m.name == "initialize"), None)
    assert initialize_method is not None
    assert initialize_method.access == "public"

    calculate_interest_method = next((m for m in account.methods if m.name == "calculate_interest"), None)
    assert calculate_interest_method is not None
    assert calculate_interest_method.access == "private"

    internal_transfer_method = next((m for m in account.methods if m.name == "internal_transfer"), None)
    assert internal_transfer_method is not None
    assert internal_transfer_method.access == "protected"

    balance_method = next((m for m in account.methods if m.name == "balance"), None)
    assert balance_method is not None
    assert balance_method.access == "public"


def test_method_aliasing():
    """Test extraction of methods with aliases."""
    code = '''class Calculator
  def add(a, b)
    a + b
  end

  alias_method :plus, :add
  alias :sum :add

  def multiply(a, b)
    a * b
  end

  alias times multiply
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    calc = classes[0]
    assert calc.name == "Calculator"

    # Should extract original methods at minimum
    method_names = [m.name for m in calc.methods]
    assert "add" in method_names
    assert "multiply" in method_names


def test_multiple_assignments():
    """Test extraction with multiple assignment patterns."""
    code = '''class Point
  def initialize(x, y)
    @x, @y = x, y
  end

  def coordinates
    [@x, @y]
  end

  def move_to(x, y)
    @x, @y = x, y
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    point = classes[0]
    assert point.name == "Point"
    assert len(point.methods) == 3


def test_string_interpolation():
    """Test that methods with string interpolation work correctly."""
    code = '''class Greeter
  def initialize(name)
    @name = name
  end

  def greet
    "Hello, #{@name}!"
  end

  def formal_greet(title)
    "Good day, #{title} #{@name}"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    greeter = classes[0]
    assert greeter.name == "Greeter"
    assert len(greeter.methods) == 3


def test_exception_handling():
    """Test extraction of methods with exception handling."""
    code = '''class FileProcessor
  def process_file(filename)
    begin
      File.read(filename)
    rescue Errno::ENOENT => e
      puts "File not found: #{e.message}"
    rescue => e
      puts "Error: #{e.message}"
    ensure
      puts "Processing complete"
    end
  end

  def safe_divide(a, b)
    a / b
  rescue ZeroDivisionError
    Float::INFINITY
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    processor = classes[0]
    assert processor.name == "FileProcessor"
    assert len(processor.methods) == 2


def test_optional_parameters():
    """Test extraction of methods with optional and default parameters."""
    code = '''def greet(name, greeting = "Hello", punctuation = "!")
  "#{greeting}, #{name}#{punctuation}"
end

class Options
  def configure(host, port = 8080, secure = false)
    @host = host
    @port = port
    @secure = secure
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    # Check function with defaults
    greet = next((f for f in result.functions if f.name == "greet"), None)
    assert greet is not None
    assert len(greet.parameters) >= 1

    # Check method with defaults
    options = result.classes[0]
    configure = options.methods[0]
    assert configure.name == "configure"
    assert len(configure.parameters) >= 1


def test_keyword_arguments():
    """Test extraction of methods with keyword arguments."""
    code = '''class Person
  def initialize(name:, age:, city: "Unknown")
    @name = name
    @age = age
    @city = city
  end

  def update(name: nil, age: nil, city: nil)
    @name = name if name
    @age = age if age
    @city = city if city
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    person = classes[0]
    assert person.name == "Person"
    assert len(person.methods) == 2


def test_heredoc_strings():
    """Test that heredoc strings don't break extraction."""
    code = '''class Template
  def render
    <<~HTML
      <html>
        <body>
          <h1>Hello</h1>
        </body>
      </html>
    HTML
  end

  def sql_query
    <<~SQL
      SELECT * FROM users
      WHERE active = true
      ORDER BY created_at DESC
    SQL
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    template = classes[0]
    assert template.name == "Template"
    assert len(template.methods) == 2


def test_class_inheritance_simple():
    """Test extraction of Ruby classes with simple inheritance."""
    code = '''class Animal
  def speak
    puts "Some sound"
  end
end

class Dog < Animal
  def speak
    puts "Woof"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 2

    # Check Animal class (no inheritance)
    animal_class = next((c for c in classes if c.name == "Animal"), None)
    assert animal_class is not None, "Animal class should be extracted"
    assert animal_class.bases is None or animal_class.bases == [], "Animal should have no base classes"

    # Check Dog class (inherits from Animal)
    dog_class = next((c for c in classes if c.name == "Dog"), None)
    assert dog_class is not None, "Dog class should be extracted"
    assert dog_class.bases is not None, "Dog should have base classes"
    assert len(dog_class.bases) == 1, "Dog should have exactly one base class"
    assert dog_class.bases[0] == "Animal", "Dog should inherit from Animal"


def test_class_inheritance_namespaced():
    """Test extraction of Ruby classes with namespaced inheritance."""
    code = '''module Animals
  class Mammal
    def breathe
      puts "Breathing"
    end
  end
end

class Cat < Animals::Mammal
  def meow
    puts "Meow"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Find Cat class
    cat_class = next((c for c in classes if c.name == "Cat"), None)
    assert cat_class is not None, "Cat class should be extracted"
    assert cat_class.bases is not None, "Cat should have base classes"
    assert len(cat_class.bases) == 1, "Cat should have exactly one base class"
    assert cat_class.bases[0] == "Animals::Mammal", "Cat should inherit from Animals::Mammal"


def test_class_no_inheritance():
    """Test extraction of Ruby classes without inheritance."""
    code = '''class StandaloneClass
  def method1
    42
  end

  def method2
    "hello"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    standalone_class = classes[0]
    assert standalone_class.name == "StandaloneClass"
    assert standalone_class.bases is None or standalone_class.bases == [], "StandaloneClass should have no base classes"


def test_multiple_classes_mixed_inheritance():
    """Test extraction of multiple classes with mixed inheritance patterns."""
    code = '''class BaseClass
  def base_method
    "base"
  end
end

class DerivedClass < BaseClass
  def derived_method
    "derived"
  end
end

class AnotherStandalone
  def standalone_method
    "standalone"
  end
end

class NamespacedDerived < Module::Parent
  def namespaced_method
    "namespaced"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 4

    # Check BaseClass (no inheritance)
    base_class = next((c for c in classes if c.name == "BaseClass"), None)
    assert base_class is not None
    assert base_class.bases is None or base_class.bases == []

    # Check DerivedClass (inherits from BaseClass)
    derived_class = next((c for c in classes if c.name == "DerivedClass"), None)
    assert derived_class is not None
    assert derived_class.bases == ["BaseClass"]

    # Check AnotherStandalone (no inheritance)
    standalone_class = next((c for c in classes if c.name == "AnotherStandalone"), None)
    assert standalone_class is not None
    assert standalone_class.bases is None or standalone_class.bases == []

    # Check NamespacedDerived (inherits from Module::Parent)
    namespaced_class = next((c for c in classes if c.name == "NamespacedDerived"), None)
    assert namespaced_class is not None
    assert namespaced_class.bases == ["Module::Parent"]


def test_attr_accessor_extraction():
    """Test extraction of attr_accessor, attr_reader, attr_writer as synthetic fields."""
    code = '''class Person
  attr_accessor :name, :age
  attr_reader :id
  attr_writer :password

  def initialize(id)
    @id = id
    @name = ""
    @age = 0
    @password = ""
  end

  def details
    "#{@name}, #{@age}"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    person = classes[0]
    assert person.name == "Person"

    # Check that attr_accessor/reader/writer are extracted as fields
    assert person.fields is not None
    field_names = [f.name for f in person.fields]

    # Should have fields for @name, @age, @id, @password
    assert "@name" in field_names
    assert "@age" in field_names
    assert "@id" in field_names
    assert "@password" in field_names

    # Check properties
    name_field = next((f for f in person.fields if f.name == "@name"), None)
    assert name_field is not None
    assert name_field.is_property is True
    assert name_field.access == "public"

    id_field = next((f for f in person.fields if f.name == "@id"), None)
    assert id_field is not None
    assert id_field.is_property is True

    password_field = next((f for f in person.fields if f.name == "@password"), None)
    assert password_field is not None
    assert password_field.is_property is True


def test_module_extraction():
    """Test extraction of Ruby modules."""
    code = '''# Walkable module
# Provides walking functionality
module Walkable
  def walk
    puts "Walking"
  end

  def run
    puts "Running"
  end
end

# Flyable module
module Flyable
  def fly
    puts "Flying"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Modules should be extracted as classes with kind="module"
    assert len(classes) == 2

    walkable = next((c for c in classes if c.name == "Walkable"), None)
    assert walkable is not None
    assert walkable.kind == "module"
    assert len(walkable.methods) == 2
    assert walkable.doc is not None
    assert "Walkable module" in walkable.doc.summary

    flyable = next((c for c in classes if c.name == "Flyable"), None)
    assert flyable is not None
    assert flyable.kind == "module"
    assert len(flyable.methods) == 1


def test_module_mixins_namespace_tracking():
    """Test that module includes/extends are properly tracked in namespace."""
    code = '''module Walkable
  def walk
    puts "Walking"
  end
end

module Flyable
  def fly
    puts "Flying"
  end
end

class Bird
  include Walkable
  include Flyable
  extend Comparable

  def chirp
    puts "Chirp"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Find Bird class
    bird = next((c for c in classes if c.name == "Bird"), None)
    assert bird is not None
    assert bird.kind == "class"

    # Check that included/extended modules are tracked in namespace
    assert bird.namespace is not None
    assert "include Walkable" in bird.namespace
    assert "include Flyable" in bird.namespace
    assert "extend Comparable" in bird.namespace


def test_singleton_class_methods():
    """Test extraction of methods from singleton class (class << self) blocks."""
    code = '''class Configuration
  @settings = {}

  class << self
    def set(key, value)
      @settings[key] = value
    end

    def get(key)
      @settings[key]
    end

    private

    def reset
      @settings = {}
    end
  end

  def instance_method
    "instance"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.name == "Configuration"

    # Check that singleton class methods are extracted as static
    method_names = [m.name for m in config.methods]
    assert "set" in method_names
    assert "get" in method_names
    assert "reset" in method_names
    assert "instance_method" in method_names

    # Verify singleton methods are marked as static
    set_method = next((m for m in config.methods if m.name == "set"), None)
    assert set_method is not None
    assert set_method.is_static is True
    assert set_method.access == "public"

    reset_method = next((m for m in config.methods if m.name == "reset"), None)
    assert reset_method is not None
    assert reset_method.is_static is True
    assert reset_method.access == "private"

    # Instance method should not be static
    instance_method = next((m for m in config.methods if m.name == "instance_method"), None)
    assert instance_method is not None
    assert instance_method.is_static is False


def test_rdoc_comments():
    """Test extraction of RDoc-style documentation."""
    code = '''=begin
This is a multi-line RDoc comment
for the Person class.

It can span multiple lines.
=end
class Person
  # Initialize a new person
  # @param name [String] the person's name
  # @param age [Integer] the person's age
  def initialize(name, age)
    @name = name
    @age = age
  end

  # Get the person's greeting
  # @return [String] a greeting message
  def greet
    "Hello, I'm #{@name}"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    person = classes[0]
    assert person.name == "Person"

    # Check class-level documentation
    assert person.doc is not None
    assert "multi-line RDoc comment" in person.doc.summary

    # Check method documentation
    initialize_method = next((m for m in person.methods if m.name == "initialize"), None)
    assert initialize_method is not None
    assert initialize_method.doc is not None
    assert "Initialize a new person" in initialize_method.doc.summary
    assert "@param name" in initialize_method.doc.summary

    greet_method = next((m for m in person.methods if m.name == "greet"), None)
    assert greet_method is not None
    assert greet_method.doc is not None
    assert "greeting" in greet_method.doc.summary.lower()


def test_comprehensive_ruby_features():
    """Test a comprehensive example with all Ruby analyzer features."""
    code = '''# Animal module
# Provides common animal behaviors
module Animal
  def eat
    puts "Eating"
  end
end

# Pet module
module Pet
  def play
    puts "Playing"
  end
end

# Dog class
# A dog is an animal and a pet
class Dog
  include Animal
  include Pet

  attr_accessor :name, :age
  attr_reader :breed

  def initialize(name, breed)
    @name = name
    @breed = breed
    @age = 0
  end

  # Instance method
  def bark
    puts "Woof!"
  end

  # Class method
  def self.species
    "Canis familiaris"
  end

  private

  def secret_method
    "secret"
  end

  protected

  def protected_method
    "protected"
  end

  class << self
    def create_puppy(name, breed)
      new(name, breed)
    end

    private

    def internal_class_method
      "internal"
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    # Check modules
    modules = [c for c in result.classes if c.kind == "module"]
    assert len(modules) == 2

    # Check Dog class
    dog_classes = [c for c in result.classes if c.name == "Dog"]
    assert len(dog_classes) == 1
    dog = dog_classes[0]

    # Verify class properties
    assert dog.kind == "class"
    assert dog.doc is not None
    assert "Dog class" in dog.doc.summary

    # Verify module mixins
    assert dog.namespace is not None
    assert "include Animal" in dog.namespace
    assert "include Pet" in dog.namespace

    # Verify fields (attr_accessor/reader)
    assert dog.fields is not None
    field_names = [f.name for f in dog.fields]
    assert "@name" in field_names
    assert "@age" in field_names
    assert "@breed" in field_names

    # Verify methods
    method_names = [m.name for m in dog.methods]
    assert "initialize" in method_names
    assert "bark" in method_names
    assert "species" in method_names
    assert "secret_method" in method_names
    assert "protected_method" in method_names
    assert "create_puppy" in method_names
    assert "internal_class_method" in method_names

    # Verify access modifiers
    bark_method = next((m for m in dog.methods if m.name == "bark"), None)
    assert bark_method.access == "public"

    secret_method = next((m for m in dog.methods if m.name == "secret_method"), None)
    assert secret_method.access == "private"

    protected_method = next((m for m in dog.methods if m.name == "protected_method"), None)
    assert protected_method.access == "protected"

    # Verify static methods
    species_method = next((m for m in dog.methods if m.name == "species"), None)
    assert species_method.is_static is True

    create_puppy_method = next((m for m in dog.methods if m.name == "create_puppy"), None)
    assert create_puppy_method.is_static is True
    assert create_puppy_method.access == "public"

    internal_method = next((m for m in dog.methods if m.name == "internal_class_method"), None)
    assert internal_method.is_static is True
    assert internal_method.access == "private"


# =============================================================================
# DEPENDENCY EXTRACTION TESTS (from test_ruby_dependencies.py)
# =============================================================================

class TestRubyDependencyExtractor:
    """Test the RubyDependencyExtractor class directly."""

    def test_simple_require_single_quotes(self):
        """Test extraction of require with single quotes."""
        code = "require 'json'"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "json"
        assert deps[0].type == "require"

    def test_simple_require_double_quotes(self):
        """Test extraction of require with double quotes."""
        code = 'require "yaml"'
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "yaml"
        assert deps[0].type == "require"

    def test_multiple_requires(self):
        """Test extraction of multiple require statements."""
        code = """
require 'json'
require 'yaml'
require 'set'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "json" in dep_names
        assert "yaml" in dep_names
        assert "set" in dep_names

    def test_require_relative_simple(self):
        """Test extraction of require_relative with simple path."""
        code = "require_relative './helper'"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "./helper"
        assert deps[0].type == "require_relative"

    def test_require_relative_parent_directory(self):
        """Test extraction of require_relative with parent directory."""
        code = "require_relative '../config/database'"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "../config/database"
        assert deps[0].type == "require_relative"

    def test_require_relative_multiple(self):
        """Test extraction of multiple require_relative statements."""
        code = """
require_relative './utils/helper'
require_relative '../config/database'
require_relative 'models/user'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "./utils/helper" in dep_names
        assert "../config/database" in dep_names
        assert "models/user" in dep_names

    def test_gem_declaration(self):
        """Test extraction of gem declaration."""
        code = "gem 'rails', '~> 7.0'"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "rails"
        assert deps[0].type == "gem"

    def test_multiple_gems(self):
        """Test extraction of multiple gem declarations."""
        code = """
gem 'rails'
gem 'pg'
gem 'puma'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "rails" in dep_names
        assert "pg" in dep_names
        assert "puma" in dep_names

    def test_include_module(self):
        """Test extraction of include statement."""
        code = """
module Walkable
end

class Bird
  include Walkable
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "Walkable"
        assert deps[0].type == "mixin"

    def test_extend_module(self):
        """Test extraction of extend statement."""
        code = """
module ClassMethods
end

class Document
  extend ClassMethods
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "ClassMethods"
        assert deps[0].type == "mixin"

    def test_multiple_includes(self):
        """Test extraction of multiple include statements."""
        code = """
class Bird
  include Walkable
  include Flyable
  include Singable
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "Walkable" in dep_names
        assert "Flyable" in dep_names
        assert "Singable" in dep_names

    def test_namespaced_module_include(self):
        """Test extraction of namespaced module include."""
        code = """
class Fish
  include Animals::Behaviors::Swimming
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "Animals::Behaviors::Swimming"
        assert deps[0].type == "mixin"

    def test_mixed_include_and_extend(self):
        """Test extraction of mixed include and extend statements."""
        code = """
class CustomCollection
  include Enumerable
  extend Comparable
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 2
        dep_names = [d.name for d in deps]
        assert "Enumerable" in dep_names
        assert "Comparable" in dep_names
        # Both should be type "mixin"
        assert all(d.type == "mixin" for d in deps)

    def test_require_with_slashes(self):
        """Test extraction of require with namespaced paths."""
        code = """
require 'active_support/core_ext/string'
require 'action_controller/metal/strong_parameters'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 2
        dep_names = [d.name for d in deps]
        assert "active_support/core_ext/string" in dep_names
        assert "action_controller/metal/strong_parameters" in dep_names

    def test_conditional_require(self):
        """Test extraction of require inside conditional."""
        code = """
if ENV['DEVELOPMENT']
  require 'pry'
  require 'byebug'
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 2
        dep_names = [d.name for d in deps]
        assert "pry" in dep_names
        assert "byebug" in dep_names

    def test_require_in_method(self):
        """Test extraction of require inside method definition."""
        code = """
def load_config
  require 'config/settings'
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "config/settings"

    def test_require_with_special_characters(self):
        """Test extraction of require with hyphens and dots."""
        code = """
require 'some-gem'
require 'another_gem'
require 'yet.another.gem'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "some-gem" in dep_names
        assert "another_gem" in dep_names
        assert "yet.another.gem" in dep_names

    def test_empty_code(self):
        """Test extraction from empty code."""
        code = ""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 0

    def test_no_dependencies(self):
        """Test extraction from code with no dependencies."""
        code = """
class Person
  def initialize(name)
    @name = name
  end
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 0

    def test_comprehensive_dependencies(self):
        """Test extraction from code with all dependency types."""
        code = """
require 'json'
require_relative './helper'
gem 'rails'

class ApplicationController
  include Logging
  extend ClassMethods
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 5

        # Check each dependency type
        dep_dict = {d.name: d.type for d in deps}
        assert dep_dict["json"] == "require"
        assert dep_dict["./helper"] == "require_relative"
        assert dep_dict["rails"] == "gem"
        assert dep_dict["Logging"] == "mixin"
        assert dep_dict["ClassMethods"] == "mixin"


class TestRubyAnalyzerDependencies:
    """Test dependency extraction through RubyAnalyzer interface."""

    def test_analyzer_extract_dependencies(self):
        """Test extract_dependencies method on RubyAnalyzer."""
        code = """
require 'json'
require 'yaml'
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        assert len(deps) == 2
        assert "json" in deps
        assert "yaml" in deps

    def test_analyzer_extract_require_relative(self):
        """Test analyzer extracts require_relative."""
        code = """
require_relative './models/user'
require_relative '../config/database'
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        assert len(deps) == 2
        assert "./models/user" in deps
        assert "../config/database" in deps

    def test_analyzer_extract_gems(self):
        """Test analyzer extracts gem declarations."""
        code = """
gem 'rails'
gem 'pg'
gem 'puma'
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        assert len(deps) == 3
        assert "rails" in deps
        assert "pg" in deps
        assert "puma" in deps

    def test_analyzer_extract_mixins(self):
        """Test analyzer extracts include and extend."""
        code = """
class ApplicationController
  include Logging
  extend Validation
end
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        assert len(deps) == 2
        assert "Logging" in deps
        assert "Validation" in deps

    def test_analyzer_full_analysis_includes_dependencies(self):
        """Test that full analyze() includes dependencies."""
        code = """
require 'json'

class Person
  include Comparable

  def initialize(name)
    @name = name
  end
end
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        result = analyzer.analyze()

        # Check dependencies are extracted
        assert result.dependencies is not None
        assert len(result.dependencies) >= 2
        assert "json" in result.dependencies
        assert "Comparable" in result.dependencies

    def test_analyzer_complex_file(self):
        """Test analyzer on complex file with many dependency types."""
        code = """
# Standard library
require 'json'
require 'yaml'

# Gems
gem 'rails', '~> 7.0'
gem 'pg'

# Local files
require_relative './config/application'
require_relative '../lib/utils'

# Mixins
module Loggable
  def log(msg)
    puts msg
  end
end

class ApplicationController
  include Loggable
  include ActionController::Base
  extend ActiveSupport::Concern

  def index
    log "Index action"
  end
end
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        # Should extract all dependencies
        assert len(deps) >= 8

        # Check specific dependencies
        assert "json" in deps
        assert "yaml" in deps
        assert "rails" in deps
        assert "pg" in deps
        assert "./config/application" in deps
        assert "../lib/utils" in deps
        assert "Loggable" in deps
        assert "ActionController::Base" in deps
        assert "ActiveSupport::Concern" in deps


class TestRubyDependencyEdgeCases:
    """Test edge cases and error handling."""

    def test_malformed_require(self):
        """Test handling of malformed require statement."""
        code = "require"  # Missing argument
        extractor = RubyDependencyExtractor(code)
        # Should not crash
        deps = extractor.extract()
        assert isinstance(deps, list)

    def test_require_with_comment(self):
        """Test require with trailing comment."""
        code = "require 'rails' # Load Rails framework"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "rails"

    def test_nested_class_with_includes(self):
        """Test include in nested class."""
        code = """
class Outer
  class Inner
    include Comparable
  end
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "Comparable"

    def test_module_with_includes(self):
        """Test include inside module definition."""
        code = """
module UserModule
  include ActiveModel::Model
  extend ActiveModel::Naming
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 2
        dep_names = [d.name for d in deps]
        assert "ActiveModel::Model" in dep_names
        assert "ActiveModel::Naming" in dep_names

    def test_multiple_gems_same_line(self):
        """Test that each gem on its own line is extracted."""
        code = """
gem 'rspec'
gem 'factory_bot'
gem 'faker'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "rspec" in dep_names
        assert "factory_bot" in dep_names
        assert "faker" in dep_names


class TestRubyDependencyFromFixture:
    """Test dependency extraction from comprehensive fixture file."""

    def test_fixture_file_extraction(self):
        """Test extraction from the comprehensive dependencies.rb fixture."""
        fixture_path = "/Users/michael.vandyke@fidelitylife.com/Dev/mercator/tests/code_samples/ruby/dependencies.rb"

        try:
            with open(fixture_path, 'r', encoding='utf-8') as f:
                code = f.read()
        except FileNotFoundError:
            pytest.skip("Fixture file not found - test will be skipped")

        analyzer = RubyAnalyzer(fixture_path, code)
        deps = analyzer.extract_dependencies()

        # The fixture should have many dependencies
        assert len(deps) > 20

        # Check for specific expected dependencies
        expected_deps = [
            'json', 'yaml', 'set',  # Standard library
            'rails', 'sinatra', 'active_record',  # Gems
            './utils/helper', '../config/database',  # Require relative
            'Walkable', 'Flyable', 'ClassMethods',  # Mixins
            'Animals::Behaviors::Swimming',  # Namespaced mixin
        ]

        for expected_dep in expected_deps:
            assert expected_dep in deps, f"Expected dependency '{expected_dep}' not found"


# =============================================================================
# CONSTANT EXTRACTION TESTS (from test_ruby_constants.py)
# =============================================================================

def test_simple_string_constant():
    """Test extraction of a simple string constant."""
    code = '''class Config
  VERSION = "1.0.0"
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.constants is not None
    assert len(config.constants) == 1

    version = config.constants[0]
    assert version.name == "VERSION"
    assert version.value == '"1.0.0"'
    assert version.access == "public"


def test_integer_constant():
    """Test extraction of integer constants."""
    code = '''class Settings
  MAX_RETRIES = 3
  TIMEOUT = 30
  PORT = 8080
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    settings = classes[0]
    assert settings.constants is not None
    assert len(settings.constants) == 3

    const_names = {c.name for c in settings.constants}
    assert "MAX_RETRIES" in const_names
    assert "TIMEOUT" in const_names
    assert "PORT" in const_names


def test_float_constant():
    """Test extraction of float constants."""
    code = '''class MathConstants
  PI = 3.14159
  E = 2.71828
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    math = classes[0]
    assert math.constants is not None
    assert len(math.constants) == 2

    pi_const = next((c for c in math.constants if c.name == "PI"), None)
    assert pi_const is not None
    assert "3.14159" in pi_const.value


def test_boolean_constants():
    """Test extraction of boolean constants."""
    code = '''class FeatureFlags
  ENABLE_CACHE = true
  ENABLE_DEBUG = false
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    flags = classes[0]
    assert flags.constants is not None
    assert len(flags.constants) == 2

    cache_flag = next((c for c in flags.constants if c.name == "ENABLE_CACHE"), None)
    assert cache_flag is not None
    assert cache_flag.value == "true"

    debug_flag = next((c for c in flags.constants if c.name == "ENABLE_DEBUG"), None)
    assert debug_flag is not None
    assert debug_flag.value == "false"


def test_nil_constant():
    """Test extraction of nil constants."""
    code = '''class Defaults
  DEFAULT_VALUE = nil
  EMPTY_CONFIG = nil
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    defaults = classes[0]
    assert defaults.constants is not None
    assert len(defaults.constants) == 2

    default_value = next((c for c in defaults.constants if c.name == "DEFAULT_VALUE"), None)
    assert default_value is not None
    assert default_value.value == "nil"


def test_array_constant():
    """Test extraction of array constants."""
    code = '''class Config
  HTTP_METHODS = ["GET", "POST", "PUT", "DELETE"]
  PORTS = [8080, 8081, 8082]
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.constants is not None
    assert len(config.constants) == 2

    http_methods = next((c for c in config.constants if c.name == "HTTP_METHODS"), None)
    assert http_methods is not None
    assert http_methods.value is not None


def test_hash_constant():
    """Test extraction of hash constants."""
    code = '''class Config
  HEADERS = {
    "Content-Type" => "application/json",
    "Accept" => "application/json"
  }
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.constants is not None
    assert len(config.constants) == 1

    headers = config.constants[0]
    assert headers.name == "HEADERS"
    assert headers.value is not None


def test_symbol_constant():
    """Test extraction of symbol constants."""
    code = '''class EventTypes
  CREATE = :create
  UPDATE = :update
  DELETE = :delete
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    event_types = classes[0]
    assert event_types.constants is not None
    assert len(event_types.constants) == 3

    create_event = next((c for c in event_types.constants if c.name == "CREATE"), None)
    assert create_event is not None


def test_multiple_constants_in_class():
    """Test extraction of multiple constants in a single class."""
    code = '''class ApiClient
  BASE_URL = "https://api.example.com"
  PORT = 8080
  TIMEOUT = 30
  ENABLE_CACHE = true
  VERSION = "2.0"
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    api_client = classes[0]
    assert api_client.constants is not None
    assert len(api_client.constants) == 5

    const_names = {c.name for c in api_client.constants}
    assert "BASE_URL" in const_names
    assert "PORT" in const_names
    assert "TIMEOUT" in const_names
    assert "ENABLE_CACHE" in const_names
    assert "VERSION" in const_names


def test_constants_in_module():
    """Test extraction of constants from Ruby modules."""
    code = '''module Configuration
  VERSION = "1.0.0"
  APP_NAME = "MyApp"
  MAX_RETRIES = 3
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.kind == "module"
    assert config.constants is not None
    assert len(config.constants) == 3

    version = next((c for c in config.constants if c.name == "VERSION"), None)
    assert version is not None
    assert version.value == '"1.0.0"'


def test_constant_with_documentation():
    """Test extraction of constants with documentation comments."""
    code = '''class Config
  # Application version number
  VERSION = "1.0.0"

  # Maximum number of retry attempts
  # Should be between 1 and 10
  MAX_RETRIES = 5
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.constants is not None
    assert len(config.constants) == 2

    version = next((c for c in config.constants if c.name == "VERSION"), None)
    assert version is not None
    assert version.doc is not None
    assert "Application version" in version.doc.summary

    max_retries = next((c for c in config.constants if c.name == "MAX_RETRIES"), None)
    assert max_retries is not None
    assert max_retries.doc is not None
    assert "Maximum number" in max_retries.doc.summary


def test_class_with_constants_and_methods():
    """Test extraction of constants alongside methods."""
    code = '''class Calculator
  PI = 3.14159
  E = 2.71828

  def circle_area(radius)
    PI * radius * radius
  end

  def self.euler_power(x)
    E ** x
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    calc = classes[0]

    # Check constants
    assert calc.constants is not None
    assert len(calc.constants) == 2
    const_names = {c.name for c in calc.constants}
    assert "PI" in const_names
    assert "E" in const_names

    # Check methods are still extracted
    assert len(calc.methods) >= 2
    method_names = {m.name for m in calc.methods}
    assert "circle_area" in method_names
    assert "euler_power" in method_names


def test_nested_class_constants():
    """Test extraction of constants from nested classes."""
    code = '''class Outer
  OUTER_CONSTANT = "outer"

  class Inner
    INNER_CONSTANT = "inner"

    def use_constant
      INNER_CONSTANT
    end
  end

  def use_constant
    OUTER_CONSTANT
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract both Outer and Inner classes
    assert len(classes) >= 1

    outer = next((c for c in classes if c.name == "Outer"), None)
    assert outer is not None
    assert outer.constants is not None
    outer_const = next((c for c in outer.constants if c.name == "OUTER_CONSTANT"), None)
    assert outer_const is not None


def test_constants_with_private_access():
    """Test extraction of constants after private modifier."""
    code = '''class SecretConfig
  PUBLIC_KEY = "public"

  private

  PRIVATE_KEY = "private"
  SECRET_TOKEN = "secret"
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.constants is not None
    assert len(config.constants) == 3

    public_key = next((c for c in config.constants if c.name == "PUBLIC_KEY"), None)
    assert public_key is not None
    assert public_key.access == "public"

    private_key = next((c for c in config.constants if c.name == "PRIVATE_KEY"), None)
    assert private_key is not None
    assert private_key.access == "private"

    secret_token = next((c for c in config.constants if c.name == "SECRET_TOKEN"), None)
    assert secret_token is not None
    assert secret_token.access == "private"


def test_empty_class_has_no_constants():
    """Test that empty classes have no constants."""
    code = '''class EmptyClass
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    empty = classes[0]
    assert empty.constants is None or len(empty.constants) == 0


def test_class_with_only_methods_no_constants():
    """Test class with methods but no constants."""
    code = '''class Calculator
  def add(a, b)
    a + b
  end

  def subtract(a, b)
    a - b
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    calc = classes[0]
    assert calc.constants is None or len(calc.constants) == 0
    assert len(calc.methods) == 2


def test_constants_with_protected_access():
    """Test extraction of constants after protected modifier."""
    code = '''class Config
  PUBLIC_VALUE = 1

  protected

  PROTECTED_VALUE = 2

  private

  PRIVATE_VALUE = 3
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.constants is not None
    assert len(config.constants) == 3

    public_val = next((c for c in config.constants if c.name == "PUBLIC_VALUE"), None)
    assert public_val is not None
    assert public_val.access == "public"

    protected_val = next((c for c in config.constants if c.name == "PROTECTED_VALUE"), None)
    assert protected_val is not None
    assert protected_val.access == "protected"

    private_val = next((c for c in config.constants if c.name == "PRIVATE_VALUE"), None)
    assert private_val is not None
    assert private_val.access == "private"


def test_complete_analysis_with_constants():
    """Test complete analysis of a Ruby file with constants."""
    code = '''# Configuration module
module Config
  # Version constant
  VERSION = "1.0.0"
  PORT = 8080
end

# Main application class
class Application
  API_KEY = "secret"
  DEBUG = true

  def initialize
    @config = Config
  end

  def version
    Config::VERSION
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    assert result.language == "ruby"
    assert len(result.classes) == 2

    # Check Config module
    config = next((c for c in result.classes if c.name == "Config"), None)
    assert config is not None
    assert config.kind == "module"
    assert config.constants is not None
    assert len(config.constants) == 2

    # Check Application class
    app = next((c for c in result.classes if c.name == "Application"), None)
    assert app is not None
    assert app.constants is not None
    assert len(app.constants) == 2


def test_only_uppercase_names_are_constants():
    """Test that only uppercase-starting identifiers are treated as constants."""
    code = '''class Test
  CONSTANT = 1
  NotConstant = 2  # Still a constant in Ruby (starts with uppercase)
  lowercase = 3   # Not a constant (regular assignment)
  @instance_var = 4  # Not a constant (instance variable)
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    test_class = classes[0]

    # Should extract CONSTANT and NotConstant, but not lowercase or @instance_var
    if test_class.constants:
        # All extracted constants should start with uppercase
        for const in test_class.constants:
            assert const.name[0].isupper(), f"Constant {const.name} should start with uppercase"


def test_constants_with_fields_and_methods():
    """Test that constants, fields, and methods are all extracted correctly."""
    code = '''class CompleteClass
  # Class constant
  VERSION = "1.0"

  attr_accessor :name, :value

  def initialize(name)
    @name = name
    @value = VERSION
  end

  def self.version
    VERSION
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    complete = classes[0]

    # Check constants
    assert complete.constants is not None
    assert len(complete.constants) == 1
    assert complete.constants[0].name == "VERSION"

    # Check fields (from attr_accessor)
    assert complete.fields is not None
    assert len(complete.fields) >= 2

    # Check methods
    assert len(complete.methods) >= 2


def test_rdoc_documented_constants():
    """Test constants with RDoc-style documentation."""
    code = '''class Config
  # @return [String] the application version
  VERSION = "1.0.0"

  # @return [Integer] maximum number of retries
  # @note This should be between 1 and 10
  MAX_RETRIES = 5
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    config = classes[0]
    assert config.constants is not None
    assert len(config.constants) == 2

    version = next((c for c in config.constants if c.name == "VERSION"), None)
    assert version is not None
    assert version.doc is not None
    assert "@return" in version.doc.summary

    max_retries = next((c for c in config.constants if c.name == "MAX_RETRIES"), None)
    assert max_retries is not None
    assert max_retries.doc is not None
