"""
Unit tests for the Mercator core analysis logic.
"""

import json
import os
import shutil
import tempfile
from pathlib import Path
from unittest import mock

import pytest

from code_analysis.analyzers.base import BaseAnalyzer
from code_analysis.core import (
    AnalysisContext,
    ConfigurationError,
    FileAnalysisError,
    analyze_file,
    analyze_files,
    create_analysis_summary,
)
from code_analysis.reporting.metrics_summary import display_metrics_summary
from code_analysis.models import FileAnalysisResult
from code_analysis.analyzers.registry import AnalyzerRegistry


class MockAnalyzer(BaseAnalyzer):
    """Mock analyzer for testing."""

    def get_language(self) -> str:
        """Return the language identifier."""
        return "test_language"

    def get_class_node_types(self) -> list:
        """Return mock class node types."""
        return ["class_definition"]

    def extract_classes(self, root) -> list:
        """Mock class extraction."""
        return []

    def extract_functions(self, root) -> list:
        """Mock function extraction."""
        return []

    def extract_dependencies(self) -> list:
        """Mock dependency extraction."""
        return []

    def analyze(self):
        """Return a mock analysis result."""
        return FileAnalysisResult(
            filepath=self.filepath,
            language=self.get_language(),
            metrics={"test_metric": 42},
            issues=[{"name": "test issue", "severity": "low"}],
        )


def test_analyze_file():
    """Test analyzing a single file."""
    # Create a temporary test file
    with tempfile.NamedTemporaryFile(suffix=".py", mode="w+") as temp_file:
        temp_file.write("print('Hello, World!')")
        temp_file.flush()

        # Register our mock analyzer for python
        original_analyzer = AnalyzerRegistry.analyzers.get("python")
        AnalyzerRegistry.register("python", MockAnalyzer)

        try:
            # Test with valid file
            with tempfile.TemporaryDirectory() as temp_dir:
                context = AnalysisContext.create(output_dir=temp_dir)
                result = analyze_file(temp_file.name, context)

                # Check result properties
                assert result is not None
                # Path is now resolved (canonical), so compare resolved paths
                assert result.filepath == str(Path(temp_file.name).resolve())
                assert result.language == "test_language"
                assert result.metrics == {"test_metric": 42}
                assert len(result.issues) == 1

                # Check that result was saved to disk
                output_file = os.path.join(
                    temp_dir, os.path.basename(temp_file.name) + ".json"
                )
                assert os.path.exists(output_file)

                # Check content of saved file
                with open(output_file, "r") as f:
                    saved_data = json.load(f)
                    # Compare resolved paths
                    assert saved_data["filepath"] == str(Path(temp_file.name).resolve())
                    assert saved_data["metrics"]["test_metric"] == 42

                # Test with Path objects
                context = AnalysisContext.create(output_dir=str(Path(temp_dir)))
                result = analyze_file(Path(temp_file.name), context)
                assert result is not None
                # Compare resolved paths
                assert result.filepath == str(Path(temp_file.name).resolve())

        finally:
            # Restore original analyzer or remove our mock
            if original_analyzer:
                AnalyzerRegistry.register("python", original_analyzer)
            else:
                del AnalyzerRegistry.analyzers["python"]


def test_analyze_file_error_handling():
    """Test error handling when analyzing a file."""
    context = AnalysisContext.create()

    # Test with non-existent file - now raises FileNotFoundError through security validation
    with pytest.raises(FileAnalysisError) as exc_info:
        analyze_file("code_samples/sample.py", context)
    # Error message indicates file not found
    assert "File does not exist" in str(exc_info.value) or "No such file or directory" in str(exc_info.value)

    # Test with unsupported language
    with tempfile.NamedTemporaryFile(suffix=".unknown", mode="w+") as temp_file:
        temp_file.write("Some content")
        temp_file.flush()
        result = analyze_file(temp_file.name, context)
        assert result is None

    # Test with invalid input types
    with pytest.raises(TypeError, match="filepath must be a string or Path object"):
        analyze_file(None, context)

    with pytest.raises(ValueError, match="filepath cannot be empty"):
        analyze_file("", context)

    # Test with invalid output_dir
    with tempfile.NamedTemporaryFile(suffix=".py", mode="w+") as temp_file:
        temp_file.write("print('test')")
        temp_file.flush()
        AnalyzerRegistry.register("python", MockAnalyzer)
        try:
            with pytest.raises(OSError):
                # Try to write to a non-existent root directory
                context = AnalysisContext.create(output_dir="/nonexistent/dir")
                analyze_file(temp_file.name, context)
        finally:
            if "python" in AnalyzerRegistry.analyzers:
                del AnalyzerRegistry.analyzers["python"]


def test_analyze_files():
    """Test analyzing multiple files."""
    # Create a test directory with files
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create test files with different extensions
        py_file = os.path.join(temp_dir, "test.py")
        js_file = os.path.join(temp_dir, "test.js")
        unknown_file = os.path.join(temp_dir, "test.unknown")

        for file_path in [py_file, js_file, unknown_file]:
            with open(file_path, "w") as f:
                f.write("Test content")

        # Register our mock analyzer for both python and javascript
        original_py_analyzer = AnalyzerRegistry.analyzers.get("python")
        original_js_analyzer = AnalyzerRegistry.analyzers.get("javascript")
        AnalyzerRegistry.register("python", MockAnalyzer)
        AnalyzerRegistry.register("javascript", MockAnalyzer)

        try:
            # Test analyzing all files
            with tempfile.TemporaryDirectory() as output_dir:
                context = AnalysisContext.create(
                    output_dir=output_dir,
                    max_workers=1
                )
                results, errors = analyze_files(temp_dir, context)

                # Should have 2 results (py and js) and no errors
                assert len(results) == 2
                assert len(errors) == 0

                # Check that result files were created
                assert os.path.exists(os.path.join(output_dir, "test.py.json"))
                assert os.path.exists(os.path.join(output_dir, "test.js.json"))

            # Test with language filter
            context = AnalysisContext.create(
                language="python",
                max_workers=1
            )
            results, errors = analyze_files(temp_dir, context)

            # Should have 1 result (only python) and no errors
            assert len(results) == 1
            # Compare resolved paths
            assert results[0].filepath == str(Path(py_file).resolve())
            assert len(errors) == 0

            # Test progress callback
            progress_mock = mock.Mock()
            context = AnalysisContext.create(
                max_workers=1,
                progress_callback=progress_mock
            )
            analyze_files(temp_dir, context)

            # Progress callback should be called for each file that can be analyzed
            assert progress_mock.call_count == 2

            # Test error handling in progress callback
            def failing_callback(current, total):
                raise ValueError("Test error")

            context = AnalysisContext.create(
                max_workers=1,
                progress_callback=failing_callback
            )
            results, errors = analyze_files(temp_dir, context)
            # Analysis should complete despite callback errors
            assert len(results) == 2

            # Test with Path objects
            context = AnalysisContext.create(
                output_dir=str(Path(output_dir)) if output_dir else None,
                max_workers=1
            )
            results, errors = analyze_files(Path(temp_dir), context)
            assert len(results) == 2

            # Test invalid inputs
            with pytest.raises(TypeError, match="directory must be a string or Path object"):
                analyze_files(directory=None)

            with pytest.raises(ValueError, match="directory cannot be empty"):
                analyze_files(directory="")

            # Test invalid context values
            with pytest.raises(ConfigurationError, match="max_workers must be at least 1"):
                context = AnalysisContext.create(max_workers=0)

            with pytest.raises(ConfigurationError, match="chunk_size must be at least 1"):
                context = AnalysisContext.create(chunk_size=0)

            with pytest.raises(OSError, match="Directory does not exist"):
                analyze_files(directory="/nonexistent/path")

            with pytest.raises(OSError, match="Not a directory"):
                analyze_files(directory=py_file)

        finally:
            # Restore original analyzers or remove our mocks
            if original_py_analyzer:
                AnalyzerRegistry.register("python", original_py_analyzer)
            else:
                del AnalyzerRegistry.analyzers["python"]

            if original_js_analyzer:
                AnalyzerRegistry.register("javascript", original_js_analyzer)
            else:
                del AnalyzerRegistry.analyzers["javascript"]


def test_create_analysis_summary():
    """Test creating an analysis summary."""
    # Create test results
    results = [
        FileAnalysisResult(
            filepath="file1.py",
            language="python",
            metrics={"metric1": 10, "metric2": 20},
        ),
        FileAnalysisResult(
            filepath="file2.py",
            language="python",
            metrics={"metric1": 15, "metric2": 25},
        ),
    ]

    errors = ["Error 1", "Error 2"]

    # Test creating summary without output
    summary = create_analysis_summary(results, errors)

    assert summary.analyzed_files == 2
    assert summary.failed_files == 2
    assert summary.errors == errors
    assert "codebase_metrics" in summary.__dict__

    # Test creating summary with output
    with tempfile.TemporaryDirectory() as temp_dir:
        output_path = os.path.join(temp_dir, "summary.json")
        context = AnalysisContext.create(output_path=output_path)
        summary = create_analysis_summary(results, errors, context)

        # Check that file was created
        assert os.path.exists(output_path)

        # Check content of file
        with open(output_path, "r") as f:
            saved_data = json.load(f)
            assert saved_data["analyzed_files"] == 2
            assert saved_data["failed_files"] == 2
            assert len(saved_data["errors"]) == 2

        # Test with Path object
        context = AnalysisContext.create(output_path=str(Path(output_path)))
        summary = create_analysis_summary(results, errors, context)
        assert os.path.exists(output_path)

        # Test error handling
        with pytest.raises(ValueError, match="results cannot be None"):
            create_analysis_summary(None, [])

        with pytest.raises(OSError):
            context = AnalysisContext.create(output_path="/nonexistent/dir/summary.json")
            create_analysis_summary(results, errors, context)

        # Test metrics calculation error handling
        def mock_calculate_metrics(*args):
            raise ValueError("Test error")

            test_errors = []
            with mock.patch(
                "code_analysis.core.calculate_codebase_metrics",
                side_effect=mock_calculate_metrics
            ):
                summary = create_analysis_summary(results, test_errors)
                # The error message should be appended to the test_errors list
                assert len(test_errors) == 1, f"Expected 1 error but got {len(test_errors)}: {test_errors}"
                assert "Failed to calculate codebase metrics" in test_errors[0]
                assert "Test error" in test_errors[0]
                # Verify the same errors appear in the summary
                assert len(summary.errors) == 1
                assert summary.errors == test_errors


def test_display_metrics_summary():
    """Test displaying metrics summary."""
    # Test with empty metrics
    summary = display_metrics_summary({})
    assert summary == "No codebase metrics available."

    # Test with basic metrics
    codebase_metrics = {
        "files_analyzed": 10,
        "max_cyclomatic_complexity": 15,
        "avg_method_length": 20,
    }

    summary = display_metrics_summary(codebase_metrics)
    assert "Files Analyzed: 10" in summary

    # Test with overall health score
    codebase_metrics["overall_codebase_health"] = 0.75
    summary = display_metrics_summary(codebase_metrics)
    assert "Overall Codebase Health: 75.0%" in summary


def test_integration():
    """Basic integration test for core functionality."""
    # Create a test directory with a sample Python file
    with tempfile.TemporaryDirectory() as temp_dir:
        # Get sample file path
        sample_path = os.path.join(
            os.path.dirname(__file__), "..", "code_samples", "sample.py"
        )

        # Create output directory
        output_dir = os.path.join(temp_dir, "output")
        os.makedirs(output_dir)

        # Copy sample file to test directory
        test_file = os.path.join(temp_dir, "test.py")
        shutil.copy(sample_path, test_file)

        # Register our mock analyzer for python
        original_analyzer = AnalyzerRegistry.analyzers.get("python")
        AnalyzerRegistry.register("python", MockAnalyzer)

        try:
            # Create analysis context
            context = AnalysisContext.create(
                output_dir=output_dir,
                max_workers=1
            )

            # Run the analysis
            results, errors = analyze_files(directory=temp_dir, context=context)

            # Check results
            assert len(results) == 1
            # Compare resolved paths
            assert results[0].filepath == str(Path(test_file).resolve())
            assert results[0].metrics == {"test_metric": 42}

            # Create and check summary
            summary_path = os.path.join(output_dir, "summary.json")
            context = AnalysisContext.create(output_path=summary_path)
            summary = create_analysis_summary(
                results=results, errors=errors, context=context
            )

            assert summary.analyzed_files == 1
            assert summary.failed_files == 0
            assert os.path.exists(summary_path)

            # Test the display function
            display = display_metrics_summary(summary.codebase_metrics)
            assert "Files Analyzed" in display

            # Test with Path objects
            context = AnalysisContext.create(
                output_dir=str(Path(output_dir)),
                max_workers=1
            )
            results, errors = analyze_files(
                directory=Path(temp_dir),
                context=context
            )
            assert len(results) == 1

            context = AnalysisContext.create(output_path=str(Path(summary_path)))
            summary = create_analysis_summary(
                results=results,
                errors=errors,
                context=context
            )
            assert summary.analyzed_files == 1

        finally:
            # Restore original analyzer or remove our mock
            if original_analyzer:
                AnalyzerRegistry.register("python", original_analyzer)
            else:
                del AnalyzerRegistry.analyzers["python"]
