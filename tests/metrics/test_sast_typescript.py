"""
Tests for SASTExtractor - TypeScript (ESLint).

This module tests TypeScript SAST functionality using ESLint security plugin.

Tests cover:
- TypeScript support via ESLint
- Type-specific vulnerabilities
- Parser compatibility
"""

import subprocess
from unittest.mock import patch, MagicMock

import pytest

from code_analysis.metrics.extractors.sast import SASTExtractor


class TestSASTTypeScript:
    """Test suite for SASTExtractor - TypeScript/ESLint integration."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SASTExtractor()

    # ========================================================================
    # TypeScript ESLint Integration Tests
    # ========================================================================

    def test_typescript_support(self):
        """Test that TypeScript is supported via ESLint."""
        code = """
        function test(userInput: string) {
            eval(userInput);  // Code injection
        }
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "typescript",
                "file_path": "test.ts",
            },
        )

        # Should detect eval() usage
        assert result["total_security_findings"] > 0

    @patch('subprocess.run')
    def test_eslint_typescript_parser_unavailable(self, mock_run):
        """Test ESLint works without TypeScript parser installed."""
        # npm fails
        npm_result = MagicMock()
        npm_result.returncode = 1

        # ESLint succeeds (parser handled in config)
        eslint_result = MagicMock()
        eslint_result.stdout = '[{"filePath":"test.ts","messages":[],"errorCount":0}]'
        eslint_result.returncode = 0

        mock_run.side_effect = [npm_result, eslint_result]

        result = self.extractor.extract(
            code="const x: number = 1;",
            classes=[],
            functions=[],
            context={"language": "typescript", "file_path": "test.ts"}
        )

        # Should still work, just without TypeScript-specific parsing
        assert result["total_security_findings"] == 0
