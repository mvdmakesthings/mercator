"""
Tests for BehavioralAnalysisExtractor - Temporal coupling detection.

This module tests temporal coupling analysis, which detects files
that are frequently changed together in commits.
"""

from unittest.mock import patch

import pytest

from code_analysis.metrics.extractors.behavioral import BehavioralAnalysisExtractor


class TestTemporalCoupling:
    """Test temporal coupling detection."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up test fixtures."""
        self.extractor = BehavioralAnalysisExtractor()
        # Clear cache before each test
        BehavioralAnalysisExtractor._temporal_coupling_cache.clear()

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_build_co_change_matrix_basic(
        self, mock_get_commits, mock_get_files
    ):
        """Test building co-change matrix from commit history."""
        # Mock commit history
        mock_get_commits.return_value = ["commit1", "commit2", "commit3"]

        # Mock files in each commit
        def files_side_effect(commit_hash, repo_root):
            if commit_hash == "commit1":
                return ["a.py", "b.py"]
            elif commit_hash == "commit2":
                return ["a.py", "b.py", "c.py"]
            else:  # commit3
                return ["b.py", "c.py"]

        mock_get_files.side_effect = files_side_effect

        matrix = self.extractor._build_co_change_matrix("/repo", months=6)

        # Expected pairs:
        # commit1: (a.py, b.py) -> 1
        # commit2: (a.py, b.py) -> 2, (a.py, c.py) -> 1, (b.py, c.py) -> 1
        # commit3: (b.py, c.py) -> 2
        assert matrix[("a.py", "b.py")] == 2
        assert matrix[("a.py", "c.py")] == 1
        assert matrix[("b.py", "c.py")] == 2

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_build_co_change_matrix_ignores_single_file_commits(
        self, mock_get_commits, mock_get_files
    ):
        """Test that commits with only 1 file are ignored."""
        mock_get_commits.return_value = ["commit1", "commit2"]
        mock_get_files.side_effect = [
            ["a.py"],  # commit1: single file, should be ignored
            ["b.py", "c.py"],  # commit2: two files, should be counted
        ]

        matrix = self.extractor._build_co_change_matrix("/repo")

        # Only commit2 should contribute
        assert ("b.py", "c.py") in matrix
        assert matrix[("b.py", "c.py")] == 1
        # a.py should not appear
        assert ("a.py", "b.py") not in matrix
        assert ("a.py", "c.py") not in matrix

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_build_co_change_matrix_ignores_bulk_commits(
        self, mock_get_commits, mock_get_files
    ):
        """Test that commits with >50 files are ignored (bulk changes)."""
        mock_get_commits.return_value = ["commit1", "commit2"]
        # commit1: 60 files (bulk change, should be ignored)
        bulk_files = [f"file{i}.py" for i in range(60)]
        mock_get_files.side_effect = [
            bulk_files,
            ["a.py", "b.py"],  # commit2: normal commit
        ]

        matrix = self.extractor._build_co_change_matrix("/repo")

        # Only commit2 should contribute
        assert ("a.py", "b.py") in matrix
        assert matrix[("a.py", "b.py")] == 1
        # Bulk commit pairs should not exist
        assert len(matrix) == 1

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_build_co_change_matrix_alphabetical_sorting(
        self, mock_get_commits, mock_get_files
    ):
        """Test that file pairs are sorted alphabetically for consistency."""
        mock_get_commits.return_value = ["commit1"]
        mock_get_files.return_value = ["z.py", "a.py", "m.py"]

        matrix = self.extractor._build_co_change_matrix("/repo")

        # All pairs should be sorted (file1 < file2 alphabetically)
        assert ("a.py", "m.py") in matrix
        assert ("a.py", "z.py") in matrix
        assert ("m.py", "z.py") in matrix
        # Reverse order should not exist
        assert ("m.py", "a.py") not in matrix
        assert ("z.py", "a.py") not in matrix

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_build_co_change_matrix_empty_history(
        self, mock_get_commits, mock_get_files
    ):
        """Test building matrix when no commits exist."""
        mock_get_commits.return_value = []

        matrix = self.extractor._build_co_change_matrix("/repo")

        assert matrix == {}
        mock_get_files.assert_not_called()

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_detect_temporal_coupling_basic(
        self, mock_get_commits, mock_get_files
    ):
        """Test detecting temporal coupling with basic scenario."""
        # Create 15 commits where a.py and b.py change together
        mock_get_commits.return_value = [f"commit{i}" for i in range(15)]
        mock_get_files.return_value = ["a.py", "b.py"]

        result = self.extractor._detect_temporal_coupling("/repo", threshold=10)

        # Should find 1 pair with >= 10 co-changes
        assert result == 1

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_detect_temporal_coupling_multiple_pairs(
        self, mock_get_commits, mock_get_files
    ):
        """Test detecting multiple temporally coupled pairs."""
        # 15 commits with various file combinations
        mock_get_commits.return_value = [f"commit{i}" for i in range(20)]

        def files_side_effect(commit_hash, repo_root):
            commit_num = int(commit_hash.replace("commit", ""))
            if commit_num < 12:
                return ["a.py", "b.py"]  # 12 co-changes
            elif commit_num < 18:
                return ["c.py", "d.py"]  # 6 co-changes
            else:
                return ["e.py", "f.py"]  # 2 co-changes

        mock_get_files.side_effect = files_side_effect

        result = self.extractor._detect_temporal_coupling("/repo", threshold=10)

        # Only (a.py, b.py) has >= 10 co-changes
        assert result == 1

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_detect_temporal_coupling_no_coupling(
        self, mock_get_commits, mock_get_files
    ):
        """Test when no temporal coupling exists."""
        mock_get_commits.return_value = ["commit1", "commit2"]
        mock_get_files.side_effect = [
            ["a.py", "b.py"],
            ["c.py", "d.py"],
        ]

        result = self.extractor._detect_temporal_coupling("/repo", threshold=10)

        # No pairs with >= 10 co-changes
        assert result == 0

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_detect_temporal_coupling_caching(
        self, mock_get_commits, mock_get_files
    ):
        """Test that temporal coupling results are cached."""
        mock_get_commits.return_value = ["commit1"]
        mock_get_files.return_value = ["a.py", "b.py"]

        # First call
        result1 = self.extractor._detect_temporal_coupling("/repo")
        # Second call (should use cache)
        result2 = self.extractor._detect_temporal_coupling("/repo")

        assert result1 == result2
        # get_commit_history should only be called once
        assert mock_get_commits.call_count == 1

    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_detect_temporal_coupling_error_handling(self, mock_get_commits):
        """Test that errors are handled gracefully."""
        # Simulate an error in git operations
        mock_get_commits.side_effect = RuntimeError("Git command failed")

        result = self.extractor._detect_temporal_coupling("/repo")

        # Should return 0 and cache the error
        assert result == 0
        assert self.extractor._temporal_coupling_cache["/repo"] == 0

    @patch("code_analysis.metrics.extractors.behavioral.get_files_in_commit")
    @patch("code_analysis.metrics.extractors.behavioral.get_commit_history")
    def test_detect_temporal_coupling_custom_threshold(
        self, mock_get_commits, mock_get_files
    ):
        """Test temporal coupling with custom threshold."""
        # Create scenario with pairs at different co-change levels
        mock_get_commits.return_value = [f"commit{i}" for i in range(25)]

        def files_side_effect(commit_hash, repo_root):
            commit_num = int(commit_hash.replace("commit", ""))
            if commit_num < 20:
                return ["a.py", "b.py"]  # 20 co-changes
            else:
                return ["c.py", "d.py"]  # 5 co-changes

        mock_get_files.side_effect = files_side_effect

        # With threshold=5, both pairs should count
        result_low = self.extractor._detect_temporal_coupling(
            "/repo_low", threshold=5
        )
        assert result_low == 2

        # Clear cache
        BehavioralAnalysisExtractor._temporal_coupling_cache.clear()

        # With threshold=15, only (a.py, b.py) should count
        result_high = self.extractor._detect_temporal_coupling(
            "/repo_high", threshold=15
        )
        assert result_high == 1

    @patch("code_analysis.metrics.extractors.behavioral.is_git_repo")
    def test_extract_includes_temporal_coupling(self, mock_is_git_repo):
        """Test that extract() includes temporal_coupling_pairs in result."""
        mock_is_git_repo.return_value = False

        context = {"file_path": "/tmp/test.py", "project_root": "/tmp"}

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Ensure temporal_coupling_pairs is in result
        assert "temporal_coupling_pairs" in result
        assert result["temporal_coupling_pairs"] == 0

    def test_empty_metrics_includes_temporal_coupling(self):
        """Test that _empty_metrics includes temporal_coupling_pairs."""
        result = self.extractor._empty_metrics()

        assert "temporal_coupling_pairs" in result
        assert result["temporal_coupling_pairs"] == 0
