# Ruby 3.x Modern Features Test File
# This file demonstrates Ruby 3.0+ syntax features

# Endless method definitions (Ruby 3.0+)
def simple_greeting = "Hello"

def greeting_with_param(name) = "Hello, #{name}"

def add(a, b) = a + b

def multiply(x, y) = x * y

def complex_calc(a, b, c) = (a + b) * c

# Pattern matching (Ruby 2.7+ with refinements in 3.0+)
def check_value(value)
  case value
  in { name: String, age: Integer }
    puts "Person: #{name}, #{age}"
  in { x: Integer, y: Integer }
    puts "Point: (#{x}, #{y})"
  in [1, 2, 3]
    puts "Array match"
  else
    puts "No match"
  end
end

# Pattern matching with rightward assignment (Ruby 3.0+)
def process_data(data)
  data => { status: status, value: value }
  puts "Status: #{status}, Value: #{value}"
end

# Numbered block parameters (Ruby 2.7+)
def use_numbered_params
  [1, 2, 3].map { _1 * 2 }

  [[1, 2], [3, 4]].map { _1.sum }

  (1..5).select { _1.even? }

  # Multiple numbered parameters
  { a: 1, b: 2 }.map { "#{_1}: #{_2}" }
end

# Hash shorthand (Ruby 3.1+)
def create_hash(x, y, z)
  # Traditional way: {x: x, y: y, z: z}
  # Shorthand way:
  {x:, y:, z:}
end

def merge_hashes(name, age, city)
  defaults = { country: "USA" }
  defaults.merge({name:, age:, city:})
end

# Class with modern features
class Calculator
  # Endless instance method
  def square(n) = n * n

  # Endless class method
  def self.double(n) = n * 2

  # Traditional method with pattern matching
  def calculate(operation)
    case operation
    in { op: :add, x: a, y: b }
      a + b
    in { op: :multiply, x: a, y: b }
      a * b
    else
      0
    end
  end

  # Method using numbered parameters in blocks
  def process_list(items)
    items.map { _1 * 2 }.select { _1 > 10 }
  end

  # Method with hash shorthand
  def create_result(value, error)
    {value:, error:}
  end
end

# Module with endless methods
module MathHelpers
  def self.triple(n) = n * 3

  def self.quadruple(n) = n * 4

  def self.format_number(n) = "Number: #{n}"
end

# Complex pattern matching example
class DataProcessor
  def process(input)
    case input
    in { type: "user", data: { name:, age: } }
      puts "User: #{name}, #{age}"
    in { type: "product", data: { id:, price: } }
      puts "Product ##{id}: $#{price}"
    in { type: "order", items: [first, *rest] }
      puts "Order with #{rest.length + 1} items"
    else
      puts "Unknown input"
    end
  end

  # Rightward assignment in method
  def extract_user_info(data)
    data => { name:, email:, profile: { age:, city: } }
    puts "#{name} <#{email}> - #{age} years old in #{city}"
  rescue NoMatchingPatternError
    puts "Invalid data format"
  end
end

# Combination of features
class ModernRuby
  attr_accessor :value

  # Endless constructor
  def initialize(val) = (@value = val)

  # Endless getter with calculation
  def doubled = value * 2

  # Endless predicate
  def positive? = value > 0

  # Method with all modern features
  def transform(operations)
    operations.map {
      case _1
      in { op: :add, n: } then value + n
      in { op: :multiply, n: } then value * n
      else value
      end
    }
  end

  # Hash shorthand in return
  def to_hash
    val = @value
    doubled = val * 2
    {val:, doubled:}
  end
end

# Keyword arguments with pattern matching
def process_options(name:, age:, city: "Unknown")
  result = {name:, age:, city:}

  case result
  in { name: String, age: (0..150), city: String }
    "Valid: #{name}"
  else
    "Invalid"
  end
end

# Find pattern (Ruby 3.0+)
def find_user(users)
  case users
  in [*, { name: "Alice", **rest }, *]
    puts "Found Alice: #{rest}"
  else
    puts "Alice not found"
  end
end

# Pin operator in pattern matching (Ruby 3.0+)
def check_expected(actual, expected)
  case actual
  in ^expected
    "Matches expected value"
  else
    "Doesn't match"
  end
end
