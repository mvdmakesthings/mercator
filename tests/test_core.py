"""
Tests for the core module functionality.
"""

import os
import tempfile
import json
import shutil
from unittest import mock
import pytest
from code_analysis.core import (
    analyze_file, 
    analyze_files, 
    create_analysis_summary, 
    display_metrics_summary,
    analyze_and_display
)
from code_analysis.language_detection import detect_language
from code_analysis.models import FileAnalysisResult, AnalysisSummary
from code_analysis.registry import AnalyzerRegistry
from code_analysis.analyzers.base import BaseAnalyzer


class MockAnalyzer(BaseAnalyzer):
    """Mock analyzer for testing."""
    
    def analyze(self):
        """Return a mock analysis result."""
        return FileAnalysisResult(
            filepath=self.filepath,
            language="test_language",
            metrics={"test_metric": 42},
            issues=[{"name": "test issue", "severity": "low"}]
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
                result = analyze_file(temp_file.name, output_dir=temp_dir)
                
                # Check result properties
                assert result is not None
                assert result.filepath == temp_file.name
                assert result.language == "test_language"
                assert result.metrics == {"test_metric": 42}
                assert len(result.issues) == 1
                
                # Check that result was saved to disk
                output_file = os.path.join(temp_dir, os.path.basename(temp_file.name) + ".json")
                assert os.path.exists(output_file)
                
                # Check content of saved file
                with open(output_file, 'r') as f:
                    saved_data = json.load(f)
                    assert saved_data["filepath"] == temp_file.name
                    assert saved_data["metrics"]["test_metric"] == 42
        finally:
            # Restore original analyzer or remove our mock
            if original_analyzer:
                AnalyzerRegistry.register("python", original_analyzer)
            else:
                del AnalyzerRegistry.analyzers["python"]


def test_analyze_file_error_handling():
    """Test error handling when analyzing a file."""
    # Test with non-existent file
    result = analyze_file("/path/to/nonexistent/file.py")
    assert result is None
    
    # Test with unsupported language
    with tempfile.NamedTemporaryFile(suffix=".unknown", mode="w+") as temp_file:
        temp_file.write("Some content")
        temp_file.flush()
        
        result = analyze_file(temp_file.name)
        assert result is None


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
                results, errors = analyze_files(
                    directory=temp_dir,
                    output_dir=output_dir,
                    max_workers=1
                )
                
                # Should have 2 results (py and js) and no errors
                assert len(results) == 2
                assert len(errors) == 0
                
                # Check that result files were created
                assert os.path.exists(os.path.join(output_dir, "test.py.json"))
                assert os.path.exists(os.path.join(output_dir, "test.js.json"))
            
            # Test with language filter
            results, errors = analyze_files(
                directory=temp_dir,
                language="python",
                max_workers=1
            )
            
            # Should have 1 result (only python) and no errors
            assert len(results) == 1
            assert results[0].filepath == py_file
            assert len(errors) == 0
            
            # Test progress callback
            progress_mock = mock.Mock()
            analyze_files(
                directory=temp_dir,
                max_workers=1,
                progress_callback=progress_mock
            )
            
            # Progress callback should be called for each file that can be analyzed
            assert progress_mock.call_count == 2
        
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
            metrics={"metric1": 10, "metric2": 20}
        ),
        FileAnalysisResult(
            filepath="file2.py",
            language="python",
            metrics={"metric1": 15, "metric2": 25}
        )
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
        summary = create_analysis_summary(results, errors, output_path=output_path)
        
        # Check that file was created
        assert os.path.exists(output_path)
        
        # Check content of file
        with open(output_path, 'r') as f:
            saved_data = json.load(f)
            assert saved_data["analyzed_files"] == 2
            assert saved_data["failed_files"] == 2
            assert len(saved_data["errors"]) == 2


def test_display_metrics_summary():
    """Test displaying metrics summary."""
    # Test with empty metrics
    summary = display_metrics_summary({})
    assert summary == "No codebase metrics available."
    
    # Test with basic metrics
    codebase_metrics = {
        "files_analyzed": 10,
        "max_cyclomatic_complexity": 15,
        "avg_method_length": 20
    }
    
    summary = display_metrics_summary(codebase_metrics)
    assert "Files Analyzed: 10" in summary
    
    # Test with overall health score
    codebase_metrics["overall_codebase_health"] = 0.75
    summary = display_metrics_summary(codebase_metrics)
    assert "Overall Codebase Health: 75.0%" in summary


@mock.patch('code_analysis.core.analyze_files')
@mock.patch('code_analysis.core.create_analysis_summary')
@mock.patch('code_analysis.core.display_metrics_summary')
def test_analyze_and_display(mock_display, mock_create_summary, mock_analyze):
    """Test the analyze_and_display function."""
    # Mock the analyze_files function
    mock_analyze.return_value = (["result1", "result2"], ["error1"])
    
    # Mock the create_analysis_summary function
    mock_summary = mock.Mock()
    mock_summary.codebase_metrics = {"metric1": 10}
    mock_create_summary.return_value = mock_summary
    
    # Mock the display_metrics_summary function
    mock_display.return_value = "Metrics summary"
    
    # Call the function
    result = analyze_and_display(
        directory="/test/dir",
        language="python",
        output_dir="/test/output",
        output_path="/test/summary.json",
        detailed=True
    )
    
    # Verify the calls and result
    mock_analyze.assert_called_once()
    mock_create_summary.assert_called_once_with(
        results=["result1", "result2"],
        errors=["error1"],
        output_path="/test/summary.json"
    )
    mock_display.assert_called_once_with({"metric1": 10}, True)
    assert result == "Metrics summary"


def test_integration():
    """Basic integration test for core functionality."""
    # Create a test directory with a sample Python file
    with tempfile.TemporaryDirectory() as temp_dir:
        # Get sample file path
        sample_path = os.path.join(os.path.dirname(__file__), "code_samples", "sample.py")
        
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
            # Run the analysis
            results, errors = analyze_files(
                directory=temp_dir,
                output_dir=output_dir,
                max_workers=1
            )
            
            # Check results
            assert len(results) == 1
            assert results[0].filepath == test_file
            assert results[0].metrics == {"test_metric": 42}
            
            # Create and check summary
            summary_path = os.path.join(output_dir, "summary.json")
            summary = create_analysis_summary(
                results=results,
                errors=errors,
                output_path=summary_path
            )
            
            assert summary.analyzed_files == 1
            assert summary.failed_files == 0
            assert os.path.exists(summary_path)
            
            # Test the display function
            display = display_metrics_summary(summary.codebase_metrics)
            assert "Files Analyzed" in display
        
        finally:
            # Restore original analyzer or remove our mock
            if original_analyzer:
                AnalyzerRegistry.register("python", original_analyzer)
            else:
                del AnalyzerRegistry.analyzers["python"]
