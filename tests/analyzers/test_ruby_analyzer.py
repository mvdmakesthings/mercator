"""
Tests for the Ruby analyzer implementation.
Tests focus on Ruby-specific features like dynamic typing, instance variables, and modules.
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.models import ClassInfo, FunctionInfo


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


def test_module_mixins():
    """Test extraction of classes with module includes/extends."""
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
