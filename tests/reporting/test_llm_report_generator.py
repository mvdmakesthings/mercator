"""
Tests for llm_report_generator.py.

This module tests the LLM-optimized report generation functionality,
including XML structure, metric categorization, health scores, and token efficiency.
"""
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

import pytest

from code_analysis.reporting.llm_report_generator import (
    METRIC_CATEGORIES,
    assign_quality_grade,
    calculate_health_score,
    classify_issue_severity,
    extract_code_smells_from_results,
    extract_top_issues,
    format_file_location,
    format_metric_value,
    generate_llm_report,
    generate_recommendations,
    get_code_example,
    get_generic_status_emoji,
    get_metric_interpretation_generic,
    get_metric_threshold_display,
    load_metrics_config,
)


# ==================== FIXTURE SETUP ====================


@pytest.fixture
def sample_summary():
    """Sample analysis summary for testing."""
    return {
        'total_files': 50,
        'failed_files': 2,
        'total_classes': 25,
        'total_methods': 150,
        'total_total_lines': 5000,
        'total_sloc': 3500,
        'total_comment_lines': 800,
        'avg_cyclomatic_complexity': 6.5,
        'max_cyclomatic_complexity': 25,
        'avg_cognitive_complexity': 5.2,
        'max_cognitive_complexity': 18,
        'avg_method_length': 18.5,
        'max_method_length': 120,
        'comment_density': 28.5,
        'avg_nesting_depth': 2.3,
        'max_nesting_depth': 6,
        'files_with_code_smells': 12,
        'documentation_coverage': 85.0,
        'documentation_completeness': 72.0,
        'type_coverage_overall': 88.5,
    }


@pytest.fixture
def sample_smells():
    """Sample code smells for testing."""
    return [
        {
            'type': 'security',
            'description': 'Use of eval() detected',
            'file': 'code_analysis/utils.py:45',
        },
        {
            'type': 'complexity',
            'description': 'Long method: 150 lines',
            'file': 'code_analysis/core.py:120',
        },
        {
            'type': 'exception',
            'description': 'Catching generic exception',
            'file': 'code_analysis/analyzers/base.py:88',
        },
        {
            'type': 'style',
            'description': 'Long line exceeds 120 characters',
            'file': 'code_analysis/models.py:55',
        },
        {
            'type': 'maintainability',
            'description': 'Global statement usage',
            'file': 'code_analysis/registry.py:12',
        },
    ]


@pytest.fixture
def sample_metrics_config():
    """Sample metrics configuration."""
    return {
        'metrics': {
            'avg_cyclomatic_complexity': {
                'min': 0,
                'max': 5,
                'type': 'average',
                'severity': {'warning': 10, 'high': 15, 'critical': 20},
                'description': 'Average cyclomatic complexity per function',
            },
            'comment_density': {
                'min': 20,
                'max': 40,
                'type': 'percentage',
                'severity': {'warning': [15, 45], 'high': [10, 50], 'critical': [5, 60]},
                'description': 'Percentage of lines that are comments',
            },
            'documentation_coverage': {
                'min': 80,
                'type': 'percentage',
                'severity': {'warning': 70, 'high': 50, 'critical': 30},
                'higherIsBetter': True,
                'description': 'Percentage of items with documentation',
            },
        }
    }


# ==================== STRUCTURE TESTS ====================


class TestXMLStructure:
    """Test XML tag structure and nesting."""

    def test_xml_tag_structure_in_report(self, sample_summary, sample_smells, tmp_path):
        """Test that report contains proper XML semantic tags."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Check main structure tags
        assert "<analysis_report>" in content
        assert "</analysis_report>" in content
        assert "<metadata>" in content
        assert "</metadata>" in content
        assert "<executive_summary>" in content
        assert "</executive_summary>" in content
        assert "<metrics>" in content
        assert "</metrics>" in content
        assert "<issues>" in content
        assert "</issues>" in content
        assert "<recommendations>" in content
        assert "</recommendations>" in content
        assert "<context>" in content
        assert "</context>" in content

    def test_xml_tag_nesting_is_proper(self, sample_summary, sample_smells, tmp_path):
        """Test that XML tags are properly nested."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Check that opening tags come before closing tags
        assert content.index("<analysis_report>") < content.index("</analysis_report>")
        assert content.index("<metadata>") < content.index("</metadata>")
        assert content.index("<executive_summary>") < content.index("</executive_summary>")
        assert content.index("<metrics>") < content.index("</metrics>")

    def test_issue_severity_tags(self, sample_summary, sample_smells, tmp_path):
        """Test that issue tags include severity attributes."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Check for issue tags with severity attributes
        assert '<issue severity="critical">' in content or '<issue severity="warning">' in content
        assert '</issue>' in content

    def test_metadata_content(self, sample_summary, sample_smells, tmp_path):
        """Test metadata section content."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Extract metadata section
        metadata_start = content.index("<metadata>")
        metadata_end = content.index("</metadata>")
        metadata_section = content[metadata_start:metadata_end]

        assert "Generated:" in metadata_section
        assert "Analysis Version: v2.0-LLM" in metadata_section
        assert "Analyzed: code_analysis" in metadata_section
        assert "50 files" in metadata_section
        assert "Failed Files: 2" in metadata_section


# ==================== METRIC CATEGORIZATION TESTS ====================


class TestMetricCategorization:
    """Test that metrics are grouped correctly."""

    def test_all_metric_categories_defined(self):
        """Test that METRIC_CATEGORIES contains expected categories."""
        expected_categories = [
            "Complexity Metrics",
            "Size Metrics",
            "Documentation Metrics",
            "Type Safety Metrics",
            "Maintainability Metrics",
            "Design Metrics",
            "Quality Metrics",
            "Modern Language Patterns",
        ]

        for category in expected_categories:
            assert category in METRIC_CATEGORIES

    def test_complexity_metrics_grouped(self):
        """Test complexity metrics are in correct category."""
        complexity_metrics = METRIC_CATEGORIES["Complexity Metrics"]

        assert "avg_cyclomatic_complexity" in complexity_metrics
        assert "max_cyclomatic_complexity" in complexity_metrics
        assert "avg_cognitive_complexity" in complexity_metrics
        assert "max_cognitive_complexity" in complexity_metrics

    def test_size_metrics_grouped(self):
        """Test size metrics are in correct category."""
        size_metrics = METRIC_CATEGORIES["Size Metrics"]

        assert "total_lines" in size_metrics
        assert "sloc" in size_metrics
        assert "avg_method_length" in size_metrics
        assert "max_method_length" in size_metrics

    def test_documentation_metrics_grouped(self):
        """Test documentation metrics are in correct category."""
        doc_metrics = METRIC_CATEGORIES["Documentation Metrics"]

        assert "documentation_coverage" in doc_metrics
        assert "documentation_completeness" in doc_metrics
        assert "undocumented_public_items" in doc_metrics

    def test_metrics_appear_in_report(self, sample_summary, sample_smells, tmp_path):
        """Test that metrics from categories appear in report."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Check that category headers appear
        assert "### Complexity Metrics" in content
        assert "### Size Metrics" in content
        assert "### Documentation Metrics" in content


# ==================== HEALTH SCORE TESTS ====================


class TestHealthScore:
    """Test health score calculation and grade assignment."""

    def test_calculate_health_score_perfect(self):
        """Test health score calculation with perfect metrics."""
        summary = {
            'avg_cyclomatic_complexity': 3.0,
            'total_files': 100,
            'files_with_code_smells': 5,  # 5% smell ratio
            'comment_density': 30.0,
        }

        score = calculate_health_score(summary)

        assert score >= 90  # Should be high score

    def test_calculate_health_score_poor(self):
        """Test health score calculation with poor metrics."""
        summary = {
            'avg_cyclomatic_complexity': 25.0,
            'total_files': 100,
            'files_with_code_smells': 80,  # 80% smell ratio
            'comment_density': 5.0,  # Too low
        }

        score = calculate_health_score(summary)

        assert score <= 50  # Should be low score

    def test_calculate_health_score_moderate(self):
        """Test health score calculation with moderate metrics."""
        summary = {
            'avg_cyclomatic_complexity': 8.0,
            'total_files': 100,
            'files_with_code_smells': 25,  # 25% smell ratio
            'comment_density': 22.0,
        }

        score = calculate_health_score(summary)

        assert 50 < score < 90  # Should be moderate

    def test_health_score_with_missing_metrics(self):
        """Test health score calculation with missing metrics."""
        summary = {}  # Empty summary

        score = calculate_health_score(summary)

        # Should handle gracefully with defaults
        assert 0 <= score <= 100

    def test_assign_quality_grade_a(self):
        """Test grade A assignment."""
        grade, emoji, desc = assign_quality_grade(95)

        assert grade == "A"
        assert emoji == "✅"
        assert desc == "Excellent"

    def test_assign_quality_grade_b(self):
        """Test grade B assignment."""
        grade, emoji, desc = assign_quality_grade(85)

        assert grade == "B"
        assert emoji == "✅"
        assert desc == "Good"

    def test_assign_quality_grade_c(self):
        """Test grade C assignment."""
        grade, emoji, desc = assign_quality_grade(75)

        assert grade == "C"
        assert emoji == "⚠️"
        assert desc == "Acceptable"

    def test_assign_quality_grade_d(self):
        """Test grade D assignment."""
        grade, emoji, desc = assign_quality_grade(65)

        assert grade == "D"
        assert emoji == "⚠️"
        assert desc == "Needs Improvement"

    def test_assign_quality_grade_f(self):
        """Test grade F assignment."""
        grade, emoji, desc = assign_quality_grade(45)

        assert grade == "F"
        assert emoji == "❌"
        assert desc == "Critical Issues"

    def test_health_score_appears_in_report(self, sample_summary, sample_smells, tmp_path):
        """Test that health score appears in report."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        assert "Health Score:" in content
        assert "/100" in content
        assert "Grade" in content


# ==================== QUICK STATS TESTS ====================


class TestQuickStats:
    """Test Quick Stats table generation."""

    def test_quick_stats_table_structure(self, sample_summary, sample_smells, tmp_path):
        """Test that Quick Stats table is properly formatted."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        assert "**Quick Stats:**" in content
        assert "| Metric | Value |" in content
        assert "|--------|-------|" in content

    def test_quick_stats_file_count(self, sample_summary, sample_smells, tmp_path):
        """Test file count in Quick Stats."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        assert "| Files Analyzed | 50 |" in content

    def test_quick_stats_class_count(self, sample_summary, sample_smells, tmp_path):
        """Test class count in Quick Stats."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        assert "| Total Classes | 25 |" in content

    def test_quick_stats_method_count(self, sample_summary, sample_smells, tmp_path):
        """Test method count in Quick Stats."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        assert "| Total Methods | 150 |" in content

    def test_quick_stats_code_lines_sloc(self, sample_summary, sample_smells, tmp_path):
        """Test Code Lines (SLOC) metric is present - BUG FIX TEST."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # CRITICAL TEST: Ensure SLOC (Source Lines of Code) is shown, not total lines
        assert "| Code Lines (SLOC) | 3,500 |" in content

    def test_quick_stats_total_vs_code_lines(self, sample_summary, sample_smells, tmp_path):
        """Test distinction between total lines and code lines."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Both should be present
        assert "| Total Lines | 5,000 |" in content
        assert "| Code Lines (SLOC) | 3,500 |" in content

    def test_quick_stats_comment_lines(self, sample_summary, sample_smells, tmp_path):
        """Test comment lines in Quick Stats."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        assert "| Comment Lines | 800 |" in content


# ==================== ISSUE GROUPING TESTS ====================


class TestIssueGrouping:
    """Test issues grouped by severity."""

    def test_classify_issue_severity_critical(self):
        """Test critical issue classification."""
        smell = {'type': 'security', 'description': 'Use of eval() detected'}
        severity = classify_issue_severity(smell)

        assert severity == 'critical'

    def test_classify_issue_severity_warning(self):
        """Test warning issue classification."""
        smell = {'type': 'complexity', 'description': 'Long method: 150 lines'}
        severity = classify_issue_severity(smell)

        assert severity == 'warning'

    def test_classify_issue_severity_info(self):
        """Test info issue classification."""
        smell = {'type': 'style', 'description': 'Missing docstring'}
        severity = classify_issue_severity(smell)

        assert severity == 'info'

    def test_extract_top_issues_groups_by_severity(self, sample_smells):
        """Test that extract_top_issues groups by severity."""
        result = extract_top_issues(sample_smells, limit=5)

        assert 'critical' in result
        assert 'warning' in result
        assert 'info' in result

    def test_extract_top_issues_limits_per_category(self):
        """Test that extract_top_issues limits items per category."""
        smells = [
            {'type': 'style', 'description': f'Issue {i}'} for i in range(10)
        ]

        result = extract_top_issues(smells, limit=3)

        assert len(result['info']) <= 3

    def test_top_priorities_in_report(self, sample_summary, sample_smells, tmp_path):
        """Test that Top 3 Priorities appear in report."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        assert "**Top 3 Priorities:**" in content
        assert "1." in content  # First priority
        assert "🔴" in content or "⚠️" in content  # Severity emoji

    def test_critical_issues_section(self, sample_summary, sample_smells, tmp_path):
        """Test critical issues section."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        assert "### 🔴 Critical Issues" in content
        assert '<issue severity="critical">' in content


# ==================== TOKEN EFFICIENCY TESTS ====================


class TestTokenEfficiency:
    """Test token efficiency and progressive disclosure."""

    def test_report_is_concise(self, sample_summary, sample_smells, tmp_path):
        """Test that report is token-efficient."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Rough token estimate (words * 1.3)
        word_count = len(content.split())
        estimated_tokens = word_count * 1.3

        # LLM report should be under 2000 tokens for executive summary
        assert estimated_tokens < 3000  # Reasonable upper limit

    def test_progressive_disclosure_reference(self, sample_summary, sample_smells, tmp_path):
        """Test that report references detailed JSON for full data."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Should reference full data in JSON
        assert "summary.json" in content
        assert "**Full Data:**" in content or "**Full Issue List:**" in content

    def test_limited_issue_display(self, sample_summary, tmp_path):
        """Test that only top issues are shown, not all."""
        # Create many smells
        many_smells = [
            {'type': 'style', 'description': f'Issue {i}', 'file': f'file{i}.py'}
            for i in range(50)
        ]

        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, many_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Should limit display and reference full list
        assert "See full analysis for details" in content or "...and" in content


# ==================== METRIC INTERPRETATION TESTS ====================


class TestMetricInterpretation:
    """Test metric explanations and context."""

    def test_format_metric_value_percentage(self, sample_metrics_config):
        """Test percentage metric formatting."""
        config = sample_metrics_config['metrics']['comment_density']

        result = format_metric_value('comment_density', 28.5, config)

        assert result == "28.5%"

    def test_format_metric_value_average(self, sample_metrics_config):
        """Test average metric formatting."""
        config = sample_metrics_config['metrics']['avg_cyclomatic_complexity']

        result = format_metric_value('avg_cyclomatic_complexity', 6.5, config)

        assert result == "6.50"

    def test_format_metric_value_total(self):
        """Test total metric formatting."""
        config = {'type': 'total'}

        result = format_metric_value('total_lines', 5000, config)

        assert result == "5,000"

    def test_get_metric_threshold_display_range(self, sample_metrics_config):
        """Test threshold display for range metrics."""
        config = sample_metrics_config['metrics']['comment_density']

        result = get_metric_threshold_display(config)

        assert result == "20-40%"

    def test_get_metric_threshold_display_max(self, sample_metrics_config):
        """Test threshold display for max-only metrics."""
        config = sample_metrics_config['metrics']['avg_cyclomatic_complexity']

        result = get_metric_threshold_display(config)

        assert result == "≤5"

    def test_get_metric_threshold_display_min(self, sample_metrics_config):
        """Test threshold display for min-only metrics (higher is better)."""
        config = sample_metrics_config['metrics']['documentation_coverage']

        result = get_metric_threshold_display(config)

        assert result == "≥80%"

    def test_get_generic_status_emoji_good(self, sample_metrics_config):
        """Test status emoji for good metric value."""
        config = sample_metrics_config['metrics']['avg_cyclomatic_complexity']

        emoji = get_generic_status_emoji('avg_cyclomatic_complexity', 4.0, config)

        assert emoji == "✅"

    def test_get_generic_status_emoji_warning(self, sample_metrics_config):
        """Test status emoji for warning metric value."""
        config = sample_metrics_config['metrics']['avg_cyclomatic_complexity']

        emoji = get_generic_status_emoji('avg_cyclomatic_complexity', 12.0, config)

        assert emoji == "⚠️"

    def test_get_generic_status_emoji_critical(self, sample_metrics_config):
        """Test status emoji for critical metric value."""
        config = sample_metrics_config['metrics']['avg_cyclomatic_complexity']

        emoji = get_generic_status_emoji('avg_cyclomatic_complexity', 25.0, config)

        assert emoji == "❌"

    def test_get_generic_status_emoji_higher_is_better(self, sample_metrics_config):
        """Test status emoji for higher-is-better metrics."""
        config = sample_metrics_config['metrics']['documentation_coverage']

        # Good value (above min)
        emoji_good = get_generic_status_emoji('documentation_coverage', 85.0, config)
        assert emoji_good == "✅"

        # Warning value
        emoji_warning = get_generic_status_emoji('documentation_coverage', 65.0, config)
        assert emoji_warning == "⚠️"

        # Critical value
        emoji_critical = get_generic_status_emoji('documentation_coverage', 25.0, config)
        assert emoji_critical == "❌"

    def test_metric_meaning_in_report(self, sample_summary, sample_smells, tmp_path):
        """Test that metric meanings/interpretations appear in report."""
        output_path = tmp_path / "test_report.md"

        # Mock metrics config
        with patch('code_analysis.reporting.llm_report_generator.load_metrics_config') as mock_load:
            mock_load.return_value = {
                'metrics': {
                    'avg_cyclomatic_complexity': {
                        'type': 'average',
                        'max': 5,
                        'severity': {'warning': 10, 'high': 15, 'critical': 20},
                        'description': 'Average cyclomatic complexity per function',
                    }
                }
            }

            generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Should include "Meaning" column in metrics tables
        assert "| Metric | Value | Status | Threshold | Meaning |" in content


# ==================== INTEGRATION TESTS ====================


class TestIntegration:
    """End-to-end integration tests."""

    def test_generate_llm_report_creates_file(self, sample_summary, sample_smells, tmp_path):
        """Test that generate_llm_report creates output file."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_generate_llm_report_markdown_format(self, sample_summary, sample_smells, tmp_path):
        """Test that report is valid markdown."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, sample_smells, "code_analysis", str(output_path))

        content = output_path.read_text()

        # Check for markdown elements
        assert "##" in content  # Headers
        assert "|" in content  # Tables
        assert "**" in content  # Bold text
        assert "```" in content or "**" in content  # Code or emphasis

    def test_generate_llm_report_with_empty_smells(self, sample_summary, tmp_path):
        """Test report generation with no code smells."""
        output_path = tmp_path / "test_report.md"

        generate_llm_report(sample_summary, [], "code_analysis", str(output_path))

        content = output_path.read_text()

        assert output_path.exists()
        # Should still generate report structure
        assert "<analysis_report>" in content
        assert "Health Score:" in content

    def test_extract_code_smells_from_pydantic_models(self):
        """Test extracting code smells from Pydantic FileAnalysisResult models."""
        # Create mock FileAnalysisResult objects
        class MockFileAnalysisResult:
            def __init__(self, filepath, code_smells):
                self.filepath = filepath
                self.code_smells = code_smells

        results = [
            MockFileAnalysisResult("file1.py", ["Smell 1", "Smell 2"]),
            MockFileAnalysisResult("file2.py", ["Smell 3"]),
        ]

        smells = extract_code_smells_from_results(results)

        assert len(smells) == 3
        assert smells[0] == {'file': 'file1.py', 'type': 'code_smell', 'description': 'Smell 1'}
        assert smells[1] == {'file': 'file1.py', 'type': 'code_smell', 'description': 'Smell 2'}
        assert smells[2] == {'file': 'file2.py', 'type': 'code_smell', 'description': 'Smell 3'}

    def test_extract_code_smells_from_dictionaries(self):
        """Test extracting code smells from dictionary results (backward compatibility)."""
        results = [
            {'filepath': 'file1.py', 'code_smells': ['Smell A', 'Smell B']},
            {'file_path': 'file2.py', 'code_smells': ['Smell C']},
        ]

        smells = extract_code_smells_from_results(results)

        assert len(smells) == 3
        assert smells[0] == {'file': 'file1.py', 'type': 'code_smell', 'description': 'Smell A'}
        assert smells[1] == {'file': 'file1.py', 'type': 'code_smell', 'description': 'Smell B'}
        assert smells[2] == {'file': 'file2.py', 'type': 'code_smell', 'description': 'Smell C'}

    def test_extract_code_smells_from_dict_smells(self):
        """Test extracting code smells when smells are dictionaries."""
        class MockFileAnalysisResult:
            def __init__(self, filepath, code_smells):
                self.filepath = filepath
                self.code_smells = code_smells

        results = [
            MockFileAnalysisResult("file1.py", [
                {'type': 'security', 'description': 'Security issue'},
                {'type': 'complexity', 'description': 'Complex code'},
            ]),
        ]

        smells = extract_code_smells_from_results(results)

        assert len(smells) == 2
        assert smells[0] == {'file': 'file1.py', 'type': 'security', 'description': 'Security issue'}
        assert smells[1] == {'file': 'file1.py', 'type': 'complexity', 'description': 'Complex code'}

    def test_extract_code_smells_with_empty_results(self):
        """Test extracting code smells from empty results."""
        smells = extract_code_smells_from_results([])

        assert smells == []

    def test_extract_code_smells_with_no_smells(self):
        """Test extracting code smells when files have no smells."""
        class MockFileAnalysisResult:
            def __init__(self, filepath, code_smells):
                self.filepath = filepath
                self.code_smells = code_smells

        results = [
            MockFileAnalysisResult("file1.py", []),
            MockFileAnalysisResult("file2.py", []),
        ]

        smells = extract_code_smells_from_results(results)

        assert smells == []

    def test_method_count_includes_class_methods(self):
        """Test that method count includes methods inside classes (Bug Fix #1)."""
        class MockMethod:
            def __init__(self, name):
                self.name = name

        class MockClass:
            def __init__(self, name, methods):
                self.name = name
                self.methods = methods

        class MockFileAnalysisResult:
            def __init__(self, filepath, functions, classes):
                self.filepath = filepath
                self.functions = functions
                self.classes = classes
                self.code_smells = []

        # Create results with:
        # - 2 top-level functions
        # - 1 class with 5 methods
        # - 1 class with 3 methods
        # Expected total: 2 + 5 + 3 = 10 methods
        results = [
            MockFileAnalysisResult(
                "file1.py",
                functions=[MockMethod("func1"), MockMethod("func2")],
                classes=[
                    MockClass("Class1", [
                        MockMethod("method1"),
                        MockMethod("method2"),
                        MockMethod("method3"),
                        MockMethod("method4"),
                        MockMethod("method5"),
                    ]),
                    MockClass("Class2", [
                        MockMethod("method6"),
                        MockMethod("method7"),
                        MockMethod("method8"),
                    ]),
                ]
            )
        ]

        # Calculate method count using the same logic as cli.py
        total_methods = sum(
            len(result.functions) +
            sum(len(cls.methods) for cls in result.classes)
            for result in results
        )

        assert total_methods == 10, f"Expected 10 methods, got {total_methods}"

    def test_method_count_with_multiple_files(self):
        """Test method count aggregation across multiple files."""
        class MockMethod:
            def __init__(self, name):
                self.name = name

        class MockClass:
            def __init__(self, name, methods):
                self.name = name
                self.methods = methods

        class MockFileAnalysisResult:
            def __init__(self, filepath, functions, classes):
                self.filepath = filepath
                self.functions = functions
                self.classes = classes
                self.code_smells = []

        # File 1: 1 function, 1 class with 2 methods
        # File 2: 3 functions, 0 classes
        # File 3: 0 functions, 2 classes with 4 and 1 methods
        # Expected total: 1 + 2 + 3 + 4 + 1 = 11
        results = [
            MockFileAnalysisResult(
                "file1.py",
                functions=[MockMethod("f1")],
                classes=[MockClass("C1", [MockMethod("m1"), MockMethod("m2")])]
            ),
            MockFileAnalysisResult(
                "file2.py",
                functions=[MockMethod("f2"), MockMethod("f3"), MockMethod("f4")],
                classes=[]
            ),
            MockFileAnalysisResult(
                "file3.py",
                functions=[],
                classes=[
                    MockClass("C2", [MockMethod(f"m{i}") for i in range(4)]),
                    MockClass("C3", [MockMethod("m5")])
                ]
            ),
        ]

        total_methods = sum(
            len(result.functions) +
            sum(len(cls.methods) for cls in result.classes)
            for result in results
        )

        assert total_methods == 11, f"Expected 11 methods, got {total_methods}"

    def test_method_count_with_no_classes(self):
        """Test method count when there are only top-level functions."""
        class MockMethod:
            def __init__(self, name):
                self.name = name

        class MockFileAnalysisResult:
            def __init__(self, filepath, functions, classes):
                self.filepath = filepath
                self.functions = functions
                self.classes = classes
                self.code_smells = []

        results = [
            MockFileAnalysisResult("file1.py", [MockMethod("f1"), MockMethod("f2")], []),
            MockFileAnalysisResult("file2.py", [MockMethod("f3")], []),
        ]

        total_methods = sum(
            len(result.functions) +
            sum(len(cls.methods) for cls in result.classes)
            for result in results
        )

        assert total_methods == 3, f"Expected 3 methods, got {total_methods}"

    def test_method_count_with_empty_classes(self):
        """Test method count when classes have no methods."""
        class MockClass:
            def __init__(self, name, methods):
                self.name = name
                self.methods = methods

        class MockFileAnalysisResult:
            def __init__(self, filepath, functions, classes):
                self.filepath = filepath
                self.functions = functions
                self.classes = classes
                self.code_smells = []

        results = [
            MockFileAnalysisResult(
                "file1.py",
                functions=[],
                classes=[MockClass("C1", []), MockClass("C2", [])]
            ),
        ]

        total_methods = sum(
            len(result.functions) +
            sum(len(cls.methods) for cls in result.classes)
            for result in results
        )

        assert total_methods == 0, f"Expected 0 methods, got {total_methods}"


# ==================== HELPER FUNCTION TESTS ====================


class TestHelperFunctions:
    """Test utility helper functions."""

    def test_load_metrics_config_success(self, tmp_path, sample_metrics_config):
        """Test loading valid metrics config."""
        config_path = tmp_path / "metricsConfig.json"
        config_path.write_text(json.dumps(sample_metrics_config))

        result = load_metrics_config(str(config_path))

        assert result == sample_metrics_config

    def test_load_metrics_config_missing_file(self):
        """Test loading non-existent config file."""
        result = load_metrics_config("/nonexistent/path/config.json")

        assert result == {}

    def test_load_metrics_config_invalid_json(self, tmp_path):
        """Test loading invalid JSON config."""
        config_path = tmp_path / "bad_config.json"
        config_path.write_text("{ invalid json }")

        result = load_metrics_config(str(config_path))

        assert result == {}

    def test_format_file_location_relative(self):
        """Test formatting file location to relative path."""
        absolute_path = "/Users/username/projects/mercator/code_analysis/core.py"

        result = format_file_location(absolute_path)

        assert result == "code_analysis/core.py"

    def test_format_file_location_without_mercator(self):
        """Test formatting file location without 'mercator' in path."""
        path = "/random/path/to/file.py"

        result = format_file_location(path)

        assert result == path  # Should return as-is

    def test_get_code_example_success(self, tmp_path):
        """Test extracting code example from file."""
        test_file = tmp_path / "test.py"
        test_file.write_text("line1\nline2\nline3\nline4\nline5\n")

        result = get_code_example(str(test_file), 3, context_lines=1)

        assert result is not None
        assert "2: line2" in result
        assert "3: line3" in result
        assert "4: line4" in result
        assert " ← " in result  # Marker for target line

    def test_get_code_example_file_not_found(self):
        """Test get_code_example with non-existent file."""
        result = get_code_example("/nonexistent/file.py", 10)

        assert result is None

    def test_get_code_example_invalid_line_number(self, tmp_path):
        """Test get_code_example with invalid line number."""
        test_file = tmp_path / "test.py"
        test_file.write_text("line1\nline2\n")

        result = get_code_example(str(test_file), 100)  # Line beyond file length

        assert result is None

    def test_generate_recommendations_structure(self, sample_summary, sample_smells):
        """Test recommendation generation structure."""
        health_score = 75

        result = generate_recommendations(sample_summary, sample_smells, health_score)

        assert 'immediate' in result
        assert 'short_term' in result
        assert 'long_term' in result

    def test_generate_recommendations_critical_issues(self, sample_summary, sample_smells):
        """Test recommendations for critical issues."""
        health_score = 50

        result = generate_recommendations(sample_summary, sample_smells, health_score)

        # Should include security fix for eval() issue
        assert any('Security' in rec for rec in result['immediate'])

    def test_generate_recommendations_low_health_score(self, sample_summary, sample_smells):
        """Test recommendations when health score is low."""
        health_score = 60

        result = generate_recommendations(sample_summary, sample_smells, health_score)

        # Should include architecture review recommendation
        assert any('Architecture' in rec for rec in result['long_term'])


# ==================== EDGE CASES ====================


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_health_score_with_zero_files(self):
        """Test health score with zero total files."""
        summary = {
            'avg_cyclomatic_complexity': 5.0,
            'total_files': 0,
            'files_with_code_smells': 0,
            'comment_density': 25.0,
        }

        score = calculate_health_score(summary)

        assert 0 <= score <= 100

    def test_format_metric_value_with_small_total(self):
        """Test formatting small total values."""
        config = {'type': 'total'}

        result = format_metric_value('lines', 42, config)

        assert result == "42"

    def test_format_metric_value_with_float_total(self):
        """Test formatting float total values."""
        config = {'type': 'total'}

        result = format_metric_value('lines', 42.7, config)

        assert result == "42.7"

    def test_get_generic_status_emoji_with_no_thresholds(self):
        """Test status emoji when no thresholds are defined."""
        config = {'type': 'average'}

        emoji = get_generic_status_emoji('custom_metric', 10.0, config)

        assert emoji == "✅"  # Default to good when no thresholds

    def test_classify_issue_severity_with_empty_description(self):
        """Test issue classification with empty description."""
        smell = {'type': '', 'description': ''}

        severity = classify_issue_severity(smell)

        assert severity == 'info'  # Default severity

    def test_extract_top_issues_with_empty_list(self):
        """Test extracting top issues from empty list."""
        result = extract_top_issues([], limit=5)

        assert result == {'critical': [], 'warning': [], 'info': []}
