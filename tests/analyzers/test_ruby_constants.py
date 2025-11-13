"""
Tests for Ruby constant extraction.

Tests cover various constant types including strings, integers, floats,
booleans, arrays, hashes, symbols, and nested constants.
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.models import ClassInfo, ConstantInfo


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
