"""
Tests for Ruby 3.x modern features in the Ruby analyzer.
Tests focus on endless methods, pattern matching, numbered parameters, and other Ruby 3.0+ syntax.
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer


def test_endless_method_simple():
    """Test extraction of simple endless method definition."""
    code = '''def greeting = "Hello, World!"'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "greeting"
    assert len(func.parameters) == 0
    assert func.attributes is not None
    assert "endless_method" in func.attributes
    assert "=" in func.signature


def test_endless_method_with_single_param():
    """Test extraction of endless method with one parameter."""
    code = '''def double(n) = n * 2'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "double"
    assert len(func.parameters) == 1
    assert func.parameters[0].name == "n"
    assert func.attributes is not None
    assert "endless_method" in func.attributes


def test_endless_method_with_multiple_params():
    """Test extraction of endless method with multiple parameters."""
    code = '''def add(a, b) = a + b'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "add"
    assert len(func.parameters) == 2
    assert func.parameters[0].name == "a"
    assert func.parameters[1].name == "b"
    assert func.attributes is not None
    assert "endless_method" in func.attributes


def test_endless_method_with_string_interpolation():
    """Test extraction of endless method with string interpolation."""
    code = '''def greet(name) = "Hello, #{name}!"'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "greet"
    assert len(func.parameters) == 1
    assert func.parameters[0].name == "name"
    assert func.attributes is not None
    assert "endless_method" in func.attributes


def test_endless_method_complex_expression():
    """Test extraction of endless method with complex expression."""
    code = '''def calculate(a, b, c) = (a + b) * c'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "calculate"
    assert len(func.parameters) == 3
    assert func.attributes is not None
    assert "endless_method" in func.attributes


def test_endless_class_method():
    """Test extraction of endless class method (singleton method)."""
    code = '''class MathUtils
  def self.triple(n) = n * 3
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    math_utils = classes[0]
    assert math_utils.name == "MathUtils"
    assert len(math_utils.methods) == 1

    method = math_utils.methods[0]
    assert method.name == "triple"
    assert method.is_static is True
    assert method.attributes is not None
    assert "endless_method" in method.attributes


def test_endless_instance_method_in_class():
    """Test extraction of endless instance method within a class."""
    code = '''class Calculator
  def square(n) = n * n
  def cube(n) = n * n * n
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    calc = classes[0]
    assert calc.name == "Calculator"
    assert len(calc.methods) == 2

    square = next((m for m in calc.methods if m.name == "square"), None)
    assert square is not None
    assert square.is_static is False
    assert square.attributes is not None
    assert "endless_method" in square.attributes

    cube = next((m for m in calc.methods if m.name == "cube"), None)
    assert cube is not None
    assert cube.attributes is not None
    assert "endless_method" in cube.attributes


def test_traditional_method_no_endless_attribute():
    """Test that traditional methods don't have endless_method attribute."""
    code = '''def traditional
  "old style"
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "traditional"
    # Should not have attributes or should not have endless_method
    assert func.attributes is None or "endless_method" not in func.attributes


def test_mixed_endless_and_traditional():
    """Test class with both endless and traditional methods."""
    code = '''class Mixed
  def endless_one(x) = x + 1

  def traditional_one(x)
    x + 1
  end

  def endless_two(x, y) = x * y

  def traditional_two(x, y)
    x * y
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    mixed = classes[0]
    assert len(mixed.methods) == 4

    endless_one = next((m for m in mixed.methods if m.name == "endless_one"), None)
    assert endless_one is not None
    assert endless_one.attributes is not None
    assert "endless_method" in endless_one.attributes

    traditional_one = next((m for m in mixed.methods if m.name == "traditional_one"), None)
    assert traditional_one is not None
    assert traditional_one.attributes is None or "endless_method" not in traditional_one.attributes

    endless_two = next((m for m in mixed.methods if m.name == "endless_two"), None)
    assert endless_two is not None
    assert endless_two.attributes is not None
    assert "endless_method" in endless_two.attributes

    traditional_two = next((m for m in mixed.methods if m.name == "traditional_two"), None)
    assert traditional_two is not None
    assert traditional_two.attributes is None or "endless_method" not in traditional_two.attributes


def test_pattern_matching_doesnt_break_extraction():
    """Test that pattern matching syntax doesn't break class/method extraction."""
    code = '''class DataProcessor
  def process(value)
    case value
    in { name: String, age: Integer }
      puts "Person"
    in { x: Integer, y: Integer }
      puts "Point"
    else
      puts "Unknown"
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    processor = classes[0]
    assert processor.name == "DataProcessor"
    assert len(processor.methods) == 1
    assert processor.methods[0].name == "process"


def test_pattern_matching_with_rightward_assignment():
    """Test that rightward assignment doesn't break extraction."""
    code = '''class Extractor
  def extract_info(data)
    data => { name:, age: }
    puts "Name: #{name}, Age: #{age}"
  rescue NoMatchingPatternError
    puts "Invalid data"
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    extractor = classes[0]
    assert extractor.name == "Extractor"
    assert len(extractor.methods) == 1
    assert extractor.methods[0].name == "extract_info"


def test_numbered_parameters_in_blocks():
    """Test that numbered parameters (_1, _2) don't break method extraction."""
    code = '''class Processor
  def transform(items)
    items.map { _1 * 2 }
  end

  def combine(pairs)
    pairs.map { "#{_1}: #{_2}" }
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    processor = classes[0]
    assert processor.name == "Processor"
    assert len(processor.methods) == 2

    transform = next((m for m in processor.methods if m.name == "transform"), None)
    assert transform is not None
    assert len(transform.parameters) == 1

    combine = next((m for m in processor.methods if m.name == "combine"), None)
    assert combine is not None
    assert len(combine.parameters) == 1


def test_hash_shorthand_syntax():
    """Test that hash shorthand syntax doesn't break extraction."""
    code = '''class Factory
  def create_hash(x, y, z)
    {x:, y:, z:}
  end

  def merge_data(name, age, city)
    defaults = { country: "USA" }
    defaults.merge({name:, age:, city:})
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    factory = classes[0]
    assert factory.name == "Factory"
    assert len(factory.methods) == 2

    create_hash = next((m for m in factory.methods if m.name == "create_hash"), None)
    assert create_hash is not None
    assert len(create_hash.parameters) == 3

    merge_data = next((m for m in factory.methods if m.name == "merge_data"), None)
    assert merge_data is not None
    assert len(merge_data.parameters) == 3


def test_keyword_arguments_with_hash_shorthand():
    """Test keyword arguments don't break when used with modern features."""
    code = '''def process_options(name:, age:, city: "Unknown")
  result = {name:, age:, city:}
  puts result
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "process_options"
    # Keyword arguments may or may not be captured as regular parameters
    # Just ensure the method is extracted


def test_find_pattern_matching():
    """Test that find pattern matching doesn't break extraction."""
    code = '''class UserFinder
  def find_user(users)
    case users
    in [*, { name: "Alice", **rest }, *]
      puts "Found Alice"
    else
      puts "Not found"
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    finder = classes[0]
    assert finder.name == "UserFinder"
    assert len(finder.methods) == 1
    assert finder.methods[0].name == "find_user"


def test_pin_operator_pattern_matching():
    """Test that pin operator in pattern matching doesn't break extraction."""
    code = '''class Matcher
  def check_expected(actual, expected)
    case actual
    in ^expected
      "Matches"
    else
      "No match"
    end
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    matcher = classes[0]
    assert matcher.name == "Matcher"
    assert len(matcher.methods) == 1
    assert matcher.methods[0].name == "check_expected"


def test_comprehensive_ruby3_features():
    """Test comprehensive example with all Ruby 3.x features."""
    code = '''class ModernRuby
  attr_accessor :value

  # Endless constructor
  def initialize(val) = (@value = val)

  # Endless getter
  def doubled = value * 2

  # Endless predicate
  def positive? = value > 0

  # Pattern matching
  def transform(operations)
    operations.map {
      case _1
      in { op: :add, n: } then value + n
      in { op: :multiply, n: } then value * n
      else value
      end
    }
  end

  # Hash shorthand
  def to_hash
    val = @value
    doubled = val * 2
    {val:, doubled:}
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    assert len(result.classes) == 1
    modern = result.classes[0]
    assert modern.name == "ModernRuby"

    # Check endless methods
    initialize = next((m for m in modern.methods if m.name == "initialize"), None)
    assert initialize is not None
    assert initialize.attributes is not None
    assert "endless_method" in initialize.attributes

    doubled = next((m for m in modern.methods if m.name == "doubled"), None)
    assert doubled is not None
    assert doubled.attributes is not None
    assert "endless_method" in doubled.attributes

    positive = next((m for m in modern.methods if m.name == "positive?"), None)
    assert positive is not None
    assert positive.attributes is not None
    assert "endless_method" in positive.attributes

    # Check traditional methods with modern features still work
    transform = next((m for m in modern.methods if m.name == "transform"), None)
    assert transform is not None

    to_hash = next((m for m in modern.methods if m.name == "to_hash"), None)
    assert to_hash is not None


def test_complete_ruby3_file_analysis():
    """Test complete analysis of a file with Ruby 3.x features."""
    code = '''# Modern Ruby module
module MathHelpers
  def self.triple(n) = n * 3
  def self.quadruple(n) = n * 4
end

class Calculator
  def square(n) = n * n

  def process_list(items)
    items.map { _1 * 2 }.select { _1 > 10 }
  end

  def create_result(value, error)
    {value:, error:}
  end
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    result = analyzer.analyze()

    # Should extract both module and class
    assert len(result.classes) >= 1

    # Find Calculator class
    calc = next((c for c in result.classes if c.name == "Calculator"), None)
    assert calc is not None
    assert len(calc.methods) >= 3

    # Verify endless method
    square = next((m for m in calc.methods if m.name == "square"), None)
    assert square is not None
    assert square.attributes is not None
    assert "endless_method" in square.attributes

    # Verify methods with modern features don't break
    process_list = next((m for m in calc.methods if m.name == "process_list"), None)
    assert process_list is not None

    create_result = next((m for m in calc.methods if m.name == "create_result"), None)
    assert create_result is not None


def test_endless_method_with_parentheses():
    """Test endless method with explicit parentheses."""
    code = '''def add(a, b) = (a + b)'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "add"
    assert len(func.parameters) == 2
    assert func.attributes is not None
    assert "endless_method" in func.attributes


def test_endless_method_with_method_call():
    """Test endless method that calls another method."""
    code = '''class Helper
  def format(str) = str.upcase.strip
end'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    helper = classes[0]
    assert len(helper.methods) == 1

    format_method = helper.methods[0]
    assert format_method.name == "format"
    assert format_method.attributes is not None
    assert "endless_method" in format_method.attributes


def test_endless_method_with_conditional():
    """Test endless method with ternary operator."""
    code = '''def sign(n) = n > 0 ? 1 : -1'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "sign"
    assert func.attributes is not None
    assert "endless_method" in func.attributes


def test_endless_method_with_array_literal():
    """Test endless method that returns array literal."""
    code = '''def pair(x, y) = [x, y]'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "pair"
    assert len(func.parameters) == 2
    assert func.attributes is not None
    assert "endless_method" in func.attributes


def test_endless_method_with_hash_literal():
    """Test endless method that returns hash literal."""
    code = '''def create_pair(key, value) = { key => value }'''

    analyzer = RubyAnalyzer("/test/file.rb", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.name == "create_pair"
    assert len(func.parameters) == 2
    assert func.attributes is not None
    assert "endless_method" in func.attributes
