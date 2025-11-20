"""
Tests for BehavioralAnalysisExtractor - Basic functionality.

This module tests core behavioral metrics including:
- Git repository detection
- File churn calculation
- Contributor counting
- File age calculation
- Hotspot score calculation
- Error handling
"""

from unittest.mock import patch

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
            "",
            [],
            [],
            None,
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
