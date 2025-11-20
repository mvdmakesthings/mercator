"""
Custom exception hierarchy for Mercator code analysis.

This module defines a hierarchy of exceptions used throughout the codebase
for better error handling and more precise error reporting.

Exception Hierarchy:
    AnalysisError (base)
    ├── AnalyzerError
    │   └── ParseError
    ├── ExtractorError
    ├── ConfigurationError
    └── FileAnalysisError

Usage:
    from code_analysis.exceptions import AnalyzerError, ParseError

    try:
        analyzer.parse(code)
    except ParseError as e:
        logger.error(f"Failed to parse code: {e}")
    except AnalyzerError as e:
        logger.error(f"Analyzer error: {e}")
"""


class AnalysisError(Exception):
    """
    Base exception for all analysis-related errors.

    All custom exceptions in Mercator inherit from this base class,
    allowing callers to catch all analysis-related errors with a
    single except clause.

    Example:
        try:
            analyze_files(directory)
        except AnalysisError as e:
            print(f"Analysis failed: {e}")
    """
    pass


class AnalyzerError(AnalysisError):
    """
    Raised when a language analyzer fails.

    This exception is raised when there's an error in language-specific
    analysis logic, such as AST traversal, class extraction, function
    extraction, or dependency analysis.

    Example:
        raise AnalyzerError("Failed to extract classes from TypeScript file")
    """
    pass


class ParseError(AnalyzerError):
    """
    Raised when code parsing fails.

    This exception is raised when Tree-sitter or another parser fails
    to parse source code into an AST. This typically indicates syntax
    errors in the source code or parser issues.

    Example:
        raise ParseError("Invalid Python syntax on line 42")
    """
    pass


class ExtractorError(AnalysisError):
    """
    Raised when a metric extractor fails.

    This exception is raised when there's an error calculating metrics,
    such as cyclomatic complexity, lines of code, or maintainability index.
    It wraps errors from individual metric extractors.

    Attributes:
        metric_name: Optional name of the metric that failed

    Example:
        raise ExtractorError("Failed to calculate cyclomatic complexity")
    """

    def __init__(self, message: str, metric_name: str | None = None):
        """
        Initialize ExtractorError.

        Args:
            message: Error message
            metric_name: Optional name of the metric that failed
        """
        self.metric_name = metric_name
        if metric_name:
            message = f"[{metric_name}] {message}"
        super().__init__(message)


class ConfigurationError(AnalysisError):
    """
    Raised when configuration is invalid or cannot be loaded.

    This exception is raised when there are issues with:
    - Missing or invalid configuration files (metricsConfig.json, .env)
    - Invalid configuration values (negative max_workers, etc.)
    - Configuration parsing errors

    Example:
        raise ConfigurationError("metricsConfig.json not found")
    """
    pass


class FileAnalysisError(AnalysisError):
    """
    Exception raised when analysis of a specific file fails.

    This exception wraps errors that occur during single-file analysis,
    preserving the original error and file path for debugging.

    Attributes:
        filepath: Path to the file that failed analysis
        original_error: The underlying exception that caused the failure

    Example:
        try:
            analyze_file(path)
        except Exception as e:
            # JUSTIFICATION: FileAnalysisError intentionally wraps ANY exception type
            # to preserve original error while adding file context. This is a
            # wrapper pattern, not an error handler.
            raise FileAnalysisError(path, e)
    """

    def __init__(self, filepath: str, error: Exception):
        """
        Initialize FileAnalysisError.

        Args:
            filepath: Path to the file that failed
            error: The original exception
        """
        self.filepath = filepath
        self.original_error = error
        super().__init__(f"Failed to analyze {filepath}: {str(error)}")
