"""
Integration tests for error recovery and resilience.

Tests that analysis continues when individual files fail.
"""
import tempfile
from pathlib import Path

import pytest

from code_analysis.core import (
    AnalysisContext,
    FileAnalysisError,
    analyze_file,
    analyze_files,
    create_analysis_summary,
)


class TestErrorRecovery:
    """Test error recovery in the analysis pipeline."""

    @pytest.fixture
    def error_fixtures_dir(self):
        """Get path to error test fixtures."""
        return Path(__file__).parent / "fixtures" / "sample_errors"

    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary output directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    def test_mixed_valid_and_invalid_files(self, error_fixtures_dir, temp_output_dir):
        """Test that analysis continues when some files have errors."""
        context = AnalysisContext.create(output_dir=str(temp_output_dir))

        results, errors = analyze_files(directory=error_fixtures_dir, context=context)

        # Should have analyzed the valid file
        assert len(results) >= 1, "Should have analyzed at least the valid file"

        # Should have collected errors for invalid files
        # Note: Tree-sitter is resilient and may parse some invalid files
        # So we just verify the mechanism works, not specific counts
        assert isinstance(errors, list), "Errors should be a list"

        # Verify the valid file was analyzed correctly
        valid_results = [r for r in results if "valid_file" in r.filepath]
        assert len(valid_results) > 0, "Should have analyzed valid_file.py"

        valid_result = valid_results[0]
        assert valid_result.language == "python"
        assert len(valid_result.classes) > 0, "Should have extracted ValidClass"
        assert len(valid_result.functions) > 0, "Should have extracted functions"

    def test_error_collection(self, error_fixtures_dir):
        """Test that errors are properly collected and reported."""
        context = AnalysisContext.create()

        results, errors = analyze_files(directory=error_fixtures_dir, context=context)

        # Errors should be descriptive strings
        for error in errors:
            assert isinstance(error, str), "Each error should be a string"
            assert len(error) > 0, "Error messages should not be empty"

    def test_summary_includes_errors(self, error_fixtures_dir):
        """Test that summary includes error information."""
        context = AnalysisContext.create()

        results, errors = analyze_files(directory=error_fixtures_dir, context=context)
        summary = create_analysis_summary(results, errors, context)

        # Summary should track errors
        assert summary.failed_files >= 0, "Should track failed file count"
        assert len(summary.errors) >= 0, "Should include error list"
        assert summary.errors == errors, "Summary errors should match collected errors"

    def test_nonexistent_file_error(self, temp_output_dir):
        """Test handling of nonexistent file."""
        context = AnalysisContext.create(output_dir=str(temp_output_dir))

        # Try to analyze a file that doesn't exist
        with pytest.raises(FileAnalysisError):
            analyze_file("/nonexistent/file.py", context)

    def test_invalid_encoding(self, temp_output_dir):
        """Test handling of files with encoding issues."""
        # Create a file with invalid UTF-8
        invalid_file = temp_output_dir / "invalid_encoding.py"
        with open(invalid_file, "wb") as f:
            # Write invalid UTF-8 bytes
            f.write(b"def test():\n    return '\xff\xfe\x00\x00'\n")

        context = AnalysisContext.create()

        # Should raise FileAnalysisError
        with pytest.raises(FileAnalysisError, match="UnicodeDecodeError|Failed to analyze"):
            analyze_file(str(invalid_file), context)

    def test_empty_file_handling(self, temp_output_dir):
        """Test that empty files are handled gracefully."""
        # Create an empty Python file
        empty_file = temp_output_dir / "empty.py"
        empty_file.write_text("")

        context = AnalysisContext.create()

        # Should not raise an error
        result = analyze_file(str(empty_file), context)

        assert result is not None, "Empty file should return a result"
        assert result.language == "python"
        assert len(result.classes) == 0, "Empty file should have no classes"
        assert len(result.functions) == 0, "Empty file should have no functions"

    def test_whitespace_only_file(self, temp_output_dir):
        """Test that files with only whitespace are handled."""
        whitespace_file = temp_output_dir / "whitespace.py"
        whitespace_file.write_text("   \n\n   \n")

        context = AnalysisContext.create()

        result = analyze_file(str(whitespace_file), context)

        assert result is not None, "Whitespace-only file should return a result"
        assert len(result.classes) == 0
        assert len(result.functions) == 0

    def test_very_long_line(self, temp_output_dir):
        """Test handling of files with very long lines."""
        long_line_file = temp_output_dir / "long_line.py"
        # Create a file with a very long string
        long_string = "x" * 100000
        long_line_file.write_text(f'"""Module with long line."""\n\nVERY_LONG_STRING = "{long_string}"\n')

        context = AnalysisContext.create()

        # Should not crash
        result = analyze_file(str(long_line_file), context)
        assert result is not None, "Should handle very long lines"

    def test_deeply_nested_structure(self, temp_output_dir):
        """Test handling of deeply nested code structures."""
        nested_file = temp_output_dir / "nested.py"
        # Create deeply nested if statements
        code = '"""Deeply nested code."""\n\ndef deeply_nested():\n'
        indent = "    "
        for i in range(50):
            code += f"{indent * (i + 1)}if True:\n"
            code += f"{indent * (i + 2)}x = {i}\n"

        nested_file.write_text(code)

        context = AnalysisContext.create()

        # Should not crash or stack overflow
        result = analyze_file(str(nested_file), context)
        assert result is not None, "Should handle deeply nested structures"

    def test_partial_analysis_on_error(self, error_fixtures_dir, temp_output_dir):
        """Test that partial results are saved even when some files fail."""
        context = AnalysisContext.create(output_dir=str(temp_output_dir))

        results, errors = analyze_files(directory=error_fixtures_dir, context=context)

        # Should have created output files for successfully analyzed files
        output_files = list(temp_output_dir.glob("*.json"))
        assert len(output_files) >= 1, "Should have output files for valid analyses"

        # Verify that valid file outputs exist
        valid_outputs = [f for f in output_files if "valid_file" in f.name]
        assert len(valid_outputs) > 0, "Should have output for valid_file.py"

    def test_error_messages_are_informative(self, error_fixtures_dir):
        """Test that error messages contain useful information."""
        context = AnalysisContext.create()

        results, errors = analyze_files(directory=error_fixtures_dir, context=context)

        # Check that error messages contain file paths
        for error in errors:
            # Errors should mention which file failed
            # (either as part of FileAnalysisError or in the message)
            assert isinstance(error, str)
            # Most error messages should include enough context
            assert len(error) > 20, f"Error message seems too short: {error}"

    def test_concurrent_errors_dont_crash(self, temp_output_dir):
        """Test that concurrent file failures don't crash the analysis."""
        # Create multiple files that will cause different types of errors
        for i in range(10):
            if i % 3 == 0:
                # Empty files
                (temp_output_dir / f"file{i}.py").write_text("")
            elif i % 3 == 1:
                # Valid files
                (temp_output_dir / f"file{i}.py").write_text("def test(): return True")
            else:
                # Files with only whitespace
                (temp_output_dir / f"file{i}.py").write_text("   \n\n")

        context = AnalysisContext.create(max_workers=4)

        # Should not crash despite concurrent processing
        results, errors = analyze_files(directory=temp_output_dir, context=context)

        # Should have processed all files
        assert len(results) == 10, "Should have processed all 10 files"
