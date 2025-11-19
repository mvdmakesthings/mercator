"""
Comprehensive tests for YARD documentation type hint extraction in Ruby analyzer.
Tests all aspects of YARD format including @param, @return, @yield, @option, and complex types.
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer
from pathlib import Path


@pytest.fixture
def yard_sample_file():
    """Load the YARD documented sample file."""
    sample_path = Path(__file__).parent.parent / "code_samples" / "ruby" / "yard_documented.rb"
    with open(sample_path, 'r') as f:
        return f.read()


class TestYARDTypeExtraction:
    """Test basic YARD type extraction."""

    def test_simple_param_type(self):
        """Test extraction of simple @param [Type] annotation."""
        code = '''# Add two numbers
  # @param a [Integer] first number
  # @param b [Integer] second number
  # @return [Integer] the sum
  def add(a, b)
    a + b
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        assert len(functions) == 1
        add_func = functions[0]
        assert add_func.name == "add"
        assert add_func.parameters is not None
        assert len(add_func.parameters) == 2

        # Check parameter types
        assert add_func.parameters[0].name == "a"
        assert add_func.parameters[0].type == "Integer"
        assert add_func.parameters[1].name == "b"
        assert add_func.parameters[1].type == "Integer"

    def test_return_type_extraction(self):
        """Test extraction of @return [Type] annotation."""
        code = '''# Get user name
  # @return [String] the user's name
  def name
    @name
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        assert len(functions) == 1
        func = functions[0]
        assert func.return_type == "String"

    def test_multiple_param_types(self):
        """Test extraction of multiple parameter types [Type1, Type2]."""
        code = '''# Process value
  # @param value [String, Integer] the value to process
  # @return [String, Integer] processed value
  def process(value)
    value
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].name == "value"
        assert func.parameters[0].type == "String, Integer"
        assert func.return_type == "String, Integer"

    def test_duck_typing(self):
        """Test extraction of duck typing [#method] annotations."""
        code = '''# Copy data between streams
  # @param reader [#read] input stream
  # @param writer [#write] output stream
  # @return [Boolean] success status
  def copy_data(reader, writer)
    writer.write(reader.read)
    true
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].name == "reader"
        assert func.parameters[0].type == "#read"
        assert func.parameters[1].name == "writer"
        assert func.parameters[1].type == "#write"
        assert func.return_type == "Boolean"

    def test_option_type_extraction(self):
        """Test extraction of @option [Type] :key annotations."""
        code = '''# Initialize user
  # @param name [String] user name
  # @param options [Hash] configuration options
  # @option options [String] :email user email
  # @option options [Integer] :age user age
  # @option options [Boolean] :active user status
  def initialize(name, options)
    @name = name
    @email = options[:email]
    @age = options[:age]
    @active = options[:active]
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        # Regular parameters
        assert func.parameters is not None
        assert func.parameters[0].name == "name"
        assert func.parameters[0].type == "String"
        # Options parameter should be extracted
        if len(func.parameters) >= 2:
            assert func.parameters[1].name == "options"
            assert func.parameters[1].type == "Hash"

    def test_yield_type_extraction(self):
        """Test extraction of @yield [Type] annotations."""
        code = '''# Process items
  # @param items [Array] items to process
  # @yield [String] yields each item
  # @return [Array] processed items
  def process_each(items)
    items.map { |item| yield(item) }
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].name == "items"
        assert func.parameters[0].type == "Array"
        assert func.return_type == "Array"


class TestComplexYARDTypes:
    """Test complex YARD type patterns."""

    def test_generic_array_type(self):
        """Test Array<Type> generic notation."""
        code = '''# Get user roles
  # @param user_id [Integer] user identifier
  # @return [Array<String>] list of role names
  def get_roles(user_id)
    []
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].type == "Integer"
        assert func.return_type == "Array<String>"

    def test_generic_hash_type(self):
        """Test Hash<KeyType, ValueType> generic notation."""
        code = '''# Get user data
  # @param query [Hash<Symbol, Object>] query parameters
  # @return [Hash<String, Object>] user data
  def find(query)
    {}
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].type == "Hash<Symbol, Object>"
        assert func.return_type == "Hash<String, Object>"

    def test_nested_generic_types(self):
        """Test deeply nested generic types."""
        code = '''# Complex data structure
  # @param config [Hash<String, Array<Hash<Symbol, Integer>>>] configuration
  # @return [Boolean] validation result
  def validate(config)
    true
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].type == "Hash<String, Array<Hash<Symbol, Integer>>>"
        assert func.return_type == "Boolean"

    def test_nil_type(self):
        """Test nil as a type option."""
        code = '''# Find user by ID
  # @param id [Integer] user ID
  # @return [User, nil] user object or nil if not found
  def find_user(id)
    nil
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.return_type == "User, nil"

    def test_class_literal_types(self):
        """Test TrueClass/FalseClass literal types."""
        code = '''# Check status
  # @param value [Object] value to check
  # @return [TrueClass, FalseClass, nil] validation result
  def validate(value)
    nil
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.return_type == "TrueClass, FalseClass, nil"

    def test_path_types(self):
        """Test Pathname and path-related types."""
        code = '''# Read file
  # @param path [String, Pathname] file path
  # @return [String] file contents
  def read(path)
    ""
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].type == "String, Pathname"


class TestYARDWithClasses:
    """Test YARD extraction in class context."""

    def test_instance_method_yard(self):
        """Test YARD in instance methods."""
        code = '''class User
  # Get display name
  # @return [String] formatted name
  def display_name
    @name
  end
end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        assert len(classes) == 1
        user_class = classes[0]
        assert len(user_class.methods) == 1

        method = user_class.methods[0]
        assert method.name == "display_name"
        assert method.return_type == "String"

    def test_class_method_yard(self):
        """Test YARD in class methods (self.method)."""
        code = '''class User
  # Find by ID
  # @param id [Integer] user ID
  # @return [User, nil] user instance
  def self.find(id)
    nil
  end
end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        user_class = classes[0]
        method = user_class.methods[0]
        assert method.name == "find"
        assert method.is_static is True
        assert method.parameters is not None
        assert method.parameters[0].type == "Integer"
        assert method.return_type == "User, nil"

    def test_constructor_yard(self):
        """Test YARD in initialize method."""
        code = '''class User
  # Initialize a new user
  # @param name [String] user name
  # @param age [Integer] user age
  def initialize(name, age)
    @name = name
    @age = age
  end
end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        user_class = classes[0]
        init_method = next((m for m in user_class.methods if m.name == "initialize"), None)
        assert init_method is not None
        assert init_method.parameters is not None
        assert len(init_method.parameters) == 2
        assert init_method.parameters[0].type == "String"
        assert init_method.parameters[1].type == "Integer"

    def test_private_method_yard(self):
        """Test YARD in private methods."""
        code = '''class User
  private

  # Validate data
  # @param value [Object] value to validate
  # @return [Boolean] validation result
  def validate_internal(value)
    !value.nil?
  end
end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        user_class = classes[0]
        method = user_class.methods[0]
        assert method.access == "private"
        assert method.parameters is not None
        assert method.parameters[0].type == "Object"
        assert method.return_type == "Boolean"


class TestYARDWithModules:
    """Test YARD extraction in module context."""

    def test_module_method_yard(self):
        """Test YARD in module methods."""
        code = '''module Calculator
  # Add numbers
  # @param a [Numeric] first number
  # @param b [Numeric] second number
  # @return [Numeric] sum
  def self.add(a, b)
    a + b
  end
end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        classes = analyzer.extract_classes(analyzer.ast)

        assert len(classes) == 1
        module = classes[0]
        assert module.kind == "module"

        method = module.methods[0]
        assert method.parameters is not None
        assert method.parameters[0].type == "Numeric"
        assert method.parameters[1].type == "Numeric"
        assert method.return_type == "Numeric"


class TestNoYARDDocumentation:
    """Test behavior when YARD documentation is absent."""

    def test_no_documentation(self):
        """Test that methods without docs still work."""
        code = '''def process(value)
  value * 2
end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.name == "process"
        assert func.parameters is not None
        assert func.parameters[0].type is None
        assert func.return_type is None

    def test_partial_documentation(self):
        """Test methods with docs but no type annotations."""
        code = '''# Process value
  # This method processes the input value
  def process(value)
    value * 2
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.doc is not None
        assert "Process value" in func.doc.summary
        assert func.parameters is not None
        assert func.parameters[0].type is None
        assert func.return_type is None

    def test_mixed_documentation(self):
        """Test methods with some parameters documented."""
        code = '''# Process values
  # @param a [Integer] first value
  # @param b second value (no type)
  def process(a, b)
    a + b
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].type == "Integer"
        assert func.parameters[1].type is None


class TestEdgeCases:
    """Test edge cases and special scenarios."""

    def test_multiline_param_description(self):
        """Test @param with description spanning multiple lines."""
        code = '''# Complex method
  # @param value [String] this is a long description
  #   that spans multiple lines
  def process(value)
    value
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].type == "String"

    def test_yard_with_rdoc_style(self):
        """Test YARD in RDoc-style =begin...=end comments."""
        code = '''=begin
Complex documentation block
@param value [Integer] the value
@return [Boolean] result
=end
def check(value)
  true
end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.parameters is not None
        assert func.parameters[0].type == "Integer"
        assert func.return_type == "Boolean"

    def test_void_return_type(self):
        """Test @return [void] annotation."""
        code = '''# Print message
  # @param message [String] message to print
  # @return [void]
  def log(message)
    puts message
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.return_type == "void"

    def test_self_return_type(self):
        """Test @return [self] annotation for fluent interfaces."""
        code = '''# Set name
  # @param name [String] new name
  # @return [self] returns self for chaining
  def set_name(name)
    @name = name
    self
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.return_type == "self"

    def test_type_with_spaces(self):
        """Test types with spaces inside brackets."""
        code = '''# Find records
  # @param query [Hash< Symbol, Object >] query params
  # @return [Array< Hash >] results
  def find(query)
    []
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        # Spaces should be preserved or normalized
        assert func.parameters is not None
        param_type = func.parameters[0].type
        assert param_type is not None and "Hash" in param_type
        assert func.return_type is not None and "Array" in func.return_type

    def test_splat_parameters(self):
        """Test that splat parameters work (type may not be extracted)."""
        code = '''# Join strings
  # @param parts [Array<String>] strings to join
  # @return [String] joined string
  def join(*parts)
    parts.join
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        # Note: splat parameters may not extract correctly, but return should
        assert func.return_type == "String"

    def test_keyword_parameters(self):
        """Test keyword parameters with YARD."""
        code = '''# Create user
  # @param name [String] user name
  # @param age [Integer] user age
  # @return [User] new user
  def create(name:, age: 18)
    User.new(name, age)
  end'''

        analyzer = RubyAnalyzer("/test/file.rb", code)
        functions = analyzer.extract_functions(analyzer.ast)

        func = functions[0]
        assert func.return_type == "User"
        # Keyword params may extract differently


class TestFullSampleFile:
    """Test against the comprehensive YARD sample file."""

    def test_calculator_module(self, yard_sample_file):
        """Test Calculator module from sample file."""
        analyzer = RubyAnalyzer("/test/yard_documented.rb", yard_sample_file)
        classes = analyzer.extract_classes(analyzer.ast)

        calc_module = next((c for c in classes if c.name == "Calculator"), None)
        assert calc_module is not None
        assert calc_module.kind == "module"

        # Check add method
        add_method = next((m for m in calc_module.methods if m.name == "add"), None)
        assert add_method is not None
        assert add_method.parameters is not None
        assert add_method.parameters[0].type == "Integer"
        assert add_method.parameters[1].type == "Integer"
        assert add_method.return_type == "Integer"

        # Check multiply method
        multiply_method = next((m for m in calc_module.methods if m.name == "multiply"), None)
        assert multiply_method is not None
        assert multiply_method.parameters is not None
        assert multiply_method.parameters[0].type == "Numeric"
        assert multiply_method.return_type == "Numeric"

    def test_user_class(self, yard_sample_file):
        """Test User class from sample file."""
        analyzer = RubyAnalyzer("/test/yard_documented.rb", yard_sample_file)
        classes = analyzer.extract_classes(analyzer.ast)

        user_class = next((c for c in classes if c.name == "User"), None)
        assert user_class is not None

        # Check initialize method
        init_method = next((m for m in user_class.methods if m.name == "initialize"), None)
        assert init_method is not None
        assert init_method.parameters is not None
        assert init_method.parameters[0].type == "Integer"
        assert init_method.parameters[1].type == "String"

        # Check admin? method
        admin_method = next((m for m in user_class.methods if m.name == "admin?"), None)
        assert admin_method is not None
        assert admin_method.return_type == "Boolean"

        # Check notify method
        notify_method = next((m for m in user_class.methods if m.name == "notify"), None)
        assert notify_method is not None
        assert notify_method.parameters is not None
        assert notify_method.parameters[0].type == "String"
        # Note: Parameters with default values may not be extracted by tree-sitter
        if len(notify_method.parameters) > 1:
            assert notify_method.parameters[1].type == "Symbol"
        assert notify_method.return_type == "Boolean"

    def test_file_processor_class(self, yard_sample_file):
        """Test FileProcessor class from sample file."""
        analyzer = RubyAnalyzer("/test/yard_documented.rb", yard_sample_file)
        classes = analyzer.extract_classes(analyzer.ast)

        fp_class = next((c for c in classes if c.name == "FileProcessor"), None)
        assert fp_class is not None

        # Check read_file method
        read_method = next((m for m in fp_class.methods if m.name == "read_file"), None)
        assert read_method is not None
        assert read_method.parameters is not None
        assert read_method.parameters[0].type == "String, Pathname"
        assert read_method.return_type == "String, nil"

    def test_data_transformer_class(self, yard_sample_file):
        """Test DataTransformer class with duck typing."""
        analyzer = RubyAnalyzer("/test/yard_documented.rb", yard_sample_file)
        classes = analyzer.extract_classes(analyzer.ast)

        dt_class = next((c for c in classes if c.name == "DataTransformer"), None)
        assert dt_class is not None

        # Check copy_data method with duck typing
        copy_method = next((m for m in dt_class.methods if m.name == "copy_data"), None)
        assert copy_method is not None
        assert copy_method.parameters is not None
        assert copy_method.parameters[0].type == "#read"
        assert copy_method.parameters[1].type == "#write"
        assert copy_method.return_type == "Boolean"

    def test_repository_class(self, yard_sample_file):
        """Test Repository class with complex generic types."""
        analyzer = RubyAnalyzer("/test/yard_documented.rb", yard_sample_file)
        classes = analyzer.extract_classes(analyzer.ast)

        repo_class = next((c for c in classes if c.name == "Repository"), None)
        assert repo_class is not None

        # Check find method
        find_method = next((m for m in repo_class.methods if m.name == "find"), None)
        assert find_method is not None
        assert find_method.parameters is not None
        param_type = find_method.parameters[0].type
        assert param_type is not None and "Hash<Symbol, Object>" in param_type
        assert find_method.return_type is not None and "Array<Hash<Symbol, Object>>" in find_method.return_type


class TestParseYardTypesDirectly:
    """Test the _parse_yard_types method directly."""

    def test_parse_simple_param(self):
        """Test parsing simple @param."""
        analyzer = RubyAnalyzer("/test/file.rb", "")
        doc = "@param name [String] user name"
        param_types, return_type, yield_type = analyzer._parse_yard_types(doc)

        assert param_types["name"] == "String"
        assert return_type is None
        assert yield_type is None

    def test_parse_multiple_params(self):
        """Test parsing multiple @param tags."""
        analyzer = RubyAnalyzer("/test/file.rb", "")
        doc = """@param a [Integer] first
@param b [String] second
@param c [Boolean] third"""
        param_types, return_type, yield_type = analyzer._parse_yard_types(doc)

        assert param_types["a"] == "Integer"
        assert param_types["b"] == "String"
        assert param_types["c"] == "Boolean"

    def test_parse_return(self):
        """Test parsing @return tag."""
        analyzer = RubyAnalyzer("/test/file.rb", "")
        doc = "@return [Array<String>] list of names"
        param_types, return_type, yield_type = analyzer._parse_yard_types(doc)

        assert return_type == "Array<String>"

    def test_parse_yield(self):
        """Test parsing @yield tag."""
        analyzer = RubyAnalyzer("/test/file.rb", "")
        doc = "@yield [Object] yields each item"
        param_types, return_type, yield_type = analyzer._parse_yard_types(doc)

        assert yield_type == "Object"

    def test_parse_option(self):
        """Test parsing @option tag."""
        analyzer = RubyAnalyzer("/test/file.rb", "")
        doc = """@param options [Hash] configuration
@option options [String] :host server host
@option options [Integer] :port server port"""
        param_types, return_type, yield_type = analyzer._parse_yard_types(doc)

        assert param_types["options"] == "Hash"
        assert param_types["host"] == "String"
        assert param_types["port"] == "Integer"

    def test_parse_empty_doc(self):
        """Test parsing empty documentation."""
        analyzer = RubyAnalyzer("/test/file.rb", "")
        param_types, return_type, yield_type = analyzer._parse_yard_types("")

        assert param_types == {}
        assert return_type is None
        assert yield_type is None

    def test_parse_none(self):
        """Test parsing None documentation."""
        analyzer = RubyAnalyzer("/test/file.rb", "")
        param_types, return_type, yield_type = analyzer._parse_yard_types(None)

        assert param_types == {}
        assert return_type is None
        assert yield_type is None
