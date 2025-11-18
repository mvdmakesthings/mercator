"""
Tests for metrics_summary.py display functions.

This module tests the display and formatting logic for codebase metrics summaries,
including severity grouping, table generation, and edge case handling.
"""
from unittest.mock import MagicMock, patch

import pytest

from code_analysis.reporting.metrics_summary import display_metrics_summary


class TestDisplayMetricsSummary:
    """Test suite for display_metrics_summary function."""

    def test_empty_metrics(self):
        """Test display with empty metrics dictionary."""
        result = display_metrics_summary({})
        assert result == "No codebase metrics available."

    def test_basic_metrics_without_health(self):
        """Test display with basic metrics but no health score."""
        metrics = {
            "files_analyzed": 5,
            "total_lines": 100,
            "avg_cyclomatic_complexity": 3.5,
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "avg_cyclomatic_complexity": {
                        "min": 0,
                        "max": 10,
                        "type": "average",
                        "severity": {"warning": 5, "high": 10, "critical": 20},
                        "description": "Average cyclomatic complexity",
                    }
                }
            }

            result = display_metrics_summary(metrics)

            assert "Files Analyzed: 5" in result
            assert "Overall Codebase Health" not in result

    def test_metrics_with_health_score(self):
        """Test display with overall health score."""
        metrics = {
            "files_analyzed": 10,
            "overall_codebase_health": 0.85,  # 85%
            "total_lines": 1000,
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {"metrics": {}}

            result = display_metrics_summary(metrics)

            assert "Overall Codebase Health: 85.0%" in result
            assert "Files Analyzed: 10" in result

    def test_critical_severity_metrics(self):
        """Test display of metrics with critical severity."""
        metrics = {
            "files_analyzed": 5,
            "avg_cyclomatic_complexity": 25.0,
            "avg_cyclomatic_complexity_evaluation": {
                "severity": "critical",
                "threshold_exceeded": "critical",
                "message": "Critical complexity",
            },
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "avg_cyclomatic_complexity": {
                        "min": 0,
                        "max": 10,
                        "type": "average",
                        "severity": {"warning": 5, "high": 10, "critical": 20},
                        "description": "Average cyclomatic complexity",
                    }
                }
            }

            result = display_metrics_summary(metrics)

            assert "CRITICAL ISSUES:" in result
            assert "avg_cyclomatic_complexity" in result
            assert "25" in result  # Value formatted as integer, not float

    def test_high_severity_metrics(self):
        """Test display of metrics with high severity."""
        metrics = {
            "files_analyzed": 3,
            "avg_method_length": 45.0,
            "avg_method_length_evaluation": {
                "severity": "high",
                "threshold_exceeded": "high",
            },
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "avg_method_length": {
                        "type": "average",
                        "severity": {"warning": 20, "high": 30, "critical": 50},
                        "description": "Average method length in lines",
                    }
                }
            }

            result = display_metrics_summary(metrics)

            assert "HIGH ISSUES:" in result
            assert "avg_method_length" in result

    def test_warning_severity_metrics(self):
        """Test display of metrics with warning severity."""
        metrics = {
            "files_analyzed": 2,
            "comment_density": 0.12,
            "comment_density_evaluation": {
                "severity": "warning",
                "threshold_exceeded": "warning",
            },
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "comment_density": {
                        "type": "percentage",
                        "severity": {"warning": 0.15, "high": 0.10, "critical": 0.05},
                        "description": "Comment density percentage",
                    }
                }
            }

            result = display_metrics_summary(metrics)

            assert "WARNING ISSUES:" in result
            assert "comment_density" in result

    def test_normal_metrics_not_shown_by_default(self):
        """Test that normal metrics are not shown in basic mode."""
        metrics = {
            "files_analyzed": 5,
            "total_lines": 500,
            "total_lines_evaluation": {"severity": "normal"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "total_lines": {
                        "type": "total",
                        "description": "Total lines of code",
                    }
                }
            }

            result = display_metrics_summary(metrics, detailed=False)

            assert "NORMAL METRICS:" not in result
            assert "total_lines" not in result

    def test_normal_metrics_shown_in_detailed_mode(self):
        """Test that normal metrics are shown when detailed=True."""
        metrics = {
            "files_analyzed": 5,
            "total_lines": 500,
            "total_lines_evaluation": {"severity": "normal"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "total_lines": {
                        "type": "total",
                        "severity": {"warning": 1000, "high": 5000, "critical": 10000},
                        "description": "Total lines of code",
                    }
                }
            }

            result = display_metrics_summary(metrics, detailed=True)

            assert "NORMAL METRICS:" in result
            assert "total_lines" in result

    def test_percentage_formatting_greater_than_one(self):
        """Test percentage formatting for values > 1."""
        metrics = {
            "files_analyzed": 3,
            "comment_density": 25.5,  # Already as percentage
            "comment_density_evaluation": {"severity": "normal"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "comment_density": {
                        "type": "percentage",
                        "severity": {"warning": 15, "high": 10, "critical": 5},
                        "description": "Comment density",
                    }
                }
            }

            result = display_metrics_summary(metrics, detailed=True)

            assert "26%" in result or "25%" in result  # Rounded to nearest percent

    def test_percentage_formatting_less_than_one(self):
        """Test percentage formatting for values < 1 (as decimal)."""
        metrics = {
            "files_analyzed": 3,
            "comment_density": 0.255,  # As decimal
            "comment_density_evaluation": {"severity": "normal"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "comment_density": {
                        "type": "percentage",
                        "severity": {"warning": 0.15, "high": 0.10, "critical": 0.05},
                        "description": "Comment density",
                    }
                }
            }

            result = display_metrics_summary(metrics, detailed=True)

            assert "26%" in result or "25%" in result  # Converted to percentage

    def test_file_metrics_with_detailed_mode(self):
        """Test file-level metrics table in detailed mode."""
        metrics = {
            "files_analyzed": 3,
            "file_metrics": [
                {"filepath": "/path/to/file1.py", "overall_code_health": 0.95},
                {"filepath": "/path/to/file2.py", "overall_code_health": 0.65},
                {"filepath": "/path/to/file3.py", "overall_code_health": 0.45},
            ],
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {"metrics": {}}

            result = display_metrics_summary(metrics, detailed=True)

            assert "FILES NEEDING MOST ATTENTION:" in result
            assert "/path/to/file3.py" in result  # Worst file
            assert "45.0%" in result

    def test_file_metrics_sorted_by_health(self):
        """Test that file metrics are sorted from worst to best."""
        metrics = {
            "files_analyzed": 5,
            "file_metrics": [
                {"filepath": "/path/to/good.py", "overall_code_health": 0.90},
                {"filepath": "/path/to/bad.py", "overall_code_health": 0.30},
                {"filepath": "/path/to/medium.py", "overall_code_health": 0.60},
                {"filepath": "/path/to/worst.py", "overall_code_health": 0.20},
                {"filepath": "/path/to/ok.py", "overall_code_health": 0.70},
            ],
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {"metrics": {}}

            result = display_metrics_summary(metrics, detailed=True)

            # Check that worst file appears first
            worst_idx = result.index("/path/to/worst.py")
            bad_idx = result.index("/path/to/bad.py")
            medium_idx = result.index("/path/to/medium.py")

            assert worst_idx < bad_idx < medium_idx

    def test_file_metrics_limits_to_five(self):
        """Test that only top 5 worst files are shown."""
        metrics = {
            "files_analyzed": 10,
            "file_metrics": [
                {"filepath": f"/path/to/file{i}.py", "overall_code_health": i * 0.1}
                for i in range(10)
            ],
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {"metrics": {}}

            result = display_metrics_summary(metrics, detailed=True)

            # Count how many files appear in output
            file_count = result.count("/path/to/file")
            assert file_count == 5  # Only 5 worst files

    def test_file_metrics_without_health_score(self):
        """Test file metrics when some files lack health scores."""
        metrics = {
            "files_analyzed": 3,
            "file_metrics": [
                {"filepath": "/path/to/file1.py"},  # No health score
                {"filepath": "/path/to/file2.py", "overall_code_health": 0.65},
                {"other_field": "value"},  # No filepath
            ],
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {"metrics": {}}

            result = display_metrics_summary(metrics, detailed=True)

            # Should only include file2 which has both filepath and health
            if "FILES NEEDING MOST ATTENTION:" in result:
                assert "/path/to/file2.py" in result
                assert "/path/to/file1.py" not in result

    def test_file_metrics_not_shown_without_detailed(self):
        """Test that file metrics are not shown when detailed=False."""
        metrics = {
            "files_analyzed": 3,
            "file_metrics": [
                {"filepath": "/path/to/file1.py", "overall_code_health": 0.45},
            ],
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {"metrics": {}}

            result = display_metrics_summary(metrics, detailed=False)

            assert "FILES NEEDING MOST ATTENTION:" not in result

    def test_config_loading_failure(self):
        """Test handling of config loading failure."""
        metrics = {
            "files_analyzed": 5,
            "avg_cyclomatic_complexity": 8.0,
            "avg_cyclomatic_complexity_evaluation": {"severity": "warning"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            # Simulate ValueError during config loading
            mock_config.return_value.load_metrics_config.side_effect = ValueError(
                "Invalid config"
            )

            result = display_metrics_summary(metrics)

            # Should still work but without config details
            assert "Files Analyzed: 5" in result
            # Should still show warning section even without config
            assert "WARNING ISSUES:" in result or "avg_cyclomatic_complexity" in result

    def test_config_loading_type_error(self):
        """Test handling of TypeError during config loading."""
        metrics = {
            "files_analyzed": 3,
            "total_lines": 500,
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            # Simulate TypeError during config loading
            mock_config.return_value.load_metrics_config.side_effect = TypeError(
                "Config is not dict"
            )

            result = display_metrics_summary(metrics)

            # Should still work
            assert "Files Analyzed: 3" in result

    def test_skips_special_metric_keys(self):
        """Test that special keys are skipped from metric display."""
        metrics = {
            "files_analyzed": 5,
            "file_metrics": [],
            "overall_codebase_health": 0.85,
            "avg_cyclomatic_complexity": 5.0,
            "avg_cyclomatic_complexity_evaluation": {"severity": "normal"},
            "total_lines_min": 10,
            "total_lines_max": 500,
            "total_lines_avg": 250,
            "total_lines_total": 1250,
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "avg_cyclomatic_complexity": {
                        "type": "average",
                        "description": "Test",
                    }
                }
            }

            result = display_metrics_summary(metrics, detailed=True)

            # Should not show the _min, _max, _avg, _total suffixed metrics
            assert "total_lines_min" not in result
            assert "total_lines_max" not in result
            assert "total_lines_avg" not in result
            assert "total_lines_total" not in result

            # Should show the actual metric
            assert "avg_cyclomatic_complexity" in result

    def test_metrics_without_evaluation(self):
        """Test metrics that don't have evaluation results."""
        metrics = {
            "files_analyzed": 5,
            "total_lines": 1000,
            # No evaluation key
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "total_lines": {
                        "type": "total",
                        "description": "Total lines",
                    }
                }
            }

            result = display_metrics_summary(metrics)

            # Should handle missing evaluation gracefully
            assert "Files Analyzed: 5" in result

    def test_multiple_severity_groups(self):
        """Test display with metrics in multiple severity groups."""
        metrics = {
            "files_analyzed": 10,
            "avg_cyclomatic_complexity": 25.0,
            "avg_cyclomatic_complexity_evaluation": {"severity": "critical"},
            "avg_method_length": 35.0,
            "avg_method_length_evaluation": {"severity": "high"},
            "comment_density": 0.12,
            "comment_density_evaluation": {"severity": "warning"},
            "total_lines": 1000,
            "total_lines_evaluation": {"severity": "normal"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "avg_cyclomatic_complexity": {
                        "type": "average",
                        "severity": {"warning": 5, "high": 10, "critical": 20},
                        "description": "Cyclomatic complexity",
                    },
                    "avg_method_length": {
                        "type": "average",
                        "severity": {"warning": 20, "high": 30, "critical": 50},
                        "description": "Method length",
                    },
                    "comment_density": {
                        "type": "percentage",
                        "severity": {"warning": 0.15, "high": 0.10, "critical": 0.05},
                        "description": "Comment density",
                    },
                    "total_lines": {
                        "type": "total",
                        "severity": {"warning": 5000, "high": 10000, "critical": 20000},
                        "description": "Total lines",
                    },
                }
            }

            result = display_metrics_summary(metrics, detailed=True)

            # All severity groups should appear
            assert "CRITICAL ISSUES:" in result
            assert "HIGH ISSUES:" in result
            assert "WARNING ISSUES:" in result
            assert "NORMAL METRICS:" in result

    def test_unknown_severity_handling(self):
        """Test handling of unknown severity values."""
        metrics = {
            "files_analyzed": 5,
            "custom_metric": 42.0,
            "custom_metric_evaluation": {"severity": "unknown"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "custom_metric": {
                        "type": "average",
                        "description": "Custom metric",
                    }
                }
            }

            result = display_metrics_summary(metrics)

            # Should not crash and should process the metric
            assert "Files Analyzed: 5" in result

    def test_empty_file_metrics_list(self):
        """Test with empty file_metrics list."""
        metrics = {
            "files_analyzed": 5,
            "file_metrics": [],
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {"metrics": {}}

            result = display_metrics_summary(metrics, detailed=True)

            assert "FILES NEEDING MOST ATTENTION:" not in result

    def test_metric_description_truncation(self):
        """Test that long descriptions are handled (via tabulate maxcolwidths)."""
        metrics = {
            "files_analyzed": 3,
            "test_metric": 10.0,
            "test_metric_evaluation": {"severity": "normal"},
        }

        long_description = "This is a very long description " * 20

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "test_metric": {
                        "type": "average",
                        "severity": {"warning": 20, "high": 30, "critical": 40},
                        "description": long_description,
                    }
                }
            }

            result = display_metrics_summary(metrics, detailed=True)

            # Should not crash with long description
            assert "test_metric" in result

    def test_percentage_formatting_with_list_values(self):
        """Test percentage formatting for list/tuple threshold values."""
        metrics = {
            "files_analyzed": 3,
            "comment_density": 0.18,
            "comment_density_evaluation": {"severity": "warning"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "comment_density": {
                        "type": "percentage",
                        "severity": {
                            "warning": [0.15, 0.45],  # List threshold
                            "high": [0.10, 0.50],
                            "critical": [0.05, 0.60],
                        },
                        "description": "Comment density with range thresholds",
                    }
                }
            }

            result = display_metrics_summary(metrics, detailed=False)

            # Should handle list thresholds without crashing
            assert "WARNING ISSUES:" in result
            assert "comment_density" in result

    def test_no_severity_groups_with_all_normal(self):
        """Test that severity sections are not shown when all metrics are normal."""
        metrics = {
            "files_analyzed": 5,
            "metric1": 10.0,
            "metric1_evaluation": {"severity": "normal"},
            "metric2": 20.0,
            "metric2_evaluation": {"severity": "normal"},
        }

        with patch("code_analysis.reporting.metrics_summary.get_default_config") as mock_config:
            mock_config.return_value.load_metrics_config.return_value = {
                "metrics": {
                    "metric1": {"type": "average", "description": "Metric 1"},
                    "metric2": {"type": "average", "description": "Metric 2"},
                }
            }

            result = display_metrics_summary(metrics, detailed=False)

            # No severity issue sections should appear
            assert "CRITICAL ISSUES:" not in result
            assert "HIGH ISSUES:" not in result
            assert "WARNING ISSUES:" not in result
            assert "NORMAL METRICS:" not in result  # detailed=False
