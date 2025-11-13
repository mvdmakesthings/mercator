"""
Unit tests for custom exception hierarchy.
"""

import pytest

from code_analysis.exceptions import (
    AnalysisError,
    AnalyzerError,
    ConfigurationError,
    ExtractorError,
    FileAnalysisError,
    ParseError,
)


class TestExceptionHierarchy:
    """Test the exception inheritance hierarchy."""

    def test_all_exceptions_inherit_from_analysis_error(self):
        """All custom exceptions should inherit from AnalysisError."""
        assert issubclass(AnalyzerError, AnalysisError)
        assert issubclass(ExtractorError, AnalysisError)
        assert issubclass(ConfigurationError, AnalysisError)
        assert issubclass(FileAnalysisError, AnalysisError)
        assert issubclass(ParseError, AnalysisError)

    def test_parse_error_inherits_from_analyzer_error(self):
        """ParseError should inherit from AnalyzerError."""
        assert issubclass(ParseError, AnalyzerError)
        assert issubclass(ParseError, AnalysisError)

    def test_all_exceptions_inherit_from_exception(self):
        """All custom exceptions should inherit from built-in Exception."""
        assert issubclass(AnalysisError, Exception)
        assert issubclass(AnalyzerError, Exception)
        assert issubclass(ExtractorError, Exception)
        assert issubclass(ConfigurationError, Exception)
        assert issubclass(FileAnalysisError, Exception)
        assert issubclass(ParseError, Exception)


class TestExceptionCatching:
    """Test that exceptions can be caught by their base classes."""

    def test_catch_analyzer_error_with_base_class(self):
        """AnalyzerError can be caught as AnalysisError."""
        with pytest.raises(AnalysisError):
            raise AnalyzerError("Test analyzer error")

    def test_catch_parse_error_with_analyzer_error(self):
        """ParseError can be caught as AnalyzerError."""
        with pytest.raises(AnalyzerError):
            raise ParseError("Test parse error")

    def test_catch_parse_error_with_base_class(self):
        """ParseError can be caught as AnalysisError."""
        with pytest.raises(AnalysisError):
            raise ParseError("Test parse error")

    def test_catch_extractor_error_with_base_class(self):
        """ExtractorError can be caught as AnalysisError."""
        with pytest.raises(AnalysisError):
            raise ExtractorError("Test extractor error")

    def test_catch_configuration_error_with_base_class(self):
        """ConfigurationError can be caught as AnalysisError."""
        with pytest.raises(AnalysisError):
            raise ConfigurationError("Test configuration error")

    def test_catch_file_analysis_error_with_base_class(self):
        """FileAnalysisError can be caught as AnalysisError."""
        with pytest.raises(AnalysisError):
            raise FileAnalysisError("test.py", ValueError("test"))


class TestAnalysisError:
    """Test AnalysisError base exception."""

    def test_can_be_raised(self):
        """AnalysisError can be raised."""
        with pytest.raises(AnalysisError):
            raise AnalysisError("Test error")

    def test_error_message_preserved(self):
        """Error message is preserved."""
        message = "Test error message"
        with pytest.raises(AnalysisError) as exc_info:
            raise AnalysisError(message)
        assert str(exc_info.value) == message

    def test_can_catch_all_analysis_errors(self):
        """Can catch all analysis-related errors with AnalysisError."""
        errors_caught = 0

        try:
            raise AnalyzerError("test")
        except AnalysisError:
            errors_caught += 1

        try:
            raise ExtractorError("test")
        except AnalysisError:
            errors_caught += 1

        try:
            raise ConfigurationError("test")
        except AnalysisError:
            errors_caught += 1

        assert errors_caught == 3


class TestAnalyzerError:
    """Test AnalyzerError exception."""

    def test_can_be_raised(self):
        """AnalyzerError can be raised."""
        with pytest.raises(AnalyzerError):
            raise AnalyzerError("Test analyzer error")

    def test_error_message_preserved(self):
        """Error message is preserved."""
        message = "Failed to extract classes"
        with pytest.raises(AnalyzerError) as exc_info:
            raise AnalyzerError(message)
        assert str(exc_info.value) == message


class TestParseError:
    """Test ParseError exception."""

    def test_can_be_raised(self):
        """ParseError can be raised."""
        with pytest.raises(ParseError):
            raise ParseError("Test parse error")

    def test_error_message_preserved(self):
        """Error message is preserved."""
        message = "Invalid syntax on line 42"
        with pytest.raises(ParseError) as exc_info:
            raise ParseError(message)
        assert str(exc_info.value) == message

    def test_can_be_caught_as_analyzer_error(self):
        """ParseError can be caught as AnalyzerError."""
        try:
            raise ParseError("test")
        except AnalyzerError as e:
            assert isinstance(e, ParseError)


class TestExtractorError:
    """Test ExtractorError exception."""

    def test_can_be_raised(self):
        """ExtractorError can be raised."""
        with pytest.raises(ExtractorError):
            raise ExtractorError("Test extractor error")

    def test_error_message_preserved(self):
        """Error message is preserved when metric_name not provided."""
        message = "Failed to calculate complexity"
        with pytest.raises(ExtractorError) as exc_info:
            raise ExtractorError(message)
        assert str(exc_info.value) == message

    def test_metric_name_attribute(self):
        """ExtractorError preserves metric_name attribute."""
        error = ExtractorError("test error", metric_name="cyclomatic_complexity")
        assert error.metric_name == "cyclomatic_complexity"

    def test_metric_name_in_message(self):
        """Metric name is included in error message."""
        with pytest.raises(ExtractorError) as exc_info:
            raise ExtractorError("Division by zero", metric_name="loc")
        assert "[loc]" in str(exc_info.value)
        assert "Division by zero" in str(exc_info.value)

    def test_without_metric_name(self):
        """ExtractorError works without metric_name."""
        error = ExtractorError("generic error")
        assert error.metric_name is None
        assert str(error) == "generic error"


class TestConfigurationError:
    """Test ConfigurationError exception."""

    def test_can_be_raised(self):
        """ConfigurationError can be raised."""
        with pytest.raises(ConfigurationError):
            raise ConfigurationError("Test configuration error")

    def test_error_message_preserved(self):
        """Error message is preserved."""
        message = "Invalid max_workers value: -1"
        with pytest.raises(ConfigurationError) as exc_info:
            raise ConfigurationError(message)
        assert str(exc_info.value) == message


class TestFileAnalysisError:
    """Test FileAnalysisError exception."""

    def test_can_be_raised(self):
        """FileAnalysisError can be raised."""
        with pytest.raises(FileAnalysisError):
            raise FileAnalysisError("test.py", ValueError("test"))

    def test_filepath_attribute(self):
        """FileAnalysisError preserves filepath attribute."""
        filepath = "/path/to/test.py"
        error = FileAnalysisError(filepath, ValueError("test"))
        assert error.filepath == filepath

    def test_original_error_attribute(self):
        """FileAnalysisError preserves original_error attribute."""
        original = ValueError("original error")
        error = FileAnalysisError("test.py", original)
        assert error.original_error is original

    def test_error_message_includes_filepath(self):
        """Error message includes filepath."""
        filepath = "example.py"
        with pytest.raises(FileAnalysisError) as exc_info:
            raise FileAnalysisError(filepath, ValueError("test"))
        assert filepath in str(exc_info.value)

    def test_error_message_includes_original_error(self):
        """Error message includes original error."""
        original_msg = "original error message"
        with pytest.raises(FileAnalysisError) as exc_info:
            raise FileAnalysisError("test.py", ValueError(original_msg))
        assert original_msg in str(exc_info.value)


class TestExceptionChaining:
    """Test exception chaining with 'from' clause."""

    def test_extractor_error_with_cause(self):
        """ExtractorError can be chained with original exception."""
        try:
            try:
                raise ValueError("Invalid value")
            except ValueError as e:
                raise ExtractorError("Calculation failed", metric_name="loc") from e
        except ExtractorError as exc:
            assert exc.__cause__ is not None
            assert isinstance(exc.__cause__, ValueError)
            assert str(exc.__cause__) == "Invalid value"

    def test_parse_error_with_cause(self):
        """ParseError can be chained with original exception."""
        try:
            try:
                raise SyntaxError("Invalid syntax")
            except SyntaxError as e:
                raise ParseError("Failed to parse") from e
        except ParseError as exc:
            assert exc.__cause__ is not None
            assert isinstance(exc.__cause__, SyntaxError)

    def test_file_analysis_error_preserves_original(self):
        """FileAnalysisError preserves original exception."""
        original = TypeError("Type error")
        error = FileAnalysisError("test.py", original)
        assert error.original_error is original


class TestExceptionUsagePatterns:
    """Test common usage patterns for exceptions."""

    def test_catch_specific_then_generic(self):
        """Can catch specific exceptions before generic ones."""
        caught_type = None

        try:
            raise ParseError("test")
        except ParseError:
            caught_type = "ParseError"
        except AnalyzerError:
            caught_type = "AnalyzerError"
        except AnalysisError:
            caught_type = "AnalysisError"

        assert caught_type == "ParseError"

    def test_catch_generic_catches_all(self):
        """Catching AnalysisError catches all analysis exceptions."""
        exceptions_to_test = [
            AnalyzerError("test"),
            ParseError("test"),
            ExtractorError("test"),
            ConfigurationError("test"),
            FileAnalysisError("test.py", ValueError("test")),
        ]

        for exc in exceptions_to_test:
            try:
                raise exc
            except AnalysisError:
                pass  # Successfully caught
            else:
                pytest.fail(f"Failed to catch {type(exc).__name__} as AnalysisError")

    def test_multiple_exception_handlers(self):
        """Can use multiple exception handlers for different error types."""
        results = []

        for error_type in [AnalyzerError, ExtractorError, ConfigurationError]:
            try:
                raise error_type("test")
            except AnalyzerError:
                results.append("analyzer")
            except ExtractorError:
                results.append("extractor")
            except ConfigurationError:
                results.append("config")
            except AnalysisError:
                results.append("generic")

        assert results == ["analyzer", "extractor", "config"]


class TestExceptionDocumentation:
    """Test that exceptions have proper documentation."""

    def test_all_exceptions_have_docstrings(self):
        """All exception classes should have docstrings."""
        exceptions = [
            AnalysisError,
            AnalyzerError,
            ParseError,
            ExtractorError,
            ConfigurationError,
            FileAnalysisError,
        ]

        for exc_class in exceptions:
            assert exc_class.__doc__ is not None, f"{exc_class.__name__} missing docstring"
            assert len(exc_class.__doc__.strip()) > 0, f"{exc_class.__name__} has empty docstring"
