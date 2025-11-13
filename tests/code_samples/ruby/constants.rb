# Test fixture for Ruby constant extraction

# Simple module with constants
module Configuration
  # Application version
  VERSION = "1.0.0"

  # Application name
  APP_NAME = "MercatorApp"

  # Max retries
  MAX_RETRIES = 3

  # Debug flag
  DEBUG = true

  # Timeout in seconds
  TIMEOUT = 30.5

  # Nil constant
  DEFAULT_VALUE = nil
end

# Class with various constant types
class ApiClient
  # Base URL for the API
  BASE_URL = "https://api.example.com"

  # Default port
  PORT = 8080

  # Supported HTTP methods
  HTTP_METHODS = ["GET", "POST", "PUT", "DELETE"]

  # Default headers
  DEFAULT_HEADERS = {
    "Content-Type" => "application/json",
    "Accept" => "application/json"
  }

  # Rate limit constants
  RATE_LIMIT = 100
  RATE_LIMIT_WINDOW = 60

  # Feature flags
  ENABLE_CACHING = true
  ENABLE_RETRY = false

  def initialize
    @url = BASE_URL
  end

  def fetch(endpoint)
    # Implementation
  end
end

# Class with nested module constants
class Database
  # Main configuration
  CONFIG = {
    host: "localhost",
    port: 5432,
    database: "myapp"
  }

  # Connection pool size
  POOL_SIZE = 10

  # Timeout configurations
  CONNECTION_TIMEOUT = 30
  QUERY_TIMEOUT = 60

  module Errors
    # Error codes
    CONNECTION_ERROR = 1001
    QUERY_ERROR = 1002
    TIMEOUT_ERROR = 1003

    # Error messages
    ERROR_MESSAGES = {
      CONNECTION_ERROR => "Failed to connect to database",
      QUERY_ERROR => "Query execution failed",
      TIMEOUT_ERROR => "Operation timed out"
    }
  end
end

# Module with namespaced constants
module MyApp
  module Config
    # Environment
    ENVIRONMENT = "production"

    # Log level
    LOG_LEVEL = "info"

    # Feature flags array
    FEATURES = [:feature_a, :feature_b, :feature_c]
  end
end

# Class with string constants
class Messages
  # Success messages
  SUCCESS = "Operation completed successfully"
  CREATED = "Resource created"
  UPDATED = "Resource updated"
  DELETED = "Resource deleted"

  # Error messages
  NOT_FOUND = "Resource not found"
  UNAUTHORIZED = "Unauthorized access"
  FORBIDDEN = "Access forbidden"

  # Multi-line string constant
  HELP_TEXT = <<-TEXT
    Welcome to the application!
    For help, contact support.
  TEXT
end

# Class with mathematical constants
class MathConstants
  PI = 3.14159265359
  E = 2.71828182846
  GOLDEN_RATIO = 1.61803398875
  SQRT_2 = 1.41421356237
end

# Class with boolean constants
class FeatureFlags
  ENABLE_NEW_UI = true
  ENABLE_BETA_FEATURES = false
  ALLOW_GUEST_ACCESS = false
  REQUIRE_TWO_FACTOR = true
end

# Class with nil and special constants
class Defaults
  DEFAULT_USER = nil
  DEFAULT_TIMEOUT = nil
  EMPTY_ARRAY = []
  EMPTY_HASH = {}
end

# Class with symbol constants
class EventTypes
  CREATE = :create
  UPDATE = :update
  DELETE = :delete
  SYNC = :sync
end

# Private constants class
class SecretConfiguration
  # Public constant
  PUBLIC_KEY = "public_key_value"

  private

  # Private constant (Ruby doesn't actually support private constants,
  # but we track access modifiers)
  PRIVATE_KEY = "private_key_value"
  SECRET_TOKEN = "secret_token_value"
end

# Class with regex constants
class ValidationPatterns
  EMAIL_REGEX = /\A[\w+\-.]+@[a-z\d\-]+(\.[a-z\d\-]+)*\.[a-z]+\z/i
  URL_REGEX = /\Ahttps?:\/\/.+\z/
  PHONE_REGEX = /\A\d{3}-\d{3}-\d{4}\z/
end

# Module with mixed content
module ApplicationSettings
  # Version information
  VERSION_MAJOR = 1
  VERSION_MINOR = 0
  VERSION_PATCH = 0
  VERSION_STRING = "#{VERSION_MAJOR}.#{VERSION_MINOR}.#{VERSION_PATCH}"

  # Build information
  BUILD_NUMBER = 12345
  BUILD_DATE = "2024-01-01"

  def self.version
    VERSION_STRING
  end

  class << self
    def build_info
      "Build #{BUILD_NUMBER} from #{BUILD_DATE}"
    end
  end
end

# Constant with scope resolution
class ScopedConstants
  Database::POOL_SIZE
  Configuration::VERSION
  MyApp::Config::ENVIRONMENT
end
