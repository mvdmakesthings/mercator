# Comprehensive Ruby Metaprogramming Patterns Test Fixture
# This file contains diverse metaprogramming patterns for testing detection

# 1. define_method patterns
class DynamicMethods
  # Simple define_method
  define_method(:greet) do |name|
    "Hello, #{name}"
  end

  # define_method in loop
  [:add, :subtract, :multiply].each do |operation|
    define_method(operation) do |a, b|
      a.send(operation.to_s.sub(/e$/, ''), b)
    end
  end

  # Conditional define_method
  if ENV['FEATURE_ENABLED']
    define_method(:feature_method) { "Feature enabled" }
  end

  # Nested define_method
  define_method(:outer) do
    define_method(:inner) { "nested" }
  end
end

# 2. method_missing patterns
class DynamicProxy
  # Basic method_missing
  def method_missing(method_name, *args, &block)
    if method_name.to_s.start_with?('find_by_')
      attribute = method_name.to_s.sub('find_by_', '')
      "Finding by #{attribute}: #{args.first}"
    else
      super
    end
  end

  def respond_to_missing?(method_name, include_private = false)
    method_name.to_s.start_with?('find_by_') || super
  end
end

class ChainableProxy
  # method_missing returning self for chaining
  def method_missing(method_name, *args, &block)
    @chain ||= []
    @chain << method_name
    self
  end

  def result
    @chain.join(' -> ')
  end
end

# 3. eval patterns
class EvalExamples
  # Basic eval
  def evaluate_code(code_string)
    eval(code_string)
  end

  # class_eval for adding methods
  def self.add_accessor(name)
    class_eval do
      define_method(name) { instance_variable_get("@#{name}") }
      define_method("#{name}=") { |val| instance_variable_set("@#{name}", val) }
    end
  end

  # instance_eval for DSL
  def configure(&block)
    instance_eval(&block)
  end

  # module_eval for namespace manipulation
  def self.create_namespace(name)
    module_eval("module #{name}; end")
  end
end

module DSLModule
  # class_eval with string
  def self.create_method(name, body)
    class_eval("def #{name}; #{body}; end")
  end

  # instance_eval with context
  def self.dsl_context(&block)
    obj = Object.new
    obj.instance_eval(&block)
  end
end

# 4. send patterns
class DynamicDispatcher
  # Basic send
  def call_method(method_name, *args)
    send(method_name, *args)
  end

  # public_send for safety
  def safe_call(method_name, *args)
    public_send(method_name, *args)
  end

  # __send__ alternative
  def force_call(method_name, *args)
    __send__(method_name, *args)
  end

  # send in loop
  def batch_call(methods)
    methods.map { |m| send(m) }
  end

  # Conditional send
  def maybe_call(method_name)
    send(method_name) if respond_to?(method_name)
  end

  private

  def private_method
    "private"
  end
end

# 5. Complex metaprogramming combinations
class MetaprogrammingFramework
  # define_method + send
  [:get, :post, :put, :delete].each do |http_method|
    define_method(http_method) do |path, *args|
      send(:request, http_method, path, *args)
    end
  end

  # method_missing + send
  def method_missing(method_name, *args, &block)
    if method_name.to_s.end_with?('!')
      safe_method = method_name.to_s.chomp('!')
      result = send(safe_method, *args, &block)
      raise "Failed" unless result
      result
    else
      super
    end
  end

  # class_eval + define_method
  def self.create_accessors(*names)
    names.each do |name|
      class_eval do
        define_method(name) { instance_variable_get("@#{name}") }
        define_method("#{name}=") { |val| instance_variable_set("@#{name}", val) }
      end
    end
  end

  # eval + send combination
  def dynamic_call(method_expr)
    method_name = eval(method_expr)
    send(method_name)
  end

  private

  def request(method, path, *args)
    "#{method.upcase} #{path}"
  end
end

# 6. Nested and edge cases
class EdgeCases
  # Multiple method_missing (inheritance)
  def method_missing(method_name, *args, &block)
    if method_name == :special
      "special case"
    else
      super
    end
  end

  # define_method with complex block
  define_method(:complex) do |options = {}|
    result = options.fetch(:default, nil)
    if block_given?
      result = yield(result)
    end
    send(:process, result) if respond_to?(:process)
    result
  end

  # instance_eval with binding
  def eval_with_context(code)
    instance_eval(code, __FILE__, __LINE__)
  end

  # class_eval creating multiple methods
  class_eval <<-RUBY, __FILE__, __LINE__ + 1
    def meta_method_1
      "meta 1"
    end

    def meta_method_2
      "meta 2"
    end
  RUBY

  # send with splat args
  def flexible_call(method_name, **kwargs)
    send(method_name, **kwargs)
  end
end

# 7. Module metaprogramming
module DynamicModule
  # Module-level define_method
  module_function

  define_method(:module_method) do |arg|
    "Module: #{arg}"
  end

  # Module class_eval
  def self.extend_with(name)
    class_eval do
      define_method(name) { "Extended: #{name}" }
    end
  end
end

# 8. Singleton metaprogramming
class SingletonMeta
  class << self
    # Class-level define_method
    define_method(:class_dynamic) do |msg|
      "Class method: #{msg}"
    end

    # Class-level method_missing
    def method_missing(method_name, *args, &block)
      if method_name.to_s.start_with?('create_')
        type = method_name.to_s.sub('create_', '')
        "Creating #{type}"
      else
        super
      end
    end

    # Class-level send
    def call_class_method(name, *args)
      send(name, *args)
    end
  end
end

# 9. Real-world patterns
class ActiveRecordLike
  # Simulating ActiveRecord-style dynamic finders
  def self.method_missing(method_name, *args, &block)
    if method_name.to_s =~ /^find_by_(.+)$/
      attributes = $1.split('_and_')
      "Finding by: #{attributes.join(', ')}"
    elsif method_name.to_s =~ /^find_or_create_by_(.+)$/
      attributes = $1.split('_and_')
      "Finding or creating by: #{attributes.join(', ')}"
    else
      super
    end
  end

  # Defining scopes dynamically
  def self.scope(name, callable)
    define_singleton_method(name, callable)
  end

  # Mass assignment protection bypass (legacy pattern)
  def send_with_bypass(method_name, *args)
    send(method_name, *args)
  end
end

class DSLBuilder
  # DSL using instance_eval
  def self.build(&block)
    builder = new
    builder.instance_eval(&block)
    builder
  end

  # Dynamic method creation from configuration
  def self.from_config(config)
    config.each do |key, value|
      define_method(key) { value }
    end
  end

  # Delegator pattern using send
  def delegate_to(target, *methods)
    methods.each do |method|
      define_singleton_method(method) do |*args, &block|
        target.send(method, *args, &block)
      end
    end
  end
end

# 10. Security anti-patterns
class UnsafePatterns
  # Dangerous eval with user input (security risk)
  def execute_user_code(code)
    eval(code)  # DANGEROUS!
  end

  # Dangerous send with untrusted input
  def call_any_method(method_name)
    send(method_name.to_sym)  # DANGEROUS!
  end

  # class_eval with interpolation
  def self.add_method_from_input(name)
    class_eval("def #{name}; 'dynamic'; end")  # DANGEROUS!
  end
end
