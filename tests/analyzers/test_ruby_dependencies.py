"""
Comprehensive tests for Ruby dependency extraction.

Tests cover:
- require statements (single and double quotes)
- require_relative statements (various paths)
- gem declarations
- include statements (module mixins)
- extend statements (module extensions)
- Namespaced modules
- Edge cases and complex scenarios
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.language_extractors.dependency_ruby import RubyDependencyExtractor


class TestRubyDependencyExtractor:
    """Test the RubyDependencyExtractor class directly."""

    def test_simple_require_single_quotes(self):
        """Test extraction of require with single quotes."""
        code = "require 'json'"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "json"
        assert deps[0].type == "require"

    def test_simple_require_double_quotes(self):
        """Test extraction of require with double quotes."""
        code = 'require "yaml"'
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "yaml"
        assert deps[0].type == "require"

    def test_multiple_requires(self):
        """Test extraction of multiple require statements."""
        code = """
require 'json'
require 'yaml'
require 'set'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "json" in dep_names
        assert "yaml" in dep_names
        assert "set" in dep_names

    def test_require_relative_simple(self):
        """Test extraction of require_relative with simple path."""
        code = "require_relative './helper'"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "./helper"
        assert deps[0].type == "require_relative"

    def test_require_relative_parent_directory(self):
        """Test extraction of require_relative with parent directory."""
        code = "require_relative '../config/database'"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "../config/database"
        assert deps[0].type == "require_relative"

    def test_require_relative_multiple(self):
        """Test extraction of multiple require_relative statements."""
        code = """
require_relative './utils/helper'
require_relative '../config/database'
require_relative 'models/user'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "./utils/helper" in dep_names
        assert "../config/database" in dep_names
        assert "models/user" in dep_names

    def test_gem_declaration(self):
        """Test extraction of gem declaration."""
        code = "gem 'rails', '~> 7.0'"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "rails"
        assert deps[0].type == "gem"

    def test_multiple_gems(self):
        """Test extraction of multiple gem declarations."""
        code = """
gem 'rails'
gem 'pg'
gem 'puma'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "rails" in dep_names
        assert "pg" in dep_names
        assert "puma" in dep_names

    def test_include_module(self):
        """Test extraction of include statement."""
        code = """
module Walkable
end

class Bird
  include Walkable
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "Walkable"
        assert deps[0].type == "mixin"

    def test_extend_module(self):
        """Test extraction of extend statement."""
        code = """
module ClassMethods
end

class Document
  extend ClassMethods
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "ClassMethods"
        assert deps[0].type == "mixin"

    def test_multiple_includes(self):
        """Test extraction of multiple include statements."""
        code = """
class Bird
  include Walkable
  include Flyable
  include Singable
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "Walkable" in dep_names
        assert "Flyable" in dep_names
        assert "Singable" in dep_names

    def test_namespaced_module_include(self):
        """Test extraction of namespaced module include."""
        code = """
class Fish
  include Animals::Behaviors::Swimming
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "Animals::Behaviors::Swimming"
        assert deps[0].type == "mixin"

    def test_mixed_include_and_extend(self):
        """Test extraction of mixed include and extend statements."""
        code = """
class CustomCollection
  include Enumerable
  extend Comparable
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 2
        dep_names = [d.name for d in deps]
        assert "Enumerable" in dep_names
        assert "Comparable" in dep_names
        # Both should be type "mixin"
        assert all(d.type == "mixin" for d in deps)

    def test_require_with_slashes(self):
        """Test extraction of require with namespaced paths."""
        code = """
require 'active_support/core_ext/string'
require 'action_controller/metal/strong_parameters'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 2
        dep_names = [d.name for d in deps]
        assert "active_support/core_ext/string" in dep_names
        assert "action_controller/metal/strong_parameters" in dep_names

    def test_conditional_require(self):
        """Test extraction of require inside conditional."""
        code = """
if ENV['DEVELOPMENT']
  require 'pry'
  require 'byebug'
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 2
        dep_names = [d.name for d in deps]
        assert "pry" in dep_names
        assert "byebug" in dep_names

    def test_require_in_method(self):
        """Test extraction of require inside method definition."""
        code = """
def load_config
  require 'config/settings'
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "config/settings"

    def test_require_with_special_characters(self):
        """Test extraction of require with hyphens and dots."""
        code = """
require 'some-gem'
require 'another_gem'
require 'yet.another.gem'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "some-gem" in dep_names
        assert "another_gem" in dep_names
        assert "yet.another.gem" in dep_names

    def test_empty_code(self):
        """Test extraction from empty code."""
        code = ""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 0

    def test_no_dependencies(self):
        """Test extraction from code with no dependencies."""
        code = """
class Person
  def initialize(name)
    @name = name
  end
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 0

    def test_comprehensive_dependencies(self):
        """Test extraction from code with all dependency types."""
        code = """
require 'json'
require_relative './helper'
gem 'rails'

class ApplicationController
  include Logging
  extend ClassMethods
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 5

        # Check each dependency type
        dep_dict = {d.name: d.type for d in deps}
        assert dep_dict["json"] == "require"
        assert dep_dict["./helper"] == "require_relative"
        assert dep_dict["rails"] == "gem"
        assert dep_dict["Logging"] == "mixin"
        assert dep_dict["ClassMethods"] == "mixin"


class TestRubyAnalyzerDependencies:
    """Test dependency extraction through RubyAnalyzer interface."""

    def test_analyzer_extract_dependencies(self):
        """Test extract_dependencies method on RubyAnalyzer."""
        code = """
require 'json'
require 'yaml'
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        assert len(deps) == 2
        assert "json" in deps
        assert "yaml" in deps

    def test_analyzer_extract_require_relative(self):
        """Test analyzer extracts require_relative."""
        code = """
require_relative './models/user'
require_relative '../config/database'
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        assert len(deps) == 2
        assert "./models/user" in deps
        assert "../config/database" in deps

    def test_analyzer_extract_gems(self):
        """Test analyzer extracts gem declarations."""
        code = """
gem 'rails'
gem 'pg'
gem 'puma'
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        assert len(deps) == 3
        assert "rails" in deps
        assert "pg" in deps
        assert "puma" in deps

    def test_analyzer_extract_mixins(self):
        """Test analyzer extracts include and extend."""
        code = """
class ApplicationController
  include Logging
  extend Validation
end
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        assert len(deps) == 2
        assert "Logging" in deps
        assert "Validation" in deps

    def test_analyzer_full_analysis_includes_dependencies(self):
        """Test that full analyze() includes dependencies."""
        code = """
require 'json'

class Person
  include Comparable

  def initialize(name)
    @name = name
  end
end
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        result = analyzer.analyze()

        # Check dependencies are extracted
        assert result.dependencies is not None
        assert len(result.dependencies) >= 2
        assert "json" in result.dependencies
        assert "Comparable" in result.dependencies

    def test_analyzer_complex_file(self):
        """Test analyzer on complex file with many dependency types."""
        code = """
# Standard library
require 'json'
require 'yaml'

# Gems
gem 'rails', '~> 7.0'
gem 'pg'

# Local files
require_relative './config/application'
require_relative '../lib/utils'

# Mixins
module Loggable
  def log(msg)
    puts msg
  end
end

class ApplicationController
  include Loggable
  include ActionController::Base
  extend ActiveSupport::Concern

  def index
    log "Index action"
  end
end
"""
        analyzer = RubyAnalyzer("/test/file.rb", code)
        deps = analyzer.extract_dependencies()

        # Should extract all dependencies
        assert len(deps) >= 8

        # Check specific dependencies
        assert "json" in deps
        assert "yaml" in deps
        assert "rails" in deps
        assert "pg" in deps
        assert "./config/application" in deps
        assert "../lib/utils" in deps
        assert "Loggable" in deps
        assert "ActionController::Base" in deps
        assert "ActiveSupport::Concern" in deps


class TestRubyDependencyEdgeCases:
    """Test edge cases and error handling."""

    def test_malformed_require(self):
        """Test handling of malformed require statement."""
        code = "require"  # Missing argument
        extractor = RubyDependencyExtractor(code)
        # Should not crash
        deps = extractor.extract()
        assert isinstance(deps, list)

    def test_require_with_comment(self):
        """Test require with trailing comment."""
        code = "require 'rails' # Load Rails framework"
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "rails"

    def test_nested_class_with_includes(self):
        """Test include in nested class."""
        code = """
class Outer
  class Inner
    include Comparable
  end
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 1
        assert deps[0].name == "Comparable"

    def test_module_with_includes(self):
        """Test include inside module definition."""
        code = """
module UserModule
  include ActiveModel::Model
  extend ActiveModel::Naming
end
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 2
        dep_names = [d.name for d in deps]
        assert "ActiveModel::Model" in dep_names
        assert "ActiveModel::Naming" in dep_names

    def test_multiple_gems_same_line(self):
        """Test that each gem on its own line is extracted."""
        code = """
gem 'rspec'
gem 'factory_bot'
gem 'faker'
"""
        extractor = RubyDependencyExtractor(code)
        deps = extractor.extract()

        assert len(deps) == 3
        dep_names = [d.name for d in deps]
        assert "rspec" in dep_names
        assert "factory_bot" in dep_names
        assert "faker" in dep_names


class TestRubyDependencyFromFixture:
    """Test dependency extraction from comprehensive fixture file."""

    def test_fixture_file_extraction(self):
        """Test extraction from the comprehensive dependencies.rb fixture."""
        fixture_path = "/Users/michael.vandyke@fidelitylife.com/Dev/mercator/tests/code_samples/ruby/dependencies.rb"

        try:
            with open(fixture_path, 'r', encoding='utf-8') as f:
                code = f.read()
        except FileNotFoundError:
            pytest.skip("Fixture file not found - test will be skipped")

        analyzer = RubyAnalyzer(fixture_path, code)
        deps = analyzer.extract_dependencies()

        # The fixture should have many dependencies
        assert len(deps) > 20

        # Check for specific expected dependencies
        expected_deps = [
            'json', 'yaml', 'set',  # Standard library
            'rails', 'sinatra', 'active_record',  # Gems
            './utils/helper', '../config/database',  # Require relative
            'Walkable', 'Flyable', 'ClassMethods',  # Mixins
            'Animals::Behaviors::Swimming',  # Namespaced mixin
        ]

        for expected_dep in expected_deps:
            assert expected_dep in deps, f"Expected dependency '{expected_dep}' not found"
