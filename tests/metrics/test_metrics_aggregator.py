"""
Tests for MetricsAggregator.

This module tests metrics aggregation across files, including
different aggregation strategies and statistical distributions.
"""

from unittest.mock import Mock, patch

from code_analysis.metrics.aggregator import MetricsAggregator


class TestMetricsAggregator:
    """Test suite for MetricsAggregator."""

    def setup_method(self):
        """Set up test fixtures."""
        self.aggregator = MetricsAggregator()

    def test_aggregate_empty_list(self):
        """Test aggregating empty file metrics list."""
        result = self.aggregator.aggregate([])

        assert result["metrics"] == {}
        assert result["distributions"] == {}

    def test_aggregate_single_file(self):
        """Test aggregating metrics from a single file."""
        file_metrics = [
            {"filepath": "test.py", "loc": 100, "cyclomatic_complexity": 5}
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Should have aggregated metrics
        assert "loc" in str(result["metrics"])  # Could be total_loc, avg_loc, etc.
        # With single file, no distributions (need >1 value per metric)
        assert result["distributions"] == {}

    def test_aggregate_multiple_files_total_metrics(self):
        """Test aggregating total-type metrics (e.g., LOC)."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100, "sloc": 80},
            {"filepath": "b.py", "loc": 200, "sloc": 160},
            {"filepath": "c.py", "loc": 150, "sloc": 120},
        ]

        result = self.aggregator.aggregate(file_metrics)

        # LOC is a total metric - should have total and average
        assert result["metrics"]["total_loc"] == 450  # 100 + 200 + 150
        assert result["metrics"]["avg_loc"] == 150.0  # 450 / 3

    def test_aggregate_multiple_files_average_metrics(self):
        """Test aggregating average-type metrics."""
        # Create a mock config that marks a metric as "average" type
        mock_config = Mock()
        mock_config.metrics = {
            "cyclomatic_complexity": Mock(type="average")
        }

        with patch.object(self.aggregator.config_loader, "load", return_value=mock_config):
            file_metrics = [
                {"filepath": "a.py", "cyclomatic_complexity": 5},
                {"filepath": "b.py", "cyclomatic_complexity": 10},
                {"filepath": "c.py", "cyclomatic_complexity": 15},
            ]

            result = self.aggregator.aggregate(file_metrics)

            # Average metrics: should take mean
            assert result["metrics"]["cyclomatic_complexity"] == 10.0

    def test_aggregate_max_prefixed_metrics(self):
        """Test aggregating metrics with 'max_' prefix."""
        file_metrics = [
            {"filepath": "a.py", "max_complexity": 8},
            {"filepath": "b.py", "max_complexity": 12},
            {"filepath": "c.py", "max_complexity": 6},
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Max metrics: should take maximum
        assert result["metrics"]["max_complexity"] == 12

    def test_aggregate_min_prefixed_metrics(self):
        """Test aggregating metrics with 'min_' prefix."""
        file_metrics = [
            {"filepath": "a.py", "min_value": 3},
            {"filepath": "b.py", "min_value": 1},
            {"filepath": "c.py", "min_value": 2},
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Min metrics: should take minimum
        assert result["metrics"]["min_value"] == 1

    def test_aggregate_percentage_metrics(self):
        """Test aggregating percentage-type metrics."""
        mock_config = Mock()
        mock_config.metrics = {
            "test_coverage": Mock(type="percentage")
        }

        with patch.object(self.aggregator.config_loader, "load", return_value=mock_config):
            file_metrics = [
                {"filepath": "a.py", "test_coverage": 80.0},  # 80 tests passed / 100 total
                {"filepath": "b.py", "test_coverage": 90.0},  # 90 tests passed / 100 total
                {"filepath": "c.py", "test_coverage": 70.0},  # 70 tests passed / 100 total
            ]

            result = self.aggregator.aggregate(file_metrics)

            # Percentage metrics without component totals: falls back to simple mean
            # With component tracking, would be: (80 + 90 + 70) / (100 + 100 + 100) = 80%
            # Without component tracking, uses simple mean: (80 + 90 + 70) / 3 = 80%
            # (In this specific case, both methods give same result)
            assert result["metrics"]["test_coverage"] == 80.0

    def test_aggregate_density_suffix_metrics(self):
        """Test aggregating metrics with '_density' suffix."""
        # Test the fix: comment_density should be recalculated from totals
        # File A: 50% = 100 comments / 200 total lines
        # File B: 0% = 0 comments / 100 total lines
        # WRONG (simple mean): (50 + 0) / 2 = 25%
        # CORRECT (recalculated): (100 + 0) / (200 + 100) × 100 = 33.33%
        file_metrics = [
            {
                "filepath": "a.py",
                "comment_density": 50.0,
                "comment_lines": 100,
                "total_lines": 200,
            },
            {
                "filepath": "b.py",
                "comment_density": 0.0,
                "comment_lines": 0,
                "total_lines": 100,
            },
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Verify aggregated totals were created
        assert result["metrics"]["total_comment_lines"] == 100
        assert result["metrics"]["total_total_lines"] == 300

        # Density should be recalculated from totals, not simple mean
        # (100 + 0) / (200 + 100) = 33.33%
        assert round(result["metrics"]["comment_density"], 2) == 33.33

    def test_aggregate_default_strategy(self):
        """Test default aggregation strategy for unknown metric types."""
        file_metrics = [
            {"filepath": "a.py", "custom_metric": 10},
            {"filepath": "b.py", "custom_metric": 20},
            {"filepath": "c.py", "custom_metric": 30},
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Default: provide sum, average, max, min
        assert result["metrics"]["total_custom_metric"] == 60
        assert result["metrics"]["avg_custom_metric"] == 20.0
        assert result["metrics"]["max_custom_metric"] == 30
        assert result["metrics"]["min_custom_metric"] == 10

    def test_aggregate_skips_non_numeric_values(self):
        """Test that non-numeric values are skipped during aggregation."""
        file_metrics = [
            {
                "filepath": "a.py",
                "loc": 100,
                "per_class_complexity": {"ClassA": 10},  # Non-numeric
                "description": "Test file",  # Non-numeric
            },
            {
                "filepath": "b.py",
                "loc": 200,
                "per_class_complexity": {"ClassB": 20},
            },
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Should only aggregate numeric metrics
        assert "total_loc" in result["metrics"]
        assert "per_class_complexity" not in result["metrics"]
        assert "description" not in result["metrics"]

    def test_aggregate_distributions_calculated(self):
        """Test that statistical distributions are calculated."""
        file_metrics = [
            {"filepath": "a.py", "loc": 100},
            {"filepath": "b.py", "loc": 200},
            {"filepath": "c.py", "loc": 150},
            {"filepath": "d.py", "loc": 250},
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Should have distribution for loc
        assert "loc" in result["distributions"]
        dist = result["distributions"]["loc"]

        assert dist.metric_name == "loc"
        assert dist.min == 100
        assert dist.max == 250
        assert dist.mean == 175.0
        assert dist.median == 175.0
        assert dist.p75 > dist.median
        assert dist.p90 > dist.p75
        assert dist.p95 > dist.p90
        assert dist.std_dev > 0

    def test_aggregate_config_load_failure(self):
        """Test aggregation when config loading fails."""
        with patch.object(self.aggregator.config_loader, "load", side_effect=RuntimeError("Config error")):
            file_metrics = [
                {"filepath": "a.py", "loc": 100},
                {"filepath": "b.py", "loc": 200},
            ]

            result = self.aggregator.aggregate(file_metrics)

            # Should still aggregate using defaults
            assert "total_loc" in result["metrics"]
            assert result["metrics"]["total_loc"] == 300

    def test_percentile_calculation(self):
        """Test _percentile() calculation method."""
        values = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]

        p50 = self.aggregator._percentile(values, 50)  # Median
        assert p50 == 55.0  # Interpolated between 50 and 60

        p75 = self.aggregator._percentile(values, 75)
        assert p75 == 77.5  # Interpolated between 70 and 80

        p90 = self.aggregator._percentile(values, 90)
        assert p90 == 91.0

    def test_percentile_with_empty_list(self):
        """Test _percentile() with empty list."""
        result = self.aggregator._percentile([], 50)
        assert result == 0.0

    def test_percentile_with_single_value(self):
        """Test _percentile() with single value."""
        result = self.aggregator._percentile([42], 75)
        assert result == 42

    def test_aggregate_by_directory(self):
        """Test aggregating metrics grouped by directory."""
        file_metrics = [
            {"filepath": "src/a.py", "loc": 100},
            {"filepath": "src/b.py", "loc": 200},
            {"filepath": "tests/test_a.py", "loc": 50},
            {"filepath": "tests/test_b.py", "loc": 75},
        ]

        result = self.aggregator.aggregate_by_directory(file_metrics)

        # Should have separate aggregations for src and tests
        assert "src" in result
        assert "tests" in result

        # Check aggregated values
        src_metrics = result["src"]["metrics"]
        assert src_metrics["total_loc"] == 300  # 100 + 200

        tests_metrics = result["tests"]["metrics"]
        assert tests_metrics["total_loc"] == 125  # 50 + 75

    def test_aggregate_by_directory_missing_filepath(self):
        """Test aggregate_by_directory handles missing filepath."""
        file_metrics = [
            {"loc": 100},  # No filepath
            {"filepath": "src/a.py", "loc": 200},
        ]

        result = self.aggregator.aggregate_by_directory(file_metrics)

        # Should only include directory with valid filepath
        assert "src" in result
        assert len(result) == 1

    def test_compare_to_baseline(self):
        """Test comparing current metrics to baseline."""
        current = {
            "loc": 100,
            "cyclomatic_complexity": 15,
            "test_coverage": 85,
        }
        baseline = {
            "loc": 120,
            "cyclomatic_complexity": 20,
            "test_coverage": 80,
        }

        result = self.aggregator.compare_to_baseline(current, baseline)

        # LOC decreased
        assert result["loc"]["current"] == 100
        assert result["loc"]["baseline"] == 120
        assert result["loc"]["absolute_change"] == -20
        assert result["loc"]["percent_change"] < 0

        # Complexity decreased
        assert result["cyclomatic_complexity"]["absolute_change"] == -5

        # Coverage increased
        assert result["test_coverage"]["absolute_change"] == 5

    def test_compare_to_baseline_zero_baseline(self):
        """Test comparison when baseline value is zero."""
        current = {"loc": 100}
        baseline = {"loc": 0}

        result = self.aggregator.compare_to_baseline(current, baseline)

        # Should handle division by zero gracefully
        assert result["loc"]["percent_change"] == 0.0

    def test_compare_to_baseline_missing_metric(self):
        """Test comparison skips metrics not in baseline."""
        current = {"loc": 100, "new_metric": 50}
        baseline = {"loc": 120}

        result = self.aggregator.compare_to_baseline(current, baseline)

        # Should only compare metrics in both
        assert "loc" in result
        assert "new_metric" not in result

    def test_is_improvement_lower_is_better(self):
        """Test _is_improvement for 'lower is better' metrics."""
        # Mock config with lower_is_better (higherIsBetter=False)
        with patch.object(self.aggregator.config_loader, "get_metric_config") as mock_get:
            mock_config = Mock(higherIsBetter=False)
            mock_get.return_value = mock_config

            # Lower is better: current < baseline = improvement
            result = self.aggregator._is_improvement("complexity", 10, 15)
            assert result is True

            result = self.aggregator._is_improvement("complexity", 20, 15)
            assert result is False

    def test_is_improvement_higherIsBetter(self):
        """Test _is_improvement for 'higher is better' metrics."""
        # Mock config with higherIsBetter=True
        with patch.object(self.aggregator.config_loader, "get_metric_config") as mock_get:
            mock_config = Mock(higherIsBetter=True)
            mock_get.return_value = mock_config

            # Higher is better: current > baseline = improvement
            result = self.aggregator._is_improvement("coverage", 90, 80)
            assert result is True

            result = self.aggregator._is_improvement("coverage", 70, 80)
            assert result is False

    def test_is_improvement_no_config(self):
        """Test _is_improvement defaults to 'lower is better' when no config."""
        with patch.object(self.aggregator.config_loader, "get_metric_config", return_value=None):
            # No config: defaults to lower is better
            result = self.aggregator._is_improvement("unknown_metric", 10, 15)
            assert result is True

            result = self.aggregator._is_improvement("unknown_metric", 20, 15)
            assert result is False

    def test_recalculate_percentage_from_totals(self):
        """Test that percentage metrics are recalculated from totals, not averaged."""
        # Example demonstrating why simple mean is wrong:
        # File A: 50% comment density (100 comments / 200 lines)
        # File B: 0% comment density (0 comments / 100 lines)
        # WRONG: (50% + 0%) / 2 = 25%
        # CORRECT: (100 + 0) / (200 + 100) = 33.33%
        file_metrics = [
            {
                "filepath": "a.py",
                "comment_density": 50.0,  # 100 comments / 200 lines
                "comment_lines": 100,
                "total_lines": 200,
            },
            {
                "filepath": "b.py",
                "comment_density": 0.0,  # 0 comments / 100 lines
                "comment_lines": 0,
                "total_lines": 100,
            },
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Verify totals were aggregated correctly
        assert result["metrics"]["total_comment_lines"] == 100
        assert result["metrics"]["total_total_lines"] == 300

        # CRITICAL: Verify recalculation (not simple mean)
        # WRONG would be: 25.0 (simple mean)
        # CORRECT is: 33.33 (recalculated from totals)
        assert round(result["metrics"]["comment_density"], 2) == 33.33

    def test_recalculate_duplication_ratio(self):
        """Test duplication ratio recalculation from totals using loc (not sloc).

        After bugfix, duplication_ratio uses total_loc as denominator (not total_sloc)
        because duplicated_lines counts ALL instances of duplicated code, which can
        exceed sloc when the same code is duplicated many times.
        """
        # File A: 10% duplication (50 duplicated / 500 loc)
        # File B: 50% duplication (100 duplicated / 200 loc)
        # WRONG: (10% + 50%) / 2 = 30%
        # CORRECT: (50 + 100) / (500 + 200) = 21.43%
        file_metrics = [
            {
                "filepath": "a.py",
                "duplication_ratio": 10.0,  # 50 duplicated / 500 loc
                "duplicated_lines": 50,
                "loc": 500,
                "sloc": 400,  # sloc is less than loc (has comments/blanks)
            },
            {
                "filepath": "b.py",
                "duplication_ratio": 50.0,  # 100 duplicated / 200 loc
                "duplicated_lines": 100,
                "loc": 200,
                "sloc": 160,
            },
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Verify totals
        assert result["metrics"]["total_duplicated_lines"] == 150
        assert result["metrics"]["total_loc"] == 700

        # CRITICAL FIX: Duplication should be recalculated using loc (not sloc)
        # WRONG would be: 30.0 (simple mean - hides duplication!)
        # CORRECT is: 21.43 (150 / 700 = 21.43%)
        assert round(result["metrics"]["duplication_ratio"], 2) == 21.43

    def test_duplication_ratio_never_exceeds_100_percent(self):
        """Test that duplication ratio is capped at 100% (bugfix validation).

        Before fix: Using sloc as denominator could cause >100% when duplicated_lines
        (which counts all instances) exceeded sloc (unique source lines).

        After fix: Using loc as denominator and validation cap prevents >100%.
        """
        # Scenario: Heavy duplication where same code repeated many times
        # File has 1000 loc, but 1100 lines are duplicated (110% before fix)
        # This happens when large blocks are duplicated multiple times
        file_metrics = [
            {
                "filepath": "heavily_duplicated.py",
                "duplication_ratio": 110.0,  # Would be >100% with old formula
                "duplicated_lines": 1100,  # All instances counted
                "loc": 1000,  # Total lines in file
                "sloc": 800,  # Source lines (no comments/blanks)
            },
        ]

        result = self.aggregator.aggregate(file_metrics)

        # After fix: Should be capped at 100%
        # Formula: (1100 / 1000) * 100 = 110%, but capped at 100%
        assert result["metrics"]["duplication_ratio"] == 100.0

    def test_duplication_ratio_uses_loc_not_sloc(self):
        """Verify duplication ratio uses loc (not sloc) as denominator.

        This prevents >100% duplication when duplicated_lines (all instances)
        exceeds sloc (unique source lines).
        """
        file_metrics = [
            {
                "filepath": "test.py",
                "duplication_ratio": 50.0,
                "duplicated_lines": 500,
                "loc": 1000,  # Should be used as denominator
                "sloc": 800,  # Should NOT be used
            },
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Formula: (500 / 1000) * 100 = 50%
        # If it used sloc: (500 / 800) * 100 = 62.5% (WRONG)
        assert result["metrics"]["duplication_ratio"] == 50.0

    def test_recalculate_sqale_debt_ratio(self):
        """Test SQALE debt ratio recalculation."""
        # File A: 100% debt ratio (60 minutes debt / 60 minutes dev cost)
        # File B: 50% debt ratio (30 minutes debt / 60 minutes dev cost)
        # Simple mean: (100% + 50%) / 2 = 75%
        # Recalculated: (60 + 30) / (60 + 60) = 75%
        # (In this case they match, but verify calculation is correct)
        file_metrics = [
            {
                "filepath": "a.py",
                "sqale_debt_ratio": 100.0,  # 60 / 60
                "sqale_debt_minutes": 60,
                "sqale_development_cost": 60,
            },
            {
                "filepath": "b.py",
                "sqale_debt_ratio": 50.0,  # 30 / 60
                "sqale_debt_minutes": 30,
                "sqale_development_cost": 60,
            },
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Verify totals
        assert result["metrics"]["total_sqale_debt_minutes"] == 90
        assert result["metrics"]["total_sqale_development_cost"] == 120

        # Verify recalculation: (60 + 30) / (60 + 60) = 75%
        assert result["metrics"]["sqale_debt_ratio"] == 75.0

    def test_percentage_metric_zero_denominator(self):
        """Test percentage metrics handle zero denominator gracefully."""
        file_metrics = [
            {
                "filepath": "a.py",
                "comment_density": 0.0,
                "comment_lines": 0,
                "total_lines": 0,  # Zero denominator
            },
        ]

        result = self.aggregator.aggregate(file_metrics)

        # Should return 0.0, not crash with division by zero
        assert result["metrics"]["comment_density"] == 0.0

    def test_percentage_metric_missing_components(self):
        """Test fallback when component totals are missing."""
        # When percentage metric doesn't have component totals tracked,
        # should fall back to simple mean with a warning
        mock_config = Mock()
        mock_config.metrics = {
            "unknown_percentage": Mock(type="percentage")
        }

        with patch.object(self.aggregator.config_loader, "load", return_value=mock_config):
            file_metrics = [
                {"filepath": "a.py", "unknown_percentage": 50.0},
                {"filepath": "b.py", "unknown_percentage": 30.0},
            ]

            # Should fall back to simple mean with warning
            result = self.aggregator.aggregate(file_metrics)

            # Fallback behavior: simple mean
            assert result["metrics"]["unknown_percentage"] == 40.0
