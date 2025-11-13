# Test file for Ruby dependency extraction
# Contains various patterns of require, require_relative, gem, include, and extend

# Standard library requires (single quotes)
require 'json'
require 'yaml'
require 'set'

# Standard library requires (double quotes)
require "fileutils"
require "tempfile"
require "pathname"

# Gem requires
require 'rails'
require 'sinatra'
require 'active_record'

# Require relative (local files)
require_relative './utils/helper'
require_relative '../config/database'
require_relative 'models/user'

# Mixed relative paths
require_relative './lib/parser'
require_relative '../../../shared/logger'

# Gems with version constraints (in Gemfile context, but we track the calls)
gem 'rails', '~> 7.0'
gem 'pg', '>= 1.0', '< 2.0'
gem 'puma', '~> 6.0'

# Module mixins - include
module Walkable
  def walk
    puts "Walking"
  end
end

module Flyable
  def fly
    puts "Flying"
  end
end

class Bird
  include Walkable
  include Flyable

  def chirp
    puts "Chirp"
  end
end

# Module mixins - extend
module ClassMethods
  def create_instance
    new
  end
end

class Document
  extend ClassMethods

  def save
    puts "Saving"
  end
end

# Namespaced modules
module Animals
  module Behaviors
    module Swimming
      def swim
        puts "Swimming"
      end
    end
  end
end

class Fish
  include Animals::Behaviors::Swimming
end

# Mixed includes and extends
module Comparable
  def <=>(other)
    # comparison logic
  end
end

module Enumerable
  def each
    # iteration logic
  end
end

class CustomCollection
  include Enumerable
  extend Comparable
end

# Requires with complex module paths
require 'active_support/core_ext/string'
require 'action_controller/metal/strong_parameters'
require 'mongoid/document'

# Multiple requires on different lines
require 'net/http'
require 'uri'
require 'openssl'

# Conditional requires (still tracked)
if ENV['DEVELOPMENT']
  require 'pry'
  require 'byebug'
end

require 'dotenv' if File.exist?('.env')

# Requires in methods (less common but valid)
def load_config
  require 'config/settings'
end

# Class with multiple mixins
module Logging
  def log(message)
    puts "[LOG] #{message}"
  end
end

module Validation
  def validate!
    raise "Invalid" unless valid?
  end
end

module Serialization
  def to_json
    # JSON conversion
  end
end

class ApplicationController
  include Logging
  include Validation
  include Serialization
  extend ClassMethods
end

# Require with trailing comment
require 'rails/all' # Load all Rails components
require 'bundler/setup' # Setup Bundler environment

# Module that extends another module
module Helpers
  extend ActiveSupport::Concern
end

# Empty require (edge case - should be ignored or handled)
# require

# Multiple gems on separate lines
gem 'rspec'
gem 'factory_bot'
gem 'faker'
gem 'capybara'

# Include/extend in module definition
module UserModule
  include ActiveModel::Model
  extend ActiveModel::Naming
end

# Nested class with includes
class Outer
  class Inner
    include Comparable

    def <=>(_other)
      0
    end
  end
end

# Require with special characters in path
require 'some-gem'
require 'another_gem'
require 'yet.another.gem'

# Include/extend with constants
class Configuration
  extend Forwardable
  include Singleton
end
