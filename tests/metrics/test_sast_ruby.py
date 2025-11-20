"""
Tests for SASTExtractor - Ruby.

This module tests Ruby SAST functionality (currently unsupported).

Tests cover:
- Unsupported language handling
"""

import pytest

from code_analysis.metrics.extractors.sast import SASTExtractor


class TestSASTRuby:
    """Test suite for SASTExtractor - Ruby (unsupported)."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SASTExtractor()

    # ========================================================================
    # Ruby (Unsupported) Tests
    # ========================================================================

    def test_unsupported_language(self):
        """Test extraction with unsupported language."""
        result = self.extractor.extract(
            code="puts 'Hello'",
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "ruby"},
        )

        assert result["total_security_findings"] == 0
        assert result["security_score"] == 100.0
