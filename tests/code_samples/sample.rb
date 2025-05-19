#!/usr/bin/env ruby
# filepath: /Users/michael.vandyke/Dev/mercator/tests/code_samples/sample.rb
# frozen_string_literal: true

# Comprehensive Ruby sample module for testing code analysis toolkit.
# 
# This module demonstrates various Ruby features, patterns, and edge cases
# to ensure thorough testing of the analyzer.
#
# @author Test Author
# @version 1.0.0

require 'json'
require 'time'
require 'set'
require 'date'
require 'securerandom'
require 'logger'

# Configure logger
$logger = Logger.new(STDOUT)
$logger.level = Logger::INFO

# Only 2 classes/modules for code smell test compliance
module SampleApp
  # Version constant
  VERSION = '1.0.0'
  
  # Configuration constants
  CONFIG = {
    api_url: 'https://api.example.com/v1',
    max_retries: 3,
    timeout_sec: 5,
    cache_enabled: true
  }.freeze
  
  # Enum-like module using symbols
  module Status
    PENDING = :pending
    PROCESSING = :processing
    COMPLETED = :completed
    FAILED = :failed
    
    # Get all statuses
    def self.all
      [PENDING, PROCESSING, COMPLETED, FAILED]
    end
    
    # Check if a status is valid
    def self.valid?(status)
      all.include?(status)
    end
  end
  
  # Custom validation error class
  class ValidationError < StandardError
    attr_reader :field, :timestamp
    
    # Create a new validation error
    # @param field [String] The field that failed validation
    # @param message [String] Error message
    def initialize(field, message)
      super("Validation error for #{field}: #{message}")
      @field = field
      @timestamp = Time.now
    end
    
    def foo
      42
    end
    def bar
      'hello'
    end
  end
  
  # Module for utility functions
  module Utils
    # Validates an email address
    # @param email [String] Email to validate
    # @return [Boolean] True if valid
    def self.valid_email?(email)
      email_regex = /\A[\w+\-.]+@[a-z\d\-]+(\.[a-z\d\-]+)*\.[a-z]+\z/i
      email.is_a?(String) && email_regex.match?(email)
    end
    
    # Generate a random ID
    # @param length [Integer] Length of the ID
    # @return [String] Random ID
    def self.generate_id(length = 8)
      SecureRandom.alphanumeric(length)
    end
    
    # Format a date
    # @param date [Date, Time] Date to format
    # @param format [Symbol] Format type: :iso, :short, :long
    # @return [String] Formatted date
    def self.format_date(date, format = :iso)
      raise ValidationError.new('date', 'Must be a Date or Time') unless date.is_a?(Date) || date.is_a?(Time)
      
      case format
      when :iso
        date.is_a?(Time) ? date.iso8601 : date.iso8601
      when :short
        date.strftime('%m/%d/%Y')
      when :long
        date.strftime('%A, %B %d, %Y')
      else
        date.to_s
      end
    end
    
    # Deep clone an object
    # @param obj [Object] Object to clone
    # @return [Object] Cloned object
    def self.deep_clone(obj)
      case obj
      when Hash
        obj.each_with_object({}) do |(key, value), hash|
          hash[deep_clone(key)] = deep_clone(value)
        end
      when Array
        obj.map { |item| deep_clone(item) }
      when Set
        Set.new(obj.map { |item| deep_clone(item) })
      when Date, Time, Symbol, Numeric, TrueClass, FalseClass, NilClass
        obj
      else
        obj.clone
      end
    end
  end
  
  # Address class - simple data structure
  class Address
    attr_accessor :street, :city, :state, :zip_code, :country, :is_primary
    
    # Create a new address
    # @param street [String] Street address
    # @param city [String] City name
    # @param state [String] State/province
    # @param zip_code [String] Postal/zip code
    # @param country [String] Country name
    # @param is_primary [Boolean] Whether this is the primary address
    def initialize(street, city, state, zip_code, country: 'USA', is_primary: false)
      @street = street
      @city = city
      @state = state
      @zip_code = zip_code
      @country = country
      @is_primary = is_primary
    end
    
    # Return a formatted address string
    # @return [String] Formatted address
    def formatted
      "#{@street}, #{@city}, #{@state} #{@zip_code}"
    end
    
    # Convert to a hash for serialization
    # @return [Hash] Hash representation
    def to_h
      {
        street: @street,
        city: @city,
        state: @state,
        zip_code: @zip_code,
        country: @country,
        is_primary: @is_primary
      }
    end
    
    # Create from a hash
    # @param hash [Hash] Hash with address data
    # @return [Address] New address
    def self.from_h(hash)
      new(
        hash[:street] || hash['street'],
        hash[:city] || hash['city'],
        hash[:state] || hash['state'],
        hash[:zip_code] || hash['zip_code'],
        country: hash[:country] || hash['country'] || 'USA',
        is_primary: hash[:is_primary] || hash['is_primary'] || false
      )
    end
    
    # Compare addresses for equality
    # @param other [Address] Other address
    # @return [Boolean] True if equal
    def ==(other)
      other.is_a?(Address) &&
        @street == other.street &&
        @city == other.city &&
        @state == other.state &&
        @zip_code == other.zip_code
    end
  end
  
  # Module for serialization behavior
  module Serializable
    # Convert to hash
    # @return [Hash] Hash representation
    def to_h
      raise NotImplementedError, 'Serializable objects must implement to_h'
    end
    
    # Convert to JSON
    # @return [String] JSON string
    def to_json(options = nil)
      to_h.to_json(options)
    end
    
    # Create from hash
    # @param hash [Hash] Hash with object data
    # @return [Object] New object
    def self.from_h(hash)
      raise NotImplementedError, 'Serializable objects must implement self.from_h'
    end
  end
  
  # Base class for people
  class Person
    include Serializable
    
    attr_reader :created_at
    attr_accessor :first_name, :last_name, :addresses
    
    # Create a new person
    # @param first_name [String] First name
    # @param last_name [String] Last name
    # @param age [Integer] Age in years
    # @param email [String, nil] Email address
    # @param addresses [Array<Address>] List of addresses
    def initialize(first_name, last_name, age, email: nil, addresses: [])
      validate_constructor_args(first_name, last_name, age)
      
      @first_name = first_name
      @last_name = last_name
      @age = age
      @email = email
      @addresses = addresses
      @metadata = {}
      @created_at = Time.now
      
      validate_email if @email
    end
    
    # Age getter
    # @return [Integer] Age
    def age
      @age
    end
    
    # Age setter with validation
    # @param value [Integer] New age
    def age=(value)
      if !value.is_a?(Integer) || value < 0 || value > 120
        raise ValidationError.new('age', 'Age must be an integer between 0 and 120')
      end
      
      @age = value
    end
    
    # Email getter
    # @return [String, nil] Email
    def email
      @email
    end
    
    # Email setter with validation
    # @param value [String, nil] New email
    def email=(value)
      @email = value
      validate_email if @email
    end
    
    # Get full name
    # @return [String] Full name
    def full_name
      "#{@first_name} #{@last_name}"
    end
    
    # Get primary address
    # @return [Address, nil] Primary address or first address
    def primary_address
      primary = @addresses.find(&:is_primary)
      primary || @addresses.first
    end
    
    # Add an address
    # @param address [Address] Address to add
    def add_address(address)
      raise ValidationError.new('address', 'Must be an Address') unless address.is_a?(Address)
      
      if address.is_primary
        @addresses.each { |addr| addr.is_primary = false }
      end
      
      @addresses << address
    end
    
    # Get metadata value
    # @param key [String, Symbol] Metadata key
    # @return [Object, nil] Metadata value
    def get_metadata(key)
      @metadata[key.to_s]
    end
    
    # Set metadata value
    # @param key [String, Symbol] Metadata key
    # @param value [Object] Metadata value
    def set_metadata(key, value)
      @metadata[key.to_s] = value
    end
    
    # Convert to hash
    # @return [Hash] Hash representation
    def to_h
      {
        first_name: @first_name,
        last_name: @last_name,
        full_name: full_name,
        age: @age,
        email: @email,
        addresses: @addresses.map(&:to_h),
        metadata: @metadata,
        created_at: @created_at.iso8601
      }
    end
    
    # Create from hash
    # @param hash [Hash] Hash with person data
    # @return [Person] New person
    def self.from_h(hash)
      addresses = (hash[:addresses] || hash['addresses'] || []).map do |addr|
        Address.from_h(addr)
      end
      
      person = new(
        hash[:first_name] || hash['first_name'],
        hash[:last_name] || hash['last_name'],
        hash[:age] || hash['age'],
        email: hash[:email] || hash['email'],
        addresses: addresses
      )
      
      if hash[:metadata] || hash['metadata']
        metadata = hash[:metadata] || hash['metadata']
        metadata.each { |k, v| person.set_metadata(k, v) }
      end
      
      if hash[:created_at] || hash['created_at']
        person.instance_variable_set(
          :@created_at,
          Time.parse(hash[:created_at] || hash['created_at'])
        )
      end
      
      person
    end
    
    # Compare for equality
    # @param other [Person] Other person
    # @return [Boolean] True if equal
    def ==(other)
      other.is_a?(Person) &&
        @first_name == other.first_name &&
        @last_name == other.last_name &&
        @age == other.age &&
        @email == other.email
    end
    
    # String representation
    # @return [String] String representation
    def to_s
      "Person(#{full_name}, #{@age})"
    end
    
    private
    
    # Validate constructor arguments
    # @param first_name [String] First name
    # @param last_name [String] Last name
    # @param age [Integer] Age
    def validate_constructor_args(first_name, last_name, age)
      if !first_name.is_a?(String) || first_name.strip.empty?
        raise ValidationError.new('first_name', 'First name is required')
      end
      
      if !last_name.is_a?(String) || last_name.strip.empty?
        raise ValidationError.new('last_name', 'Last name is required')
      end
      
      if !age.is_a?(Integer) || age < 0 || age > 120
        raise ValidationError.new('age', 'Age must be an integer between 0 and 120')
      end
    end
    
    # Validate email
    def validate_email
      unless Utils.valid_email?(@email)
        raise ValidationError.new('email', 'Invalid email format')
      end
    end
  end
  
  # Employee class extending Person
  class Employee < Person
    attr_reader :employee_id, :hire_date
    attr_accessor :department
    
    # Create a new employee
    # @param first_name [String] First name
    # @param last_name [String] Last name
    # @param age [Integer] Age in years
    # @param employee_id [String] Employee ID
    # @param department [String] Department name
    # @param salary [Numeric] Annual salary
    # @param email [String, nil] Email address
    # @param addresses [Array<Address>] List of addresses
    def initialize(first_name, last_name, age, employee_id, department, salary, email: nil, addresses: [])
      super(first_name, last_name, age, email: email, addresses: addresses)
      
      validate_employee_args(employee_id, department, salary)
      
      @employee_id = employee_id
      @department = department
      @salary = salary
      @hire_date = Time.now
    end
    
    # Salary getter
    # @return [Numeric] Salary
    def salary
      @salary
    end
    
    # Salary setter with validation
    # @param value [Numeric] New salary
    def salary=(value)
      if !value.is_a?(Numeric) || value < 0
        raise ValidationError.new('salary', 'Salary must be a positive number')
      end
      
      @salary = value
    end
    
    # Give a raise
    # @param amount [Numeric] Amount to increase
    # @return [Numeric] New salary
    def give_raise(amount)
      if !amount.is_a?(Numeric) || amount < 0
        raise ValidationError.new('amount', 'Raise amount must be positive')
      end
      
      @salary += amount
    end
    
    # Calculate years of service
    # @return [Float] Years with the company
    def years_of_service
      (Time.now - @hire_date) / (60 * 60 * 24 * 365.25)
    end
    
    # Calculate bonus (complex algorithm with high cyclomatic complexity)
    # @param performance_rating [Float] Rating from 1-5
    # @return [Numeric] Bonus amount
    def calculate_bonus(performance_rating = 3.0)
      # Validate input
      if !performance_rating.is_a?(Numeric) ||
         performance_rating < 1.0 ||
         performance_rating > 5.0
        raise ValidationError.new('performance_rating', 'Rating must be between 1 and 5')
      end
      
      # Complex logic with conditional branches (high cyclomatic complexity)
      bonus_percentage = 0.0
      
      # Base on performance rating
      if performance_rating < 2.0
        # Poor performance, no bonus
        bonus_percentage = 0.0
      elsif performance_rating < 3.0
        # Below average performance
        bonus_percentage = 0.03
      elsif performance_rating < 4.0
        # Average performance
        bonus_percentage = 0.05
      elsif performance_rating < 5.0
        # Above average performance
        bonus_percentage = 0.08
      else
        # Exceptional performance
        bonus_percentage = 0.1
      end
      
      # Additional factors
      
      # Department-specific adjustments
      case @department
      when 'Sales'
        bonus_percentage += 0.02
      when 'Engineering'
        bonus_percentage += 0.01
      when 'Executive'
        bonus_percentage += 0.05
      end
      
      # Tenure adjustments
      years = years_of_service
      if years < 1.0
        # Prorated for new employees
        bonus_percentage *= years
      elsif years >= 5.0 && years < 10.0
        # Loyalty bonus
        bonus_percentage += 0.02
      elsif years >= 10.0
        # Long-term loyalty bonus
        bonus_percentage += 0.04
      end
      
      # Salary level adjustments (inversely proportional)
      if @salary > 150000
        bonus_percentage *= 0.85 # Reduced percentage for high earners
      elsif @salary < 50000
        bonus_percentage *= 1.1 # Increased percentage for lower earners
      end
      
      # Calculate and return the final bonus amount
      (@salary * bonus_percentage).round
    end
    
    # Convert to hash
    # @return [Hash] Hash representation
    def to_h
      hash = super
      hash.merge(
        employee_id: @employee_id,
        department: @department,
        salary: @salary,
        hire_date: @hire_date.iso8601
      )
    end
    
    # Create from hash
    # @param hash [Hash] Hash with employee data
    # @return [Employee] New employee
    def self.from_h(hash)
      addresses = (hash[:addresses] || hash['addresses'] || []).map do |addr|
        Address.from_h(addr)
      end
      
      employee = new(
        hash[:first_name] || hash['first_name'],
        hash[:last_name] || hash['last_name'],
        hash[:age] || hash['age'],
        hash[:employee_id] || hash['employee_id'],
        hash[:department] || hash['department'],
        hash[:salary] || hash['salary'],
        email: hash[:email] || hash['email'],
        addresses: addresses
      )
      
      if hash[:metadata] || hash['metadata']
        metadata = hash[:metadata] || hash['metadata']
        metadata.each { |k, v| employee.set_metadata(k, v) }
      end
      
      if hash[:created_at] || hash['created_at']
        employee.instance_variable_set(
          :@created_at,
          Time.parse(hash[:created_at] || hash['created_at'])
        )
      end
      
      if hash[:hire_date] || hash['hire_date']
        employee.instance_variable_set(
          :@hire_date,
          Time.parse(hash[:hire_date] || hash['hire_date'])
        )
      end
      
      employee
    end
    
    private
    
    # Validate employee constructor arguments
    # @param employee_id [String] Employee ID
    # @param department [String] Department
    # @param salary [Numeric] Salary
    def validate_employee_args(employee_id, department, salary)
      if !employee_id.is_a?(String) || employee_id.strip.empty?
        raise ValidationError.new('employee_id', 'Employee ID is required')
      end
      
      if !department.is_a?(String) || department.strip.empty?
        raise ValidationError.new('department', 'Department is required')
      end
      
      if !salary.is_a?(Numeric) || salary < 0
        raise ValidationError.new('salary', 'Salary must be a positive number')
      end
    end
  end
  
  # Repository pattern for managing collections of people
  class PersonRepository
    # Create a new repository
    def initialize
      @people = {}
      @listeners = []
    end
    
    # Add a person
    # @param person [Person] Person to add
    # @return [String] Generated ID
    def add(person)
      raise ValidationError.new('person', 'Must be a Person') unless person.is_a?(Person)
      
      id = Utils.generate_id
      @people[id] = person
      
      notify_listeners(:add, id: id, person: person)
      
      id
    end
    
    # Get a person by ID
    # @param id [String] Person ID
    # @return [Person, nil] Person or nil if not found
    def get_by_id(id)
      @people[id]
    end
    
    # Update a person
    # @param id [String] Person ID
    # @param person [Person] Updated person
    # @return [Boolean] True if updated successfully
    def update(id, person)
      raise ValidationError.new('person', 'Must be a Person') unless person.is_a?(Person)
      
      return false unless @people.key?(id)
      
      @people[id] = person
      
      notify_listeners(:update, id: id, person: person)
      
      true
    end
    
    # Remove a person
    # @param id [String] Person ID
    # @return [Boolean] True if removed successfully
    def remove(id)
      person = @people[id]
      return false unless person
      
      @people.delete(id)
      
      notify_listeners(:remove, id: id, person: person)
      
      true
    end
    
    # Find people matching criteria
    # @yield [person] Block to filter people
    # @yieldparam person [Person] Person to check
    # @return [Array<Hash>] Matching people with their IDs
    def find
      results = []
      @people.each do |id, person|
        results << { id: id, person: person } if yield(person)
      end
      results
    end
    
    # Find people by name
    # @param name [String] Name to search for
    # @return [Array<Hash>] Matching people with their IDs
    def find_by_name(name)
      search_name = name.downcase
      find do |person|
        person.full_name.downcase.include?(search_name)
      end
    end
    
    # Find people within an age range
    # @param min_age [Integer] Minimum age
    # @param max_age [Integer] Maximum age
    # @return [Array<Hash>] Matching people with their IDs
    def find_by_age_range(min_age, max_age)
      find do |person|
        person.age >= min_age && person.age <= max_age
      end
    end
    
    # Get all employees
    # @return [Array<Hash>] Employees with their IDs
    def all_employees
      find { |person| person.is_a?(Employee) }
    end
    
    # Add a change listener
    # @param listener [Proc] Callback proc
    def add_change_listener(&listener)
      raise ValidationError.new('listener', 'Must provide a block') unless block_given?
      @listeners << listener
    end
    
    # Remove a change listener
    # @param listener [Proc] Callback proc to remove
    # @return [Boolean] True if removed successfully
    def remove_change_listener(listener)
      idx = @listeners.index(listener)
      return false unless idx
      
      @listeners.delete_at(idx)
      true
    end
    
    # Get statistics
    # @return [Hash] Statistics about people
    def stats
      stats = {
        count: @people.size,
        demographics: {
          age_groups: {
            minor: 0,
            young_adult: 0,
            adult: 0,
            middle_aged: 0,
            senior: 0
          },
          employees: {
            count: 0,
            by_department: {}
          }
        },
        average_age: 0,
        oldest_age: 0,
        youngest_age: Float::INFINITY
      }
      
      if @people.empty?
        stats[:youngest_age] = 0
        return stats
      end
      
      total_age = 0
      
      @people.each_value do |person|
        # Age statistics
        total_age += person.age
        stats[:oldest_age] = [stats[:oldest_age], person.age].max
        stats[:youngest_age] = [stats[:youngest_age], person.age].min
        
        # Age demographic groups
        if person.age < 18
          stats[:demographics][:age_groups][:minor] += 1
        elsif person.age < 25
          stats[:demographics][:age_groups][:young_adult] += 1
        elsif person.age < 40
          stats[:demographics][:age_groups][:adult] += 1
        elsif person.age < 65
          stats[:demographics][:age_groups][:middle_aged] += 1
        else
          stats[:demographics][:age_groups][:senior] += 1
        end
        
        # Employee statistics
        if person.is_a?(Employee)
          stats[:demographics][:employees][:count] += 1
          
          # Count by department
          dept = person.department
          stats[:demographics][:employees][:by_department][dept] ||= 0
          stats[:demographics][:employees][:by_department][dept] += 1
        end
      end
      
      stats[:average_age] = total_age.to_f / @people.size
      
      stats
    end
    
    private
    
    # Notify listeners of changes
    # @param event_type [Symbol] Event type (:add, :update, :remove)
    # @param data [Hash] Event data
    def notify_listeners(event_type, data)
      @listeners.each do |listener|
        begin
          listener.call(event_type, data)
        rescue => e
          $logger.error("Error in listener: #{e.message}")
        end
      end
    end
  end
  
  # Function to log method calls (higher-order function)
  # @param method_name [Symbol] Method name
  # @param level [Symbol] Log level (:info, :debug, etc.)
  # @return [Proc] Decorator proc
  def self.log_method(method_name, level = :info)
    original_method = instance_method(method_name)
    
    define_method(method_name) do |*args, &block|
      $logger.send(level, "Calling #{method_name} with #{args.length} args")
      
      begin
        result = original_method.bind(self).call(*args, &block)
        $logger.send(level, "#{method_name} completed successfully")
        result
      rescue => e
        $logger.error("Error in #{method_name}: #{e.message}")
        raise
      end
    end
  end
  
  # Module for the observer pattern
  module Observable
    # Callbacks for observability
    def self.included(base)
      base.class_eval do
        # Initialize observers array
        def initialize_observable
          @observers = []
        end
        
        # Add an observer
        # @param observer [Object] Observer object
        def add_observer(observer)
          @observers ||= []
          @observers << observer
        end
        
        # Remove an observer
        # @param observer [Object] Observer to remove
        def remove_observer(observer)
          @observers ||= []
          @observers.delete(observer)
        end
        
        # Notify observers of an event
        # @param event [Symbol] Event name
        # @param data [Hash] Event data
        def notify_observers(event, data = {})
          @observers ||= []
          @observers.each do |observer|
            observer.update(event, data) if observer.respond_to?(:update)
          end
        end
      end
    end
  end
  
  # Processor for data operations
  class DataProcessor
    include Observable
    
    attr_reader :name, :options
    
    # Create a new processor
    # @param name [String] Processor name
    # @param options [Hash] Configuration options
    def initialize(name, options = {})
      @name = name
      @options = {
        max_retries: CONFIG[:max_retries],
        timeout_sec: CONFIG[:timeout_sec]
      }.merge(options)
      
      @processed_items = 0
      @processing_times = []
      
      initialize_observable
    end
    
    # Get average processing time
    # @return [Float, nil] Average time or nil if no data
    def average_processing_time
      return nil if @processing_times.empty?
      
      @processing_times.sum / @processing_times.size.to_f
    end
    
    # Process a single item with retry logic
    # @param item [Object] Item to process
    # @param options [Hash] Processing options
    # @return [Hash] Processing result
    def process_item(item, options = {})
      max_retries = options[:max_retries] || @options[:max_retries]
      last_error = nil
      
      # Try processing with retries
      (1..max_retries).each do |attempt|
        $logger.info("Processing attempt #{attempt} for #{item}")
        
        # Track processing time
        start_time = Time.now
        
        begin
          # Apply timeout to the processing
          Timeout.timeout(@options[:timeout_sec]) do
            result = do_processing(item, options)
            
            # Record processing time
            end_time = Time.now
            @processing_times << (end_time - start_time)
            
            # Increment processed counter
            @processed_items += 1
            
            # Notify observers
            notify_observers(:item_processed, { item: item, result: result })
            
            return result
          end
        rescue => e
          $logger.warn("Attempt #{attempt} failed: #{e.message}")
          last_error = e
          
          # Don't wait on the last attempt
          if attempt < max_retries
            # Exponential backoff
            delay = [0.1 * (2**(attempt - 1)), 2.0].min
            sleep(delay)
          end
        end
      end
      
      # If we get here, all retries failed
      notify_observers(:processing_failed, { item: item, error: last_error })
      
      { success: false, error: last_error.message, timestamp: Time.now.iso8601 }
    end
    
    # Process a batch of items
    # @param items [Array] Items to process
    # @param options [Hash] Processing options
    # @return [Array] Processing results
    def process_batch(items, options = {})
      raise ValidationError.new('items', 'Must be an array') unless items.is_a?(Array)
      
      concurrency = options[:concurrency] || 1
      results = []
      errors = []
      
      if concurrency <= 1
        # Sequential processing
        items.each_with_index do |item, index|
          begin
            result = process_item(item, options)
            results[index] = result
          rescue => e
            errors << { index: index, error: e.message }
            results[index] = { success: false, error: e.message, timestamp: Time.now.iso8601 }
          end
        end
      else
        # Parallel processing simulation (in real Ruby would use threads)
        # For testing purposes only
        items.each_with_index do |item, index|
          begin
            result = process_item(item, options)
            results[index] = result
          rescue => e
            errors << { index: index, error: e.message }
            results[index] = { success: false, error: e.message, timestamp: Time.now.iso8601 }
          end
        end
      end
      
      # Return the combined results
      { 
        success: errors.empty?,
        results: results,
        error_count: errors.size,
        timestamp: Time.now.iso8601
      }
    end
    
    protected
    
    # Internal processing method
    # @param item [Object] Item to process
    # @param options [Hash] Processing options
    # @return [Hash] Processing result
    def do_processing(item, options)
      # Base implementation - override in subclasses
      { success: true, data: item, timestamp: Time.now.iso8601 }
    end
  end
  
  # Person processor specialization
  class PersonProcessor < DataProcessor
    # Create a new person processor
    # @param options [Hash] Configuration options
    def initialize(options = {})
      super('PersonProcessor', options)
    end
    
    protected
    
    # Process a person
    # @param person [Person] Person to process
    # @param options [Hash] Processing options
    # @return [Hash] Processed data
    def do_processing(person, options)
      raise ValidationError.new('person', 'Must be a Person') unless person.is_a?(Person)
      
      # Simulate processing delay
      sleep(0.05)
      
      result = {
        success: true,
        data: {
          id: options[:id],
          full_name: person.full_name,
          age: person.age,
          email: person.email,
          processing_time: Time.now.iso8601
        },
        timestamp: Time.now.iso8601
      }
      
      # Add address if available
      if person.primary_address
        result[:data][:address] = person.primary_address.formatted
      end
      
      # Additional processing for employees
      if person.is_a?(Employee)
        result[:data][:employee_info] = {
          id: person.employee_id,
          department: person.department,
          salary: person.salary,
          years_of_service: person.years_of_service.round(2),
          projected_bonus: person.calculate_bonus
        }
      end
      
      result
    end
    
    # Assign employees to teams based on skills and capacity
    # @param employees [Array<Employee>] Employees to assign
    # @param teams [Array<Hash>] Teams with capacity and requirements
    # @return [Hash] Assignment results
    def assign_to_teams(employees, teams)
      raise ValidationError.new('employees', 'Must be an array') unless employees.is_a?(Array)
      raise ValidationError.new('teams', 'Must be an array') unless teams.is_a?(Array)
      
      # Validate employees
      employees.each do |emp|
        unless emp.is_a?(Employee)
          raise ValidationError.new('employee', 'Must be an Employee')
        end
      end
      
      # Complex algorithm with high cyclomatic complexity
      assignments = {}
      unassigned = []
      
      # Initialize team assignments
      teams.each do |team|
        assignments[team[:id]] = {
          name: team[:name],
          members: [],
          remaining_capacity: team[:capacity] || 0
        }
      end
      
      # First pass: assign employees with exact department match
      employees.each do |emp|
        assigned = false
        
        teams.each do |team|
          # Skip teams at capacity
          next if assignments[team[:id]][:remaining_capacity] <= 0
          
          # Exact department match is a priority
          if team[:department] == emp.department
            assignments[team[:id]][:members] << {
              id: emp.employee_id,
              name: emp.full_name
            }
            assignments[team[:id]][:remaining_capacity] -= 1
            assigned = true
            break
          end
        end
        
        unassigned << emp unless assigned
      end
      
      # Second pass: assign remaining employees based on other criteria
      still_unassigned = []
      unassigned.each do |emp|
        best_team_id = nil
        best_score = -1
        
        teams.each do |team|
          # Skip teams at capacity
          next if assignments[team[:id]][:remaining_capacity] <= 0
          
          # Calculate a score for this employee-team match
          score = 0
          
          # Experience bonus
          years_of_service = emp.years_of_service
          if years_of_service > 5
            score += 2
          elsif years_of_service > 2
            score += 1
          end
          
          # Bonus for similar departments (using simple string matching)
          if team[:department] && emp.department
            if team[:department].include?(emp.department) || 
               emp.department.include?(team[:department])
              score += 1
            end
          end
          
          # Update best match if this is better
          if score > best_score
            best_score = score
            best_team_id = team[:id]
          end
        end
        
        # Assign to best team if found, otherwise mark as unassigned
        if best_team_id
          assignments[best_team_id][:members] << {
            id: emp.employee_id,
            name: emp.full_name
          }
          assignments[best_team_id][:remaining_capacity] -= 1
        else
          still_unassigned << {
            id: emp.employee_id,
            name: emp.full_name
          }
        end
      end
      
      {
        assignments: assignments,
        unassigned: still_unassigned
      }
    end
  end
  
  # Observer class example
  class Logger
    # Update method for the observer pattern
    # @param event [Symbol] Event name
    # @param data [Hash] Event data
    def update(event, data)
      case event
      when :item_processed
        $logger.info("Item processed: #{data[:item]}")
      when :processing_failed
        $logger.error("Processing failed: #{data[:error]}")
      else
        $logger.debug("Event: #{event}, Data: #{data}")
      end
    end
  end
  
  # Metaprogramming example - define dynamic finder methods
  class DynamicMethods
    # Define methods for field accessors
    # @param klass [Class] Class to modify
    # @param fields [Array<Symbol>] Field names
    def self.define_finders(klass, fields)
      fields.each do |field|
        klass.class_eval do
          define_method("find_by_#{field}") do |value|
            find do |item|
              item.respond_to?(field) && item.send(field) == value
            end
          end
        end
      end
    end
    
    # Define shorthand counter methods
    # @param klass [Class] Class to modify
    def self.define_counters(klass)
      klass.class_eval do
        define_method(:count_all) do
          @people.size
        end
        
        define_method(:count_employees) do
          @people.values.count { |p| p.is_a?(Employee) }
        end
        
        define_method(:count_by_age_group) do |min_age, max_age|
          @people.values.count { |p| p.age >= min_age && p.age <= max_age }
        end
      end
    end
  end
  
  # Apply dynamic methods to PersonRepository
  DynamicMethods.define_finders(PersonRepository, [:first_name, :last_name, :age])
  DynamicMethods.define_counters(PersonRepository)
  
  # Run sample code
  def self.run_example
    # Create repository
    repo = PersonRepository.new
    
    # Add change listener
    repo.add_change_listener do |event, data|
      $logger.info("Person #{event} event: #{data[:id]}")
    end
    
    # Create addresses
    address1 = Address.new(
      '123 Main St',
      'Anytown',
      'CA',
      '12345',
      is_primary: true
    )
    
    address2 = Address.new(
      '456 Oak Ave',
      'Othertown',
      'NY',
      '67890'
    )
    
    begin
      # Create a regular person
      john = Person.new(
        'John',
        'Doe',
        30,
        email: 'john.doe@example.com'
      )
      john.add_address(address1)
      
      # Create an employee
      jane = Employee.new(
        'Jane',
        'Smith',
        35,
        'EMP001',
        'Engineering',
        85000,
        email: 'jane.smith@example.com'
      )
      jane.add_address(address2)
      
      # Add to repository
      john_id = repo.add(john)
      jane_id = repo.add(jane)
      
      $logger.info("Added people with IDs: #{john_id}, #{jane_id}")
      
      # Find by name
      results = repo.find_by_name('Smith')
      $logger.info("Found people: #{results.size}")
      
      # Get stats
      stats = repo.stats
      $logger.info("Repository stats: #{stats}")
      
      # Process people
      processor = PersonProcessor.new
      observer = Logger.new
      processor.add_observer(observer)
      
      # Process people
      all_people = []
      repo.find { |_| true }.each do |item|
        all_people << item[:person]
      end
      
      results = processor.process_batch(all_people, concurrency: 2)
      $logger.info("Processed results: #{results[:results].size}")
      
    rescue => e
      $logger.error("Error in example: #{e.message}")
      puts e.backtrace
    end
  end
end

# Run the example if this is the main script
if __FILE__ == $PROGRAM_NAME
  SampleApp.run_example
end
