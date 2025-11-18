"""
End-to-end integration tests for the analysis pipeline.

Tests the complete flow: directory → JSON output.
"""
import json
import tempfile
from pathlib import Path

import pytest

from code_analysis.core import (
    AnalysisContext,
    analyze_files,
    create_analysis_summary,
)


class TestE2EPipeline:
    """Test end-to-end analysis pipeline."""

    @pytest.fixture
    def sample_project_dir(self):
        """Get path to sample Python project fixture."""
        return Path(__file__).parent / "fixtures" / "sample_project"

    @pytest.fixture
    def sample_csharp_dir(self):
        """Get path to sample C# project fixture."""
        return Path(__file__).parent / "fixtures" / "sample_csharp"

    @pytest.fixture
    def sample_mixed_dir(self):
        """Get path to mixed language project fixture."""
        return Path(__file__).parent / "fixtures" / "sample_mixed"

    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary output directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    @pytest.mark.slow
    @pytest.mark.integration
    def test_analyze_python_project(self, sample_project_dir, temp_output_dir):
        """Test analyzing a Python project and verifying outputs."""
        # Create analysis context
        context = AnalysisContext.create(
            output_dir=str(temp_output_dir),
            output_path=str(temp_output_dir / "summary.json"),
        )

        # Run analysis
        results, errors = analyze_files(directory=sample_project_dir, context=context)

        # Verify results
        assert len(results) > 0, "Should have analyzed at least one file"
        assert len(results) == 3, "Should have analyzed 3 Python files"
        assert len(errors) == 0, "Should have no errors for valid Python files"

        # Verify each result has required fields
        for result in results:
            assert result.filepath is not None
            assert result.language == "python"
            assert result.metrics is not None
            assert isinstance(result.metrics, dict)

        # Verify output files were created
        json_files = list(temp_output_dir.glob("*.json"))
        assert len(json_files) > 0, "Should have created JSON output files"

        # Find the calculator.py output file
        calculator_json = temp_output_dir / "calculator.py.json"
        assert calculator_json.exists(), "Should have created calculator.py.json"

        # Verify JSON structure
        with open(calculator_json, "r") as f:
            data = json.load(f)
            assert "filepath" in data
            assert "language" in data
            assert data["language"] == "python"
            assert "classes" in data
            assert "functions" in data
            assert "metrics" in data

        # Create and verify summary
        summary = create_analysis_summary(results, errors, context)

        # Verify summary was created on disk
        summary_path = temp_output_dir / "summary.json"
        assert summary_path.exists(), "Should have created summary.json"

        with open(summary_path, "r") as f:
            summary_data = json.load(f)
            assert "analyzed_files" in summary_data
            assert summary_data["analyzed_files"] == 3
            assert "failed_files" in summary_data
            assert summary_data["failed_files"] == 0
            assert "results" in summary_data
            assert len(summary_data["results"]) == 3

    @pytest.mark.slow
    @pytest.mark.integration
    def test_analyze_csharp_project(self, sample_csharp_dir, temp_output_dir):
        """Test analyzing a C# project."""
        context = AnalysisContext.create(
            output_dir=str(temp_output_dir),
            language="csharp",
        )

        results, errors = analyze_files(directory=sample_csharp_dir, context=context)

        # Verify C# files were analyzed
        assert len(results) == 2, "Should have analyzed 2 C# files"
        assert all(r.language == "csharp" for r in results), "All results should be C#"

        # Verify classes were extracted
        has_classes = any(len(r.classes) > 0 for r in results)
        assert has_classes, "Should have extracted at least one class"

    @pytest.mark.slow
    @pytest.mark.integration
    def test_analyze_mixed_languages(self, sample_mixed_dir, temp_output_dir):
        """Test analyzing a project with multiple languages."""
        context = AnalysisContext.create(output_dir=str(temp_output_dir))

        results, errors = analyze_files(directory=sample_mixed_dir, context=context)

        # Should analyze Python, JavaScript, and C# files
        assert len(results) >= 3, "Should have analyzed multiple files"

        # Verify different languages detected
        languages = {r.language for r in results}
        assert "python" in languages, "Should have found Python files"
        assert "javascript" in languages, "Should have found JavaScript files"
        assert "csharp" in languages, "Should have found C# files"

    def test_language_filter(self, sample_mixed_dir, temp_output_dir):
        """Test filtering analysis by language."""
        # Analyze only Python files
        context = AnalysisContext.create(
            output_dir=str(temp_output_dir),
            language="python",
        )

        results, errors = analyze_files(directory=sample_mixed_dir, context=context)

        # Should only have Python results
        assert len(results) > 0, "Should have found Python files"
        assert all(r.language == "python" for r in results), "Should only have Python results"

    def test_metrics_calculation(self, sample_project_dir, temp_output_dir):
        """Test that metrics are calculated correctly."""
        context = AnalysisContext.create(output_dir=str(temp_output_dir))

        results, errors = analyze_files(directory=sample_project_dir, context=context)

        # Verify metrics are present
        for result in results:
            # Metric key can be "loc" or "lines_of_code"
            assert "loc" in result.metrics or "lines_of_code" in result.metrics, "Should have LOC metric"
            loc_value = result.metrics.get("loc") or result.metrics.get("lines_of_code", 0)
            assert loc_value > 0, "LOC should be positive"

            # Check for other common metrics
            if len(result.functions) > 0:
                # Files with functions should have complexity metrics
                assert "cyclomatic_complexity" in result.metrics or \
                       "avg_cyclomatic_complexity" in result.metrics or \
                       "average_cyclomatic_complexity" in result.metrics, \
                       "Should have complexity metrics"

    def test_summary_structure(self, sample_project_dir):
        """Test that summary has correct structure."""
        context = AnalysisContext.create()

        results, errors = analyze_files(directory=sample_project_dir, context=context)
        summary = create_analysis_summary(results, errors, context)

        # Verify summary structure
        assert summary.analyzed_files == len(results)
        assert summary.failed_files == len(errors)
        assert len(summary.results) == len(results)
        assert len(summary.errors) == len(errors)

        # Verify codebase metrics
        assert summary.codebase_metrics is not None
        assert isinstance(summary.codebase_metrics, dict)

        # Common codebase metrics
        if summary.codebase_metrics:
            assert "total_lines_of_code" in summary.codebase_metrics or \
                   "lines_of_code" in summary.codebase_metrics or \
                   "total_loc" in summary.codebase_metrics or \
                   "loc" in summary.codebase_metrics, \
                   "Should have total LOC"

    def test_empty_directory(self, temp_output_dir):
        """Test analyzing an empty directory."""
        # Create empty directory
        empty_dir = temp_output_dir / "empty"
        empty_dir.mkdir()

        context = AnalysisContext.create()
        results, errors = analyze_files(directory=empty_dir, context=context)

        # Should have no results
        assert len(results) == 0, "Empty directory should yield no results"
        assert len(errors) == 0, "Empty directory should yield no errors"

    def test_nonexistent_directory(self):
        """Test that analyzing nonexistent directory raises error."""
        context = AnalysisContext.create()

        with pytest.raises(OSError, match="does not exist"):
            analyze_files(directory="/nonexistent/path", context=context)

    def test_file_path_in_results(self, sample_project_dir, temp_output_dir):
        """Test that file paths in results are absolute."""
        context = AnalysisContext.create(output_dir=str(temp_output_dir))

        results, errors = analyze_files(directory=sample_project_dir, context=context)

        # All file paths should be absolute
        for result in results:
            path = Path(result.filepath)
            assert path.is_absolute(), f"Path should be absolute: {result.filepath}"

    @pytest.mark.slow
    @pytest.mark.integration
    def test_output_persistence(self, sample_project_dir, temp_output_dir):
        """Test that outputs are persisted correctly."""
        context = AnalysisContext.create(
            output_dir=str(temp_output_dir),
            output_path=str(temp_output_dir / "summary.json"),
        )

        results, errors = analyze_files(directory=sample_project_dir, context=context)
        summary = create_analysis_summary(results, errors, context)

        # Verify all expected files exist
        for result in results:
            filename = Path(result.filepath).name
            output_file = temp_output_dir / f"{filename}.json"
            assert output_file.exists(), f"Missing output file: {output_file}"

            # Verify content is valid JSON
            with open(output_file, "r") as f:
                data = json.load(f)
                assert data["filepath"] == result.filepath

        # Verify summary file
        summary_path = temp_output_dir / "summary.json"
        assert summary_path.exists()

        with open(summary_path, "r") as f:
            summary_data = json.load(f)
            assert summary_data["analyzed_files"] == len(results)
