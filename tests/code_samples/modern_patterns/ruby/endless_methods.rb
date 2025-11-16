# Endless Method Definitions Test Fixture
#
# This file tests endless method definitions (=>), introduced in Ruby 3.0.
# Endless methods provide a concise syntax for single-expression methods,
# similar to arrow functions in JavaScript or expression-bodied members in C#.
#
# Expected Metrics:
# - endless_methods: 8
# - Total methods: 10 (8 endless + 2 traditional)

class Calculator
  # Endless method use #1: Simple arithmetic
  def add(a, b) = a + b

  # Endless method use #2: Simple arithmetic
  def multiply(a, b) = a * b

  # Endless method use #3: With method call
  def square(x) = multiply(x, x)

  # Traditional method for comparison (NO endless method)
  def divide(a, b)
    return 0 if b.zero?
    a / b
  end
end

class StringFormatter
  # Endless method use #4: String operation
  def upcase_trim(str) = str.strip.upcase

  # Endless method use #5: String interpolation
  def greeting(name) = "Hello, #{name}!"

  # Endless method use #6: Conditional expression
  def title_case(str) = str.split.map(&:capitalize).join(" ")
end

module MathHelpers
  # Endless method use #7: Module method
  def self.pi = Math::PI

  # Endless method use #8: Calculation
  def self.circle_area(radius) = pi * radius ** 2
end

class User
  attr_reader :first_name, :last_name, :email

  def initialize(first_name, last_name, email)
    @first_name = first_name
    @last_name = last_name
    @email = email
  end

  # Endless method use #9: Instance method with instance variables
  def full_name = "#{first_name} #{last_name}"

  # Endless method use #10: Boolean expression
  def valid_email? = email.include?("@") && email.include?(".")

  # Traditional method for comparison (NO endless method)
  def profile_summary
    {
      name: full_name,
      email: email,
      valid: valid_email?
    }
  end
end

class Product
  attr_reader :price, :tax_rate

  def initialize(price, tax_rate = 0.1)
    @price = price
    @tax_rate = tax_rate
  end

  # Endless method use #11: Calculation with instance variables
  def tax_amount = price * tax_rate

  # Endless method use #12: Calculation with method call
  def total_price = price + tax_amount

  # Endless method use #13: Boolean expression
  def taxable? = tax_rate > 0

  # Endless method use #14: Conditional operator
  def display_price = taxable? ? total_price : price
end

# Rails-style example
class OrderItem
  attr_reader :quantity, :unit_price, :discount

  def initialize(quantity, unit_price, discount = 0)
    @quantity = quantity
    @unit_price = unit_price
    @discount = discount
  end

  # Endless method use #15: Calculation
  def subtotal = quantity * unit_price

  # Endless method use #16: Calculation with discount
  def total = subtotal - discount

  # Endless method use #17: Boolean check
  def discounted? = discount > 0
end
