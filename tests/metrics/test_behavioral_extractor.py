"""
Tests for BehavioralAnalysisExtractor.

This module tests behavioral code analysis metrics that combine git history
with static analysis to identify hotspots, knowledge distribution, and
temporal patterns.

Tests cover:
- Git repository detection and graceful fallbacks
- File churn calculation (commit counting)
- Contributor counting (unique authors)
- File age calculation (days since first commit)
- Hotspot score calculation (complexity × churn)
- Error handling for non-git projects
- Edge cases (no commits, single contributor, new files)
"""

from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from typing import List, Optional

import pytest

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.metrics.extractors.behavioral import BehavioralAnalysisExtractor


class TestBehavioralAnalysisExtractor:
    """Test suite for BehavioralAnalysisExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = BehavioralAnalysisExtractor()
        self.context = {
            "file_path": "/repo/src/module.py",
            "project_root": "/repo",
            "metrics": {"avg_cognitive_complexity": 10},
        }

    def test_extractor_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "behavioral_analysis"
        assert self.extractor.depends_on == ["cognitive"]

    def test_empty_context(self):
        """Test extraction with no context returns empty metrics."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result == {
            "file_churn_6months": 0,
            "contributor_count": 0,
            "file_age_days": 0,
            "commits_last_30days": 0,
            "hotspot_score": 0.0,
            "temporal_coupling_pairs": 0,
        }

    def test_missing_file_path(self):
        """Test extraction with missing file_path returns empty metrics."""
        context = {"project_root": "/repo"}

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["file_churn_6months"] == 0
        assert result["contributor_count"] == 0

    def test_missing_project_root(self):
        """Test extraction with missing project_root returns empty metrics."""
        context = {"file_path": "/repo/file.py"}

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["file_churn_6months"] == 0

    @patch("code_analysis.metrics.extractors.behavioral.is_git_repo")
    def test_non_git_repo(self, mock_is_git_repo):
        """Test extraction for non-git repository returns zeros."""
        mock_is_git_repo.return_value = False

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=self.context,
        )

        mock_is_git_repo.assert_called_once_with("/repo")
        assert result["file_churn_6months"] == 0
        assert result["contributor_count"] == 0
        assert result["file_age_days"] == 0
        assert result["commits_last_30days"] == 0
        assert result["hotspot_score"] == 0.0

    @patch("code_analysis.metrics.extractors.behavioral.is_git_repo")
    @patch("code_analysis.metrics.extractors.behavioral.get_file_churn")
    @patch("code_analysis.metrics.extractors.behavioral.get_contributor_count")
    @patch("code_analysis.metrics.extractors.behavioral.get_file_age_days")
    @patch("code_analysis.metrics.extractors.behavioral.count_recent_commits")
    def test_successful_extraction(
        self,
        mock_recent_commits,
        mock_age,
        mock_contributors,
        mock_churn,
        mock_is_git_repo,
    ):
        """Test successful extraction with all git metrics."""
        mock_is_git_repo.return_value = True
        mock_churn.return_value = 23
        mock_contributors.return_value = 5
        mock_age.return_value = 365
        mock_recent_commits.return_value = 8

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=self.context,
        )

        # Verify git functions called with correct args
        mock_churn.assert_called_once_with("/repo/src/module.py", "/repo", months=6)
        mock_contributors.assert_called_once_with("/repo/src/module.py", "/repo")
        mock_age.assert_called_once_with("/repo/src/module.py", "/repo")
        mock_recent_commits.assert_called_once_with("/repo/src/module.py", "/repo", days=30)

        # Verify metrics
        assert result["file_churn_6months"] == 23
        assert result["contributor_count"] == 5
        assert result["file_age_days"] == 365
        assert result["commits_last_30days"] == 8
        assert isinstance(result["hotspot_score"], float)

    @patch("code_analysis.metrics.extractors.behavioral.is_git_repo")
    @patch("code_analysis.metrics.extractors.behavioral.get_file_churn")
    @patch("code_analysis.metrics.extractors.behavioral.get_contributor_count")
    @patch("code_analysis.metrics.extractors.behavioral.get_file_age_days")
    @patch("code_analysis.metrics.extractors.behavioral.count_recent_commits")
    def test_new_file_no_commits(
        self,
        mock_recent_commits,
        mock_age,
        mock_contributors,
        mock_churn,
        mock_is_git_repo,
    ):
        """Test extraction for newly added file with no commit history."""
        mock_is_git_repo.return_value = True
        mock_churn.return_value = 0
        mock_contributors.return_value = 0
        mock_age.return_value = 0
        mock_recent_commits.return_value = 0

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=self.context,
        )

        assert result["file_churn_6months"] == 0
        assert result["contributor_count"] == 0
        assert result["file_age_days"] == 0
        assert result["commits_last_30days"] == 0
        assert result["hotspot_score"] == 0.0

    def test_hotspot_calculation_low_complexity_low_churn(self):
        """Test hotspot score with low complexity and low churn (stable code)."""
        context = {
            "file_path": "/repo/stable.py",
            "project_root": "/repo",
            "metrics": {"avg_cognitive_complexity": 5},  # Low complexity
        }

        churn = 2  # Low churn
        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # Expected: (5/50) * (2/100) * 100 = 0.1 * 0.02 * 100 = 0.2
        assert hotspot == 0.2

    def test_hotspot_calculation_high_complexity_low_churn(self):
        """Test hotspot score with high complexity but low churn (legacy code)."""
        context = {
            "file_path": "/repo/legacy.py",
            "project_root": "/repo",
            "metrics": {"avg_cognitive_complexity": 40},  # High complexity
        }

        churn = 3  # Low churn
        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # Expected: (40/50) * (3/100) * 100 = 0.8 * 0.03 * 100 = 2.4
        assert hotspot == 2.4

    def test_hotspot_calculation_low_complexity_high_churn(self):
        """Test hotspot score with low complexity but high churn (active development)."""
        context = {
            "file_path": "/repo/active.py",
            "project_root": "/repo",
            "metrics": {"avg_cognitive_complexity": 3},  # Low complexity
        }

        churn = 80  # High churn
        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # Expected: (3/50) * (80/100) * 100 = 0.06 * 0.8 * 100 = 4.8
        assert hotspot == 4.8

    def test_hotspot_calculation_high_complexity_high_churn(self):
        """Test hotspot score with high complexity and high churn (CRITICAL HOTSPOT)."""
        context = {
            "file_path": "/repo/hotspot.py",
            "project_root": "/repo",
            "metrics": {"avg_cognitive_complexity": 45},  # High complexity
        }

        churn = 95  # High churn
        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # Expected: (45/50) * (95/100) * 100 = 0.9 * 0.95 * 100 = 85.5
        assert hotspot == 85.5

    def test_hotspot_calculation_extreme_complexity(self):
        """Test hotspot score with extremely high complexity (capped at 1.0)."""
        context = {
            "file_path": "/repo/extreme.py",
            "project_root": "/repo",
            "metrics": {"avg_cognitive_complexity": 150},  # Extreme complexity
        }

        churn = 50
        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # Complexity normalized to 1.0 (min(150/50, 1.0) = 1.0)
        # Expected: 1.0 * (50/100) * 100 = 1.0 * 0.5 * 100 = 50.0
        assert hotspot == 50.0

    def test_hotspot_calculation_extreme_churn(self):
        """Test hotspot score with extremely high churn (capped at 1.0)."""
        context = {
            "file_path": "/repo/churned.py",
            "project_root": "/repo",
            "metrics": {"avg_cognitive_complexity": 25},
        }

        churn = 200  # Extreme churn
        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # Churn normalized to 1.0 (min(200/100, 1.0) = 1.0)
        # Expected: (25/50) * 1.0 * 100 = 0.5 * 1.0 * 100 = 50.0
        assert hotspot == 50.0

    def test_hotspot_calculation_no_cognitive_complexity(self):
        """Test hotspot score when cognitive complexity is missing from context."""
        context = {
            "file_path": "/repo/file.py",
            "project_root": "/repo",
            "metrics": {},  # No cognitive_complexity
        }

        churn = 30
        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # Without cognitive complexity, should default to 0
        # Expected: (0/50) * (30/100) * 100 = 0
        assert hotspot == 0.0

    def test_hotspot_calculation_no_metrics_in_context(self):
        """Test hotspot score when metrics dict is missing entirely."""
        context = {
            "file_path": "/repo/file.py",
            "project_root": "/repo",
            # No metrics key
        }

        churn = 30
        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # Should handle missing metrics gracefully
        assert hotspot == 0.0

    def test_hotspot_score_boundary_values(self):
        """Test hotspot score at exact boundary values."""
        # Score = 0 (minimum)
        context = {"metrics": {"avg_cognitive_complexity": 0}}
        assert self.extractor._calculate_hotspot_score(0, context) == 0.0

        # Score = 100 (maximum)
        context = {"metrics": {"avg_cognitive_complexity": 50}}
        hotspot = self.extractor._calculate_hotspot_score(100, context)
        assert hotspot == 100.0

        # Score = 30 (watch threshold)
        context = {"metrics": {"avg_cognitive_complexity": 25}}
        hotspot = self.extractor._calculate_hotspot_score(60, context)
        # (25/50) * (60/100) * 100 = 0.5 * 0.6 * 100 = 30.0
        assert hotspot == 30.0

        # Score = 70 (refactor threshold)
        context = {"metrics": {"avg_cognitive_complexity": 35}}
        hotspot = self.extractor._calculate_hotspot_score(100, context)
        # (35/50) * (100/100) * 100 = 0.7 * 1.0 * 100 = 70.0
        assert hotspot == 70.0

    def test_empty_metrics_structure(self):
        """Test _empty_metrics returns correct structure."""
        empty = self.extractor._empty_metrics()

        assert empty == {
            "file_churn_6months": 0,
            "contributor_count": 0,
            "file_age_days": 0,
            "commits_last_30days": 0,
            "hotspot_score": 0.0,
            "temporal_coupling_pairs": 0,
        }

    @patch("code_analysis.metrics.extractors.behavioral.is_git_repo")
    @patch("code_analysis.metrics.extractors.behavioral.get_file_churn")
    @patch("code_analysis.metrics.extractors.behavioral.get_contributor_count")
    @patch("code_analysis.metrics.extractors.behavioral.get_file_age_days")
    @patch("code_analysis.metrics.extractors.behavioral.count_recent_commits")
    def test_hotspot_score_included_in_extraction(
        self,
        mock_recent_commits,
        mock_age,
        mock_contributors,
        mock_churn,
        mock_is_git_repo,
    ):
        """Test that hotspot score is calculated and included in results."""
        mock_is_git_repo.return_value = True
        mock_churn.return_value = 50
        mock_contributors.return_value = 3
        mock_age.return_value = 730
        mock_recent_commits.return_value = 12

        context = {
            "file_path": "/repo/src/module.py",
            "project_root": "/repo",
            "metrics": {"avg_cognitive_complexity": 20},
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Verify hotspot score calculated
        # (20/50) * (50/100) * 100 = 0.4 * 0.5 * 100 = 20.0
        assert result["hotspot_score"] == 20.0

    @patch("code_analysis.metrics.extractors.behavioral.is_git_repo")
    @patch("code_analysis.metrics.extractors.behavioral.get_file_churn")
    @patch("code_analysis.metrics.extractors.behavioral.get_contributor_count")
    @patch("code_analysis.metrics.extractors.behavioral.get_file_age_days")
    @patch("code_analysis.metrics.extractors.behavioral.count_recent_commits")
    def test_git_command_failures_return_zeros(
        self,
        mock_recent_commits,
        mock_age,
        mock_contributors,
        mock_churn,
        mock_is_git_repo,
    ):
        """Test that git command failures return 0 (graceful degradation)."""
        mock_is_git_repo.return_value = True
        # Simulate git command failures
        mock_churn.return_value = 0
        mock_contributors.return_value = 0
        mock_age.return_value = 0
        mock_recent_commits.return_value = 0

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=self.context,
        )

        assert result["file_churn_6months"] == 0
        assert result["contributor_count"] == 0
        assert result["file_age_days"] == 0
        assert result["commits_last_30days"] == 0

    def test_hotspot_score_rounding(self):
        """Test that hotspot score is rounded to 2 decimal places."""
        context = {"metrics": {"avg_cognitive_complexity": 13}}
        churn = 37

        hotspot = self.extractor._calculate_hotspot_score(churn, context)

        # (13/50) * (37/100) * 100 = 0.26 * 0.37 * 100 = 9.62
        assert hotspot == 9.62
        assert isinstance(hotspot, float)


class TestBehavioralExtractorIntegration:
    """Integration tests for BehavioralAnalysisExtractor with real git scenarios."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = BehavioralAnalysisExtractor()

    @patch("code_analysis.metrics.extractors.behavioral.is_git_repo")
    def test_integration_full_workflow_git_repo(self, mock_is_git_repo):
        """Test complete workflow for git repository with mocked git functions."""
        mock_is_git_repo.return_value = True

        with patch("code_analysis.metrics.extractors.behavioral.get_file_churn") as mock_churn, \
             patch("code_analysis.metrics.extractors.behavioral.get_contributor_count") as mock_contributors, \
             patch("code_analysis.metrics.extractors.behavioral.get_file_age_days") as mock_age, \
             patch("code_analysis.metrics.extractors.behavioral.count_recent_commits") as mock_recent:

            mock_churn.return_value = 15
            mock_contributors.return_value = 4
            mock_age.return_value = 180
            mock_recent.return_value = 6

            context = {
                "file_path": "/repo/src/module.py",
                "project_root": "/repo",
                "metrics": {"avg_cognitive_complexity": 12},
            }

            result = self.extractor.extract(
                code="def foo(): pass",
                classes=[],
                functions=[],
                ast_root=None,
                context=context,
            )

            assert result["file_churn_6months"] == 15
            assert result["contributor_count"] == 4
            assert result["file_age_days"] == 180
            assert result["commits_last_30days"] == 6
            # (12/50) * (15/100) * 100 = 0.24 * 0.15 * 100 = 3.6
            assert result["hotspot_score"] == 3.6

    @patch("code_analysis.metrics.extractors.behavioral.is_git_repo")
    def test_integration_full_workflow_non_git(self, mock_is_git_repo):
        """Test complete workflow for non-git project (all zeros)."""
        mock_is_git_repo.return_value = False

        context = {
            "file_path": "/tmp/script.py",
            "project_root": "/tmp",
            "metrics": {"avg_cognitive_complexity": 25},
        }

        result = self.extractor.extract(
            code="def bar(): pass",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # All metrics should be 0 for non-git projects
        assert result["file_churn_6months"] == 0
        assert result["contributor_count"] == 0
        assert result["file_age_days"] == 0
        assert result["commits_last_30days"] == 0
        assert result["hotspot_score"] == 0.0
        assert result["temporal_coupling_pairs"] == 0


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
