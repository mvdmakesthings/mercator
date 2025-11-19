"""
Tests for BehavioralAnalysisExtractor - Integration tests.

This module tests integration scenarios with real git scenarios.
"""

from unittest.mock import patch

from code_analysis.metrics.extractors.behavioral import BehavioralAnalysisExtractor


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
