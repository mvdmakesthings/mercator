"""
Tests for Ruby framework pattern detection.

Tests detection of Rails, RSpec, and ActiveRecord patterns including:
- Validations (validates, validates_presence_of, etc.)
- Associations (has_many, belongs_to, etc.)
- Callbacks (before_save, after_create, etc.)
- Controller filters (before_action, after_action, etc.)
- RSpec patterns (describe, context, let, etc.)
- Concerns (include, extend, class_methods)
- Scopes (scope, default_scope)
- Delegations (delegate, delegate_missing_to)
"""

import pytest
from code_analysis.analyzers.ruby import RubyAnalyzer
from code_analysis.analyzers.ruby_decorator_patterns import (
    RubyFrameworkPatternDetector,
    FrameworkPatternInfo,
    FrameworkPatternsResult,
)


class TestRubyFrameworkPatternDetector:
    """Test suite for Ruby framework pattern detection."""

    @pytest.fixture
    def detector(self):
        """Create a detector instance for testing."""
        code = """
        class User < ApplicationRecord
          validates :email, presence: true
          has_many :posts
          before_save :normalize_email
        end
        """
        return RubyFrameworkPatternDetector(code)

    @pytest.fixture
    def rails_patterns_code(self):
        """Load the comprehensive Rails patterns fixture."""
        with open("tests/code_samples/ruby/rails_patterns.rb", "r") as f:
            return f.read()

    @pytest.fixture
    def rails_patterns_detector(self, rails_patterns_code):
        """Create detector for Rails patterns fixture."""
        return RubyFrameworkPatternDetector(rails_patterns_code)

    @pytest.fixture
    def rails_patterns_analyzer(self, rails_patterns_code):
        """Create analyzer for Rails patterns fixture."""
        return RubyAnalyzer("/test.rb", rails_patterns_code)

    def test_detector_initialization(self, detector):
        """Test detector initializes correctly."""
        assert detector.source_code is not None
        assert len(detector.source_lines) > 0

    def test_validation_method_sets(self, detector):
        """Test validation method sets are defined correctly."""
        assert "validates" in detector.VALIDATION_METHODS
        assert "validates_presence_of" in detector.VALIDATION_METHODS
        assert "validates_uniqueness_of" in detector.VALIDATION_METHODS
        assert "validates_format_of" in detector.VALIDATION_METHODS
        assert "validates_numericality_of" in detector.VALIDATION_METHODS
        assert "validate" in detector.VALIDATION_METHODS

    def test_association_method_sets(self, detector):
        """Test association method sets are defined correctly."""
        assert "has_many" in detector.ASSOCIATION_METHODS
        assert "belongs_to" in detector.ASSOCIATION_METHODS
        assert "has_one" in detector.ASSOCIATION_METHODS
        assert "has_and_belongs_to_many" in detector.ASSOCIATION_METHODS
        assert "has_one_attached" in detector.ASSOCIATION_METHODS
        assert "has_many_attached" in detector.ASSOCIATION_METHODS

    def test_callback_method_sets(self, detector):
        """Test callback method sets are defined correctly."""
        assert "before_save" in detector.CALLBACK_METHODS
        assert "after_save" in detector.CALLBACK_METHODS
        assert "before_create" in detector.CALLBACK_METHODS
        assert "after_create" in detector.CALLBACK_METHODS
        assert "before_validation" in detector.CALLBACK_METHODS
        assert "after_commit" in detector.CALLBACK_METHODS

    def test_filter_method_sets(self, detector):
        """Test controller filter method sets are defined correctly."""
        assert "before_action" in detector.FILTER_METHODS
        assert "after_action" in detector.FILTER_METHODS
        assert "around_action" in detector.FILTER_METHODS
        assert "skip_before_action" in detector.FILTER_METHODS

    def test_rspec_method_sets(self, detector):
        """Test RSpec method sets are defined correctly."""
        assert "describe" in detector.RSPEC_METHODS
        assert "context" in detector.RSPEC_METHODS
        assert "let" in detector.RSPEC_METHODS
        assert "let!" in detector.RSPEC_METHODS
        assert "subject" in detector.RSPEC_METHODS
        assert "before" in detector.RSPEC_METHODS
        assert "after" in detector.RSPEC_METHODS

    def test_concern_method_sets(self, detector):
        """Test concern method sets are defined correctly."""
        assert "include" in detector.CONCERN_METHODS
        assert "extend" in detector.CONCERN_METHODS
        assert "class_methods" in detector.CONCERN_METHODS

    def test_scope_method_sets(self, detector):
        """Test scope method sets are defined correctly."""
        assert "scope" in detector.SCOPE_METHODS
        assert "default_scope" in detector.SCOPE_METHODS

    def test_delegation_method_sets(self, detector):
        """Test delegation method sets are defined correctly."""
        assert "delegate" in detector.DELEGATION_METHODS
        assert "delegate_missing_to" in detector.DELEGATION_METHODS

    def test_detect_validates(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of validates patterns."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        # Check that validates patterns are detected
        validates_patterns = [p for p in result.validations if p.method_name == "validates"]
        assert len(validates_patterns) > 0

        # Verify structure of detected pattern
        assert all(p.pattern_type == "validation" for p in validates_patterns)
        assert all(p.line is not None for p in validates_patterns)
        assert all(p.column is not None for p in validates_patterns)

    def test_detect_validates_presence_of(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of validates_presence_of patterns."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        presence_patterns = [p for p in result.validations if p.method_name == "validates_presence_of"]
        assert len(presence_patterns) > 0

    def test_detect_validates_format_of(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of validates_format_of patterns."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        format_patterns = [p for p in result.validations if p.method_name == "validates_format_of"]
        assert len(format_patterns) > 0

    def test_detect_has_many(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of has_many associations."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        has_many_patterns = [p for p in result.associations if p.method_name == "has_many"]
        assert len(has_many_patterns) > 0
        assert all(p.pattern_type == "association" for p in has_many_patterns)

    def test_detect_belongs_to(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of belongs_to associations."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        belongs_to_patterns = [p for p in result.associations if p.method_name == "belongs_to"]
        assert len(belongs_to_patterns) > 0

    def test_detect_has_one(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of has_one associations."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        has_one_patterns = [p for p in result.associations if p.method_name == "has_one"]
        assert len(has_one_patterns) > 0

    def test_detect_before_save(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of before_save callbacks."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        before_save_patterns = [p for p in result.callbacks if p.method_name == "before_save"]
        assert len(before_save_patterns) > 0
        assert all(p.pattern_type == "callback" for p in before_save_patterns)

    def test_detect_after_create(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of after_create callbacks."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        after_create_patterns = [p for p in result.callbacks if p.method_name == "after_create"]
        assert len(after_create_patterns) > 0

    def test_detect_before_validation(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of before_validation callbacks."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        before_validation_patterns = [p for p in result.callbacks if p.method_name == "before_validation"]
        assert len(before_validation_patterns) > 0

    def test_detect_after_commit(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of after_commit callbacks."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        after_commit_patterns = [p for p in result.callbacks if p.method_name == "after_commit"]
        assert len(after_commit_patterns) > 0

    def test_detect_before_action(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of before_action filters."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        before_action_patterns = [p for p in result.filters if p.method_name == "before_action"]
        assert len(before_action_patterns) > 0
        assert all(p.pattern_type == "filter" for p in before_action_patterns)

    def test_detect_after_action(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of after_action filters."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        after_action_patterns = [p for p in result.filters if p.method_name == "after_action"]
        assert len(after_action_patterns) > 0

    def test_detect_skip_before_action(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of skip_before_action filters."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        skip_patterns = [p for p in result.filters if p.method_name == "skip_before_action"]
        assert len(skip_patterns) > 0

    def test_detect_describe(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of RSpec describe blocks."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        describe_patterns = [p for p in result.test_helpers if p.method_name == "describe"]
        assert len(describe_patterns) > 0
        assert all(p.pattern_type == "test_helper" for p in describe_patterns)

    def test_detect_context(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of RSpec context blocks."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        context_patterns = [p for p in result.test_helpers if p.method_name == "context"]
        assert len(context_patterns) > 0

    def test_detect_let(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of RSpec let helpers."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        let_patterns = [p for p in result.test_helpers if p.method_name in ["let", "let!"]]
        assert len(let_patterns) > 0

    def test_detect_subject(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of RSpec subject."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        subject_patterns = [p for p in result.test_helpers if p.method_name == "subject"]
        assert len(subject_patterns) > 0

    def test_detect_include(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of include patterns."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        include_patterns = [p for p in result.concerns if p.method_name == "include"]
        assert len(include_patterns) > 0
        assert all(p.pattern_type == "concern" for p in include_patterns)

    def test_detect_extend(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of extend patterns."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        extend_patterns = [p for p in result.concerns if p.method_name == "extend"]
        assert len(extend_patterns) > 0

    def test_detect_scope(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of scope patterns."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        scope_patterns = [p for p in result.scopes if p.method_name == "scope"]
        assert len(scope_patterns) > 0
        assert all(p.pattern_type == "scope" for p in scope_patterns)

    def test_detect_default_scope(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of default_scope patterns."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        default_scope_patterns = [p for p in result.scopes if p.method_name == "default_scope"]
        assert len(default_scope_patterns) > 0

    def test_detect_delegate(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test detection of delegate patterns."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        delegate_patterns = [p for p in result.delegations if p.method_name == "delegate"]
        assert len(delegate_patterns) > 0
        assert all(p.pattern_type == "delegation" for p in delegate_patterns)

    def test_framework_patterns_result_summary(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test that result summary provides correct counts."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        summary = result.summary
        assert "validations" in summary
        assert "associations" in summary
        assert "callbacks" in summary
        assert "filters" in summary
        assert "total" in summary
        assert summary["total"] > 0

    def test_pattern_info_to_dict(self):
        """Test FrameworkPatternInfo serialization to dict."""
        pattern = FrameworkPatternInfo(
            pattern_type="validation",
            method_name="validates",
            arguments=[":email", "{hash}"],
            line=10,
            column=2,
            context="validates :email, presence: true"
        )

        pattern_dict = pattern.to_dict()
        assert pattern_dict["pattern_type"] == "validation"
        assert pattern_dict["method_name"] == "validates"
        assert len(pattern_dict["arguments"]) == 2
        assert pattern_dict["line"] == 10

    def test_framework_patterns_result_to_dict(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test FrameworkPatternsResult serialization to dict."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        result_dict = result.to_dict()
        assert "validations" in result_dict
        assert "associations" in result_dict
        assert "summary" in result_dict
        assert isinstance(result_dict["validations"], list)

    def test_get_pattern_statistics(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test pattern statistics generation."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        stats = RubyFrameworkPatternDetector.get_pattern_statistics(result)
        assert "total" in stats
        assert "detected_frameworks" in stats
        assert isinstance(stats["detected_frameworks"], list)

    def test_pattern_arguments_extraction(self):
        """Test that pattern arguments are extracted correctly."""
        code = """
        class User < ApplicationRecord
          validates :email, presence: true, uniqueness: true
          has_many :posts, dependent: :destroy
          before_save :normalize_email, if: :email_changed?
        end
        """
        detector = RubyFrameworkPatternDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        result = detector.detect_all_patterns(analyzer.ast)

        # Validates should have multiple arguments
        validates_pattern = next((p for p in result.validations if p.method_name == "validates"), None)
        assert validates_pattern is not None
        assert len(validates_pattern.arguments) > 0

        # has_many should have arguments
        has_many_pattern = next((p for p in result.associations if p.method_name == "has_many"), None)
        assert has_many_pattern is not None
        assert len(has_many_pattern.arguments) > 0

    def test_pattern_location_info(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test that patterns have correct location information."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        for pattern in result.all_patterns:
            assert pattern.line is not None
            assert pattern.line > 0
            assert pattern.column is not None
            assert pattern.column >= 0

    def test_pattern_context_extraction(self, rails_patterns_detector, rails_patterns_analyzer):
        """Test that patterns have context strings."""
        result = rails_patterns_detector.detect_all_patterns(rails_patterns_analyzer.ast)

        patterns_with_context = [p for p in result.all_patterns if p.context]
        assert len(patterns_with_context) > 0

    def test_empty_code_detection(self):
        """Test detection with empty code."""
        code = ""
        detector = RubyFrameworkPatternDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        result = detector.detect_all_patterns(analyzer.ast)

        assert result.total_count == 0

    def test_code_without_patterns(self):
        """Test detection with code that has no framework patterns."""
        code = """
        class SimpleClass
          def simple_method
            puts "Hello"
          end
        end
        """
        detector = RubyFrameworkPatternDetector(code)
        analyzer = RubyAnalyzer("/test.rb", code)
        result = detector.detect_all_patterns(analyzer.ast)

        assert result.total_count == 0
