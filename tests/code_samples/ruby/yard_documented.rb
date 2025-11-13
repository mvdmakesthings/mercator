# frozen_string_literal: true

# A comprehensive example demonstrating YARD documentation with type hints
# This file is used for testing the Ruby analyzer's YARD parsing capabilities

# Calculator module providing mathematical operations
# @author Test Author
# @since 1.0.0
module Calculator
  # Add two numbers together
  # @param a [Integer] first number
  # @param b [Integer] second number
  # @return [Integer] the sum of a and b
  def self.add(a, b)
    a + b
  end

  # Multiply two numbers
  # @param a [Numeric] first number
  # @param b [Numeric] second number
  # @return [Numeric] the product of a and b
  def self.multiply(a, b)
    a * b
  end

  # Divide two numbers safely
  # @param numerator [Float] the dividend
  # @param denominator [Float] the divisor
  # @return [Float, nil] the quotient or nil if division by zero
  def self.divide(numerator, denominator)
    return nil if denominator.zero?
    numerator / denominator
  end
end

# User class representing a system user
# Demonstrates various YARD documentation patterns
class User
  attr_reader :id, :username

  # Initialize a new user
  # @param id [Integer] unique identifier
  # @param username [String] user's login name
  # @param options [Hash] optional configuration
  # @option options [String] :email user's email address
  # @option options [Boolean] :active whether user is active
  # @option options [Array<String>] :roles user's assigned roles
  def initialize(id, username, options = {})
    @id = id
    @username = username
    @email = options[:email]
    @active = options.fetch(:active, true)
    @roles = options.fetch(:roles, [])
  end

  # Get user's display name
  # @return [String] formatted display name
  def display_name
    "User ##{@id}: #{@username}"
  end

  # Check if user is administrator
  # @return [Boolean] true if user has admin role
  def admin?
    @roles.include?('admin')
  end

  # Send notification to user
  # @param message [String] notification message
  # @param priority [Symbol] priority level (:low, :medium, :high)
  # @return [Boolean] true if notification sent successfully
  def notify(message, priority = :medium)
    return false unless @active
    # Implementation would go here
    true
  end

  # Update user attributes
  # @param attributes [Hash] attributes to update
  # @option attributes [String] :username new username
  # @option attributes [String] :email new email
  # @option attributes [Array<String>] :roles new roles
  # @return [Boolean] true if update successful
  # @raise [ArgumentError] if attributes is not a Hash
  def update(attributes)
    raise ArgumentError, 'attributes must be a Hash' unless attributes.is_a?(Hash)

    @username = attributes[:username] if attributes.key?(:username)
    @email = attributes[:email] if attributes.key?(:email)
    @roles = attributes[:roles] if attributes.key?(:roles)
    true
  end

  # Process items with a block
  # @param items [Array] items to process
  # @yield [Object] yields each item to the block
  # @return [Array] processed items
  def process_items(items, &block)
    items.map(&block)
  end

  # Find users by criteria
  # @param criteria [Hash] search criteria
  # @return [Array<User>] matching users
  def self.find_by(criteria)
    # Implementation would query database
    []
  end

  # Create a new user
  # @param attributes [Hash] user attributes
  # @return [User, nil] created user or nil on failure
  def self.create(attributes)
    return nil unless valid_attributes?(attributes)
    new(attributes[:id], attributes[:username], attributes)
  end

  # Validate user attributes
  # @param attributes [Hash] attributes to validate
  # @return [Boolean] true if attributes are valid
  def self.valid_attributes?(attributes)
    attributes.is_a?(Hash) && attributes.key?(:id) && attributes.key?(:username)
  end

  private

  # Internal validation method
  # @param value [Object] value to validate
  # @return [Boolean] validation result
  def validate_internal(value)
    !value.nil?
  end
end

# FileProcessor class for handling file operations
class FileProcessor
  # Read file contents
  # @param path [String, Pathname] file path
  # @param encoding [String] file encoding
  # @return [String, nil] file contents or nil on error
  def read_file(path, encoding = 'utf-8')
    File.read(path, encoding: encoding)
  rescue StandardError
    nil
  end

  # Write data to file
  # @param path [String] file path
  # @param data [String, #to_s] data to write
  # @param options [Hash] write options
  # @option options [Boolean] :append append to file
  # @option options [String] :encoding file encoding
  # @return [Integer] number of bytes written
  def write_file(path, data, options = {})
    mode = options[:append] ? 'a' : 'w'
    File.write(path, data, mode: mode)
  end

  # Process file with callback
  # @param path [String] file path
  # @yield [String] yields each line to the block
  # @return [void]
  def process_lines(path, &block)
    File.foreach(path, &block)
  end

  # Transform file contents
  # @param input_path [String] input file path
  # @param output_path [String] output file path
  # @yield [String] yields content for transformation
  # @yieldreturn [String] transformed content
  # @return [Boolean] true if successful
  def transform_file(input_path, output_path)
    content = read_file(input_path)
    return false unless content

    transformed = yield(content)
    write_file(output_path, transformed)
    true
  end

  # Batch process files
  # @param paths [Array<String>] file paths to process
  # @yield [String, Integer] yields file path and index
  # @return [Hash<String, Boolean>] processing results by path
  def batch_process(paths)
    results = {}
    paths.each_with_index do |path, index|
      results[path] = yield(path, index)
    end
    results
  end
end

# DataTransformer with complex type annotations
class DataTransformer
  # Transform data with multiple possible types
  # @param input [String, Integer, Array, Hash] input data
  # @return [String, Integer, Array, Hash] transformed data
  def transform(input)
    case input
    when String then input.upcase
    when Integer then input * 2
    when Array then input.map { |x| transform(x) }
    when Hash then input.transform_values { |v| transform(v) }
    else input
    end
  end

  # Process with duck typing
  # @param reader [#read] object that responds to read
  # @param writer [#write] object that responds to write
  # @return [Boolean] true if successful
  def copy_data(reader, writer)
    data = reader.read
    writer.write(data)
    true
  end

  # Generic processor
  # @param processor [#call] callable processor
  # @param data [Object] data to process
  # @return [Object] processed data
  def apply_processor(processor, data)
    processor.call(data)
  end

  # Multiple return types
  # @param value [Object] value to check
  # @return [TrueClass, FalseClass, nil] validation result
  def validate(value)
    return true if value.is_a?(String) && !value.empty?
    return false if value.nil?
    nil
  end
end

# Example with generic and complex types
class Repository
  # Find records by query
  # @param query [Hash<Symbol, Object>] query parameters
  # @return [Array<Hash<Symbol, Object>>] matching records
  def find(query)
    []
  end

  # Save multiple records
  # @param records [Array<Hash>] records to save
  # @return [Array<Integer>] IDs of saved records
  def save_all(records)
    records.map { |r| save_one(r) }
  end

  # Complex nested type
  # @param config [Hash<String, Hash<Symbol, Array<Integer>>>] configuration
  # @return [Boolean] true if valid configuration
  def validate_config(config)
    config.is_a?(Hash)
  end

  private

  # Save single record
  # @param record [Hash] record to save
  # @return [Integer] generated ID
  def save_one(record)
    record.hash.abs
  end
end
