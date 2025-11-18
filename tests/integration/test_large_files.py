"""
Integration tests for large file handling and streaming mode.

Tests that streaming mode is triggered for large files and works correctly.
"""
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from code_analysis.core import (
    AnalysisContext,
    analyze_file,
    analyze_files,
)


class TestLargeFiles:
    """Test handling of large files and streaming mode."""

    @pytest.fixture
    def large_file_dir(self):
        """Get path to large file fixture."""
        return Path(__file__).parent / "fixtures" / "sample_large"

    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary output directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    def test_large_file_exceeds_threshold(self, large_file_dir):
        """Verify test fixture exceeds streaming threshold."""
        large_file = large_file_dir / "large_file.py"
        assert large_file.exists(), "Large file fixture should exist"

        file_size = large_file.stat().st_size
        # Default threshold is 1MB
        assert file_size > 1024 * 1024, f"File should exceed 1MB, got {file_size} bytes"

    @pytest.mark.slow
    @pytest.mark.integration
    def test_streaming_mode_triggered(self, large_file_dir, temp_output_dir):
        """Test that streaming mode is triggered for large files."""
        large_file = large_file_dir / "large_file.py"

        # Enable streaming
        context = AnalysisContext.create(
            output_dir=str(temp_output_dir),
            use_streaming=True,
        )

        # Verify streaming threshold
        assert context.config.use_streaming is True
        assert context.config.streaming_threshold == 1024 * 1024  # 1MB

        # Analyze should succeed
        result = analyze_file(str(large_file), context)

        assert result is not None, "Large file should be analyzed successfully"
        assert result.language == "python"
        # Should have extracted some classes (many copies of DataClass)
        assert len(result.classes) > 0, "Should have extracted classes from large file"

    @pytest.mark.slow
    @pytest.mark.integration
    def test_streaming_disabled(self, large_file_dir, temp_output_dir):
        """Test that streaming can be disabled."""
        large_file = large_file_dir / "large_file.py"

        # Disable streaming
        context = AnalysisContext.create(
            output_dir=str(temp_output_dir),
            use_streaming=False,
        )

        # Should still work (load entire file into memory)
        result = analyze_file(str(large_file), context)

        assert result is not None, "Should analyze large file without streaming"
        assert result.language == "python"

    def test_custom_streaming_threshold(self, temp_output_dir):
        """Test configuring a custom streaming threshold."""
        # Create a 100KB file
        medium_file = temp_output_dir / "medium.py"
        content = '"""Module."""\n' + ("# Comment line\n" * 7000)
        medium_file.write_text(content)

        file_size = medium_file.stat().st_size
        assert file_size > 50000, f"File should be > 50KB, got {file_size}"
        assert file_size < 1024 * 1024, "File should be < 1MB"

        # Set threshold to 50KB
        context = AnalysisContext.create(use_streaming=True)
        context.config.streaming_threshold = 50000

        # Should use streaming for this file
        result = analyze_file(str(medium_file), context)
        assert result is not None

    @pytest.mark.slow
    @pytest.mark.integration
    def test_large_file_metrics_accuracy(self, large_file_dir):
        """Test that metrics are calculated correctly for large files."""
        large_file = large_file_dir / "large_file.py"

        context = AnalysisContext.create(use_streaming=True)
        result = analyze_file(str(large_file), context)

        # Should have LOC metric (can be "loc" or "lines_of_code")
        assert "loc" in result.metrics or "lines_of_code" in result.metrics, "Should calculate LOC"
        loc = result.metrics.get("loc") or result.metrics.get("lines_of_code", 0)
        assert loc > 1000, f"Large file should have many lines, got {loc}"

        # Should have extracted many classes
        assert len(result.classes) > 10, "Should extract many classes from large file"

    def test_streaming_memory_efficiency(self, large_file_dir):
        """Test that streaming mode processes file in chunks."""
        large_file = large_file_dir / "large_file.py"

        context = AnalysisContext.create(use_streaming=True)

        # Mock to verify streaming function is called
        with patch('code_analysis.core.stream_process_file') as mock_stream:
            # Configure mock to behave like real function
            from code_analysis.analyzers.python import PythonAnalyzer
            from code_analysis.models import FileAnalysisResult

            def mock_process(filepath, processor):
                with open(filepath, 'r') as f:
                    content = f.read()
                return processor(content)

            mock_stream.side_effect = mock_process

            result = analyze_file(str(large_file), context)

            # Verify stream_process_file was called
            mock_stream.assert_called_once()
            assert result is not None

    @pytest.mark.slow
    @pytest.mark.integration
    def test_chunked_file_list_processing(self, temp_output_dir):
        """Test that large repositories are processed in chunks."""
        # Create 150 small files (more than default chunk size of 100)
        for i in range(150):
            file_path = temp_output_dir / f"file{i:03d}.py"
            file_path.write_text(f'"""Module {i}."""\n\ndef func{i}():\n    return {i}\n')

        context = AnalysisContext.create(
            chunk_size=50,  # Process in chunks of 50
            max_workers=2,
        )

        results, errors = analyze_files(directory=temp_output_dir, context=context)

        # All files should be analyzed
        assert len(results) == 150, "All files should be analyzed in chunks"
        assert len(errors) == 0, "Should have no errors"

    def test_mixed_size_files(self, temp_output_dir):
        """Test analyzing a mix of small and large files."""
        # Create small file
        small_file = temp_output_dir / "small.py"
        small_file.write_text('"""Small module."""\n\ndef small_func():\n    return True\n')

        # Create medium file (~100KB)
        medium_file = temp_output_dir / "medium.py"
        medium_content = '"""Medium module."""\n' + ("# Comment\n" * 2000)
        medium_file.write_text(medium_content)

        # Create large file (~1.5MB)
        large_file = temp_output_dir / "large.py"
        large_content = '"""Large module."""\n' + ("# Comment line\n" * 30000)
        large_file.write_text(large_content)

        context = AnalysisContext.create(use_streaming=True)

        results, errors = analyze_files(directory=temp_output_dir, context=context)

        # All files should be analyzed
        assert len(results) == 3, "Should analyze all three files"
        assert len(errors) == 0, "Should have no errors"

        # Verify each file
        results_by_name = {Path(r.filepath).name: r for r in results}

        assert "small.py" in results_by_name
        assert "medium.py" in results_by_name
        assert "large.py" in results_by_name

    def test_large_file_with_output(self, large_file_dir, temp_output_dir):
        """Test that large files can be saved to output directory."""
        large_file = large_file_dir / "large_file.py"

        context = AnalysisContext.create(
            output_dir=str(temp_output_dir),
            use_streaming=True,
        )

        result = analyze_file(str(large_file), context)

        # Verify output file was created
        output_file = temp_output_dir / "large_file.py.json"
        assert output_file.exists(), "Output file should be created"

        # Verify output is valid JSON
        import json
        with open(output_file, "r") as f:
            data = json.load(f)
            assert "filepath" in data
            assert "classes" in data
            assert len(data["classes"]) > 0

    def test_very_long_single_line(self, temp_output_dir):
        """Test handling of files with extremely long single lines."""
        long_line_file = temp_output_dir / "long_line.py"

        # Create a file with a 500KB single line
        long_string = "x" * 500000
        content = f'"""Module."""\n\nLONG_VAR = "{long_string}"\n'
        long_line_file.write_text(content)

        context = AnalysisContext.create(use_streaming=True)

        # Should not crash
        result = analyze_file(str(long_line_file), context)
        assert result is not None, "Should handle very long lines"

    def test_many_classes_in_large_file(self, large_file_dir):
        """Test extraction of many classes from large file."""
        large_file = large_file_dir / "large_file.py"

        context = AnalysisContext.create(use_streaming=True)
        result = analyze_file(str(large_file), context)

        # Should extract many classes (file has repeated class definitions)
        assert len(result.classes) >= 20, f"Should extract many classes, got {len(result.classes)}"

        # Verify classes have proper structure
        for cls in result.classes[:5]:  # Check first 5
            assert cls.name is not None, "Class should have a name"
            assert cls.methods is not None, "Class should have methods list"

    @pytest.mark.slow
    @pytest.mark.integration
    def test_streaming_doesnt_affect_accuracy(self, temp_output_dir):
        """Test that streaming produces same results as non-streaming."""
        # Create a file that's just above the streaming threshold
        test_file = temp_output_dir / "test.py"
        content = '"""Test module."""\n\n'
        content += 'class TestClass:\n'
        content += '    """Test class."""\n\n'
        content += '    def method1(self):\n'
        content += '        """Method 1."""\n'
        content += '        return 1\n\n'
        content += '    def method2(self):\n'
        content += '        """Method 2."""\n'
        content += '        return 2\n\n'
        # Pad to exceed threshold
        content += '# ' + ('x' * 1024 * 1024) + '\n'
        test_file.write_text(content)

        # Analyze with streaming
        context_streaming = AnalysisContext.create(use_streaming=True)
        result_streaming = analyze_file(str(test_file), context_streaming)

        # Analyze without streaming
        context_no_streaming = AnalysisContext.create(use_streaming=False)
        result_no_streaming = analyze_file(str(test_file), context_no_streaming)

        # Results should be equivalent
        assert len(result_streaming.classes) == len(result_no_streaming.classes)
        assert result_streaming.classes[0].name == result_no_streaming.classes[0].name
        assert len(result_streaming.classes[0].methods) == len(result_no_streaming.classes[0].methods)
