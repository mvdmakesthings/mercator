# Ruby with YARD type documentation

##
# Calculator class with YARD type hints.
class Calculator
  ##
  # Add two numbers.
  # @param x [Integer] First number
  # @param y [Integer] Second number
  # @return [Integer] Sum
  def add(x, y)
    x + y
  end

  ##
  # Process string data.
  # @param data [String] Input string
  # @return [Boolean] Success
  def process(data)
    !data.empty?
  end
end
