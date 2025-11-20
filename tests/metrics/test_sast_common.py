"""
Tests for SASTExtractor - Common/Shared functionality.

This module tests shared SAST functionality across all languages.

Tests cover:
- Metadata tests
- Empty input tests
- Metrics calculation
- Error handling
- Common edge cases
"""

from unittest.mock import patch, MagicMock

import pytest

from code_analysis.metrics.extractors.sast import SASTExtractor


class TestSASTCommon:
    """Test suite for SASTExtractor - Common functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SASTExtractor()

    # ========================================================================
    # Metadata Tests
    # ========================================================================

    def test_extractor_metadata(self):
        """Test that extractor has correct name."""
        assert self.extractor.name == "sast"

    def test_extractor_dependencies(self):
        """Test that extractor has no dependencies."""
        assert self.extractor.depends_on == []

    # ========================================================================
    # Empty Input Tests
    # ========================================================================

    def test_empty_code(self):
        """Test extraction with empty code."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python"},
        )

        assert result["total_security_findings"] == 0
        assert result["security_score"] == 100.0
        assert result["has_security_issues"] is False
        assert result["findings"] == []

    def test_no_context(self):
        """Test extraction without context."""
        result = self.extractor.extract(
            code="print('Hello')",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_security_findings"] == 0
        assert result["security_score"] == 100.0

    def test_no_language(self):
        """Test extraction without language in context."""
        result = self.extractor.extract(
            code="print('Hello')",
            classes=[],
            functions=[],
            ast_root=None,
            context={"file_path": "test.py"},
        )

        assert result["total_security_findings"] == 0
        assert result["security_score"] == 100.0

    # ========================================================================
    # Metrics Calculation Tests
    # ========================================================================

    def test_metrics_severity_counts(self):
        """Test severity-based counting in metrics."""
        # Create mock findings with known severities
        findings = [
            {"severity": "critical", "confidence": "high", "category": "Test", "tool": "test"},
            {"severity": "high", "confidence": "high", "category": "Test", "tool": "test"},
            {"severity": "medium", "confidence": "medium", "category": "Test", "tool": "test"},
            {"severity": "low", "confidence": "low", "category": "Test", "tool": "test"},
        ]

        metrics = self.extractor._calculate_metrics(findings)

        # Verify severity counts add up
        total = (
            metrics["critical_findings"]
            + metrics["high_severity_findings"]
            + metrics["medium_severity_findings"]
            + metrics["low_severity_findings"]
        )

        assert total == metrics["total_security_findings"]

    def test_metrics_findings_by_tool(self):
        """Test findings_by_tool metric."""
        findings = [
            {"severity": "high", "confidence": "high", "category": "Test", "tool": "bandit"},
            {"severity": "medium", "confidence": "high", "category": "Test", "tool": "bandit"},
        ]

        metrics = self.extractor._calculate_metrics(findings)

        assert "findings_by_tool" in metrics
        assert isinstance(metrics["findings_by_tool"], dict)
        assert "bandit" in metrics["findings_by_tool"]
        assert metrics["findings_by_tool"]["bandit"] == 2

    def test_metrics_findings_by_category(self):
        """Test findings_by_category metric."""
        findings = [
            {"severity": "high", "confidence": "high", "category": "Injection", "tool": "test"},
            {"severity": "medium", "confidence": "high", "category": "Injection", "tool": "test"},
            {"severity": "low", "confidence": "high", "category": "Crypto", "tool": "test"},
        ]

        metrics = self.extractor._calculate_metrics(findings)

        assert "findings_by_category" in metrics
        assert isinstance(metrics["findings_by_category"], dict)
        assert "Injection" in metrics["findings_by_category"]
        assert metrics["findings_by_category"]["Injection"] == 2
        assert "Crypto" in metrics["findings_by_category"]
        assert metrics["findings_by_category"]["Crypto"] == 1

    def test_security_score_calculation(self):
        """Test security score calculation logic."""
        # Create mock findings with known severities
        findings = [
            {"severity": "critical", "confidence": "high", "category": "Test", "tool": "test"},
            {"severity": "high", "confidence": "high", "category": "Test", "tool": "test"},
            {"severity": "medium", "confidence": "medium", "category": "Test", "tool": "test"},
            {"severity": "low", "confidence": "low", "category": "Test", "tool": "test"},
        ]

        metrics = self.extractor._calculate_metrics(findings)

        # Score should be less than 100 due to findings
        assert metrics["security_score"] < 100.0

        # Score should be 100 - (20 + 10 + 5 + 2) = 63
        expected_score = 100.0 - (1*20 + 1*10 + 1*5 + 1*2)
        assert metrics["security_score"] == expected_score

    def test_security_score_floor(self):
        """Test security score floors at 0."""
        # Create many critical findings that would push score below 0
        findings = [
            {"severity": "critical", "confidence": "high", "category": "Test", "tool": "test"}
            for _ in range(10)
        ]

        metrics = self.extractor._calculate_metrics(findings)

        # Score should be floored at 0, not negative
        assert metrics["security_score"] >= 0.0

    def test_high_confidence_count(self):
        """Test high_confidence_findings metric."""
        findings = [
            {"severity": "critical", "confidence": "high", "category": "Test", "tool": "test"},
            {"severity": "high", "confidence": "medium", "category": "Test", "tool": "test"},
            {"severity": "medium", "confidence": "high", "category": "Test", "tool": "test"},
            {"severity": "low", "confidence": "low", "category": "Test", "tool": "test"},
        ]

        metrics = self.extractor._calculate_metrics(findings)

        assert "high_confidence_findings" in metrics
        assert isinstance(metrics["high_confidence_findings"], int)
        assert metrics["high_confidence_findings"] == 2  # 2 high confidence findings
