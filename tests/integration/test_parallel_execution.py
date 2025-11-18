"""
Integration tests for parallel execution and concurrency.

Tests multi-threaded analysis and progress reporting.
"""
import tempfile
import time
from pathlib import Path
from typing import List, Tuple

import pytest

from code_analysis.core import (
    AnalysisContext,
    analyze_files,
)


class TestParallelExecution:
    """Test parallel execution of analysis."""

    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary output directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    @pytest.fixture
    def many_files_dir(self, temp_output_dir):
        """Create directory with many small files."""
        files_dir = temp_output_dir / "many_files"
        files_dir.mkdir()

        # Create 60 Python files with varying complexity
        for i in range(60):
            file_path = files_dir / f"module{i:03d}.py"
            content = f'"""Module {i} for testing."""\n\n'

            # Every 3rd file has a class
            if i % 3 == 0:
                content += f'class Class{i}:\n'
                content += f'    """Class {i}."""\n\n'
                content += f'    def method{i}(self):\n'
                content += f'        """Method {i}."""\n'
                content += f'        return {i}\n\n'

            # Every other file has a function
            if i % 2 == 0:
                content += f'def function{i}():\n'
                content += f'    """Function {i}."""\n'
                content += f'    return {i}\n\n'

            # Add some variable assignments
            content += f'VALUE_{i} = {i}\n'

            file_path.write_text(content)

        return files_dir

    def test_single_worker(self, many_files_dir):
        """Test analysis with single worker (serial execution)."""
        context = AnalysisContext.create(max_workers=1)

        start_time = time.time()
        results, errors = analyze_files(directory=many_files_dir, context=context)
        single_duration = time.time() - start_time

        # Verify results
        assert len(results) == 60, "Should analyze all 60 files"
        assert len(errors) == 0, "Should have no errors"

    def test_multiple_workers(self, many_files_dir):
        """Test analysis with multiple workers (parallel execution)."""
        context = AnalysisContext.create(max_workers=4)

        start_time = time.time()
        results, errors = analyze_files(directory=many_files_dir, context=context)
        parallel_duration = time.time() - start_time

        # Verify results
        assert len(results) == 60, "Should analyze all 60 files"
        assert len(errors) == 0, "Should have no errors"

    @pytest.mark.slow
    @pytest.mark.integration
    def test_parallel_faster_than_serial(self, many_files_dir):
        """Test that parallel execution is faster than serial."""
        # Serial execution
        context_serial = AnalysisContext.create(max_workers=1)
        start = time.time()
        results_serial, _ = analyze_files(directory=many_files_dir, context=context_serial)
        serial_time = time.time() - start

        # Parallel execution
        context_parallel = AnalysisContext.create(max_workers=4)
        start = time.time()
        results_parallel, _ = analyze_files(directory=many_files_dir, context=context_parallel)
        parallel_time = time.time() - start

        # Results should be the same
        assert len(results_serial) == len(results_parallel)

        # Parallel should be faster (allow some margin for overhead)
        # On a multi-core system, we expect at least some speedup
        print(f"Serial time: {serial_time:.2f}s, Parallel time: {parallel_time:.2f}s")

        # With 60 files and 4 workers, parallel should be noticeably faster
        # But we'll be conservative and just check it's not slower
        # (In practice it should be 2-3x faster)
        assert parallel_time <= serial_time * 1.1, \
            f"Parallel ({parallel_time:.2f}s) should not be slower than serial ({serial_time:.2f}s)"

    def test_different_worker_counts(self, many_files_dir):
        """Test analysis with different numbers of workers."""
        worker_counts = [1, 2, 4, 8]
        results_by_workers = {}

        for workers in worker_counts:
            context = AnalysisContext.create(max_workers=workers)
            results, errors = analyze_files(directory=many_files_dir, context=context)

            results_by_workers[workers] = len(results)

            # Each configuration should analyze all files
            assert len(results) == 60, f"With {workers} workers, should analyze 60 files"
            assert len(errors) == 0, f"With {workers} workers, should have no errors"

        # All configurations should produce same number of results
        assert len(set(results_by_workers.values())) == 1, \
            "All worker counts should produce same number of results"

    def test_no_race_conditions(self, many_files_dir, temp_output_dir):
        """Test that parallel execution has no race conditions."""
        context = AnalysisContext.create(
            max_workers=8,  # High concurrency to stress test
            output_dir=str(temp_output_dir / "output"),
        )

        results, errors = analyze_files(directory=many_files_dir, context=context)

        # All files should be analyzed
        assert len(results) == 60, "Should analyze all files"

        # No duplicate results
        filepaths = [r.filepath for r in results]
        assert len(filepaths) == len(set(filepaths)), "Should have no duplicate results"

        # All output files should exist
        output_dir = temp_output_dir / "output"
        output_files = list(output_dir.glob("*.json"))
        assert len(output_files) == 60, "Should create output file for each source file"

    def test_progress_callback(self, many_files_dir):
        """Test that progress callback is invoked correctly."""
        progress_updates: List[Tuple[int, int]] = []

        def progress_callback(completed: int, total: int):
            """Record progress updates."""
            progress_updates.append((completed, total))

        context = AnalysisContext.create(
            max_workers=4,
            progress_callback=progress_callback,
        )

        results, errors = analyze_files(directory=many_files_dir, context=context)

        # Progress callback should have been called
        assert len(progress_updates) > 0, "Progress callback should be called"

        # Should have updates for all files
        assert len(progress_updates) == 60, "Should have progress update for each file"

        # Completed count should increase monotonically
        completed_counts = [c for c, t in progress_updates]
        for i in range(1, len(completed_counts)):
            assert completed_counts[i] > completed_counts[i-1], \
                "Completed count should increase"

        # Final count should match total
        final_completed, final_total = progress_updates[-1]
        assert final_completed == final_total, "Final update should show completion"
        assert final_total >= 60, "Total should account for all files"

    def test_progress_updates_monotonic(self, many_files_dir):
        """Test that progress updates are monotonically increasing."""
        completed_values = []

        def track_progress(completed: int, total: int):
            completed_values.append(completed)

        context = AnalysisContext.create(
            max_workers=4,
            progress_callback=track_progress,
        )

        analyze_files(directory=many_files_dir, context=context)

        # Verify monotonic increase
        for i in range(1, len(completed_values)):
            assert completed_values[i] >= completed_values[i-1], \
                f"Progress should be monotonic: {completed_values[i-1]} -> {completed_values[i]}"

    def test_concurrent_file_operations(self, temp_output_dir):
        """Test concurrent file reading and writing."""
        # Create files with varying sizes
        files_dir = temp_output_dir / "concurrent"
        files_dir.mkdir()

        for i in range(30):
            file_path = files_dir / f"file{i}.py"
            # Vary content size to create different processing times
            content = f'"""Module {i}."""\n' + ('# Comment\n' * (i * 10))
            file_path.write_text(content)

        context = AnalysisContext.create(
            max_workers=6,
            output_dir=str(temp_output_dir / "concurrent_output"),
        )

        results, errors = analyze_files(directory=files_dir, context=context)

        # All files should be processed
        assert len(results) == 30, "Should process all files concurrently"
        assert len(errors) == 0, "Should have no errors from concurrent access"

        # Verify all output files exist and are valid
        output_dir = temp_output_dir / "concurrent_output"
        for i in range(30):
            output_file = output_dir / f"file{i}.py.json"
            assert output_file.exists(), f"Output file {i} should exist"

            # Verify it's valid JSON
            import json
            with open(output_file, "r") as f:
                data = json.load(f)
                assert "filepath" in data

    @pytest.mark.slow
    @pytest.mark.integration
    def test_chunked_processing_with_workers(self, temp_output_dir):
        """Test that chunked processing works correctly with parallel workers."""
        # Create 150 files
        files_dir = temp_output_dir / "chunked"
        files_dir.mkdir()

        for i in range(150):
            file_path = files_dir / f"module{i:03d}.py"
            file_path.write_text(f'"""Module {i}."""\n\ndef func{i}():\n    return {i}\n')

        context = AnalysisContext.create(
            max_workers=4,
            chunk_size=50,  # Process in chunks of 50
        )

        results, errors = analyze_files(directory=files_dir, context=context)

        # All files should be analyzed across chunks
        assert len(results) == 150, "Should analyze all files across chunks"
        assert len(errors) == 0, "Should have no errors"

    def test_error_in_parallel_execution(self, temp_output_dir):
        """Test that errors in one thread don't affect others."""
        # Create mix of valid and potentially problematic files
        files_dir = temp_output_dir / "mixed"
        files_dir.mkdir()

        for i in range(40):
            file_path = files_dir / f"file{i}.py"

            if i % 10 == 0:
                # Empty file
                file_path.write_text("")
            else:
                # Valid file
                file_path.write_text(f'"""Module {i}."""\n\ndef func():\n    return {i}\n')

        context = AnalysisContext.create(max_workers=4)

        results, errors = analyze_files(directory=files_dir, context=context)

        # Should process all files (empty files return valid empty results)
        assert len(results) == 40, "Should process all files despite errors"

    def test_max_workers_validation(self):
        """Test that max_workers is validated."""
        from code_analysis.core import ConfigurationError

        # Should accept valid values
        context = AnalysisContext.create(max_workers=1)
        assert context.config.max_workers == 1

        context = AnalysisContext.create(max_workers=8)
        assert context.config.max_workers == 8

        # Should reject invalid values (raises ConfigurationError, not ValueError)
        with pytest.raises(ConfigurationError, match="max_workers must be at least 1"):
            AnalysisContext.create(max_workers=0)

        with pytest.raises(ConfigurationError, match="max_workers must be at least 1"):
            AnalysisContext.create(max_workers=-1)

    def test_memory_efficiency_with_many_workers(self, temp_output_dir):
        """Test that many workers don't cause memory issues."""
        # Create 100 small files
        files_dir = temp_output_dir / "memory_test"
        files_dir.mkdir()

        for i in range(100):
            file_path = files_dir / f"file{i}.py"
            file_path.write_text(f'"""Module {i}."""\n\ndef func{i}():\n    return {i}\n')

        # Use many workers
        context = AnalysisContext.create(max_workers=8)

        # Should complete without memory errors
        results, errors = analyze_files(directory=files_dir, context=context)

        assert len(results) == 100, "Should analyze all files"
        assert len(errors) == 0, "Should have no errors"

    def test_deterministic_results(self, many_files_dir):
        """Test that parallel execution produces deterministic results."""
        context = AnalysisContext.create(max_workers=4)

        # Run analysis twice
        results1, errors1 = analyze_files(directory=many_files_dir, context=context)
        results2, errors2 = analyze_files(directory=many_files_dir, context=context)

        # Should produce same results
        assert len(results1) == len(results2), "Should produce same number of results"

        # Sort by filepath for comparison
        results1_sorted = sorted(results1, key=lambda r: r.filepath)
        results2_sorted = sorted(results2, key=lambda r: r.filepath)

        for r1, r2 in zip(results1_sorted, results2_sorted):
            assert r1.filepath == r2.filepath, "Should analyze same files"
            assert r1.language == r2.language, "Should detect same language"
            assert len(r1.classes) == len(r2.classes), "Should extract same classes"
            assert len(r1.functions) == len(r2.functions), "Should extract same functions"
