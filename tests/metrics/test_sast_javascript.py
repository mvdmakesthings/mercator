"""
Tests for SASTExtractor - JavaScript (ESLint).

This module tests JavaScript SAST functionality using ESLint security plugin.

Tests cover:
- ESLint security integration
- eval() injection detection
- Command injection (child_process) detection
- Buffer vulnerability detection
- RegExp and require issue detection
"""

import subprocess
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from code_analysis.metrics.extractors.sast import SASTExtractor


class TestSASTJavaScript:
    """Test suite for SASTExtractor - JavaScript/ESLint integration."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SASTExtractor()
        self.fixtures_base = Path(__file__).parent.parent / "code_samples" / "sast"

    # ========================================================================
    # JavaScript ESLint Integration Tests
    # ========================================================================

    @pytest.mark.slow
    @pytest.mark.integration
    def test_eslint_eval_injection_detection(self):
        """Test ESLint security detects eval() usage."""
        fixture_path = self.fixtures_base / "javascript" / "eval_injection.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "javascript",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for code injection findings
        findings = result["findings"]
        eval_findings = [f for f in findings if "eval" in f.get("rule_name", "").lower()]

        assert len(eval_findings) > 0

    @pytest.mark.slow
    @pytest.mark.integration
    def test_eslint_command_injection_detection(self):
        """Test ESLint security detects child_process usage."""
        fixture_path = self.fixtures_base / "javascript" / "command_injection.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "javascript",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for child process findings
        findings = result["findings"]
        cmd_findings = [f for f in findings if "child" in f.get("rule_name", "").lower()]

        assert len(cmd_findings) > 0

    @pytest.mark.slow
    @pytest.mark.integration
    def test_eslint_buffer_issues_detection(self):
        """Test ESLint security detects buffer vulnerabilities."""
        fixture_path = self.fixtures_base / "javascript" / "buffer_issues.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "javascript",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for buffer findings
        findings = result["findings"]
        buffer_findings = [f for f in findings if "buffer" in f.get("rule_name", "").lower()]

        assert len(buffer_findings) > 0

    @pytest.mark.slow
    @pytest.mark.integration
    def test_eslint_regexp_issues_detection(self):
        """Test ESLint security detects RegExp and require issues."""
        fixture_path = self.fixtures_base / "javascript" / "regexp_issues.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "javascript",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for regexp/require findings
        findings = result["findings"]
        regex_findings = [
            f for f in findings
            if "regexp" in f.get("rule_name", "").lower() or "require" in f.get("rule_name", "").lower()
        ]

        assert len(regex_findings) > 0

    def test_clean_javascript_code(self):
        """Test clean JavaScript code with no vulnerabilities."""
        fixture_path = self.fixtures_base / "javascript" / "clean_code.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "javascript",
                "file_path": str(fixture_path),
            },
        )

        # Clean code should have minimal or no findings
        assert result["security_score"] >= 80.0

    # ========================================================================
    # Error Handling Tests
    # ========================================================================

    @patch('subprocess.run')
    def test_eslint_not_installed(self, mock_run):
        """Test graceful degradation when ESLint not installed."""
        # Simulate ESLint not found
        mock_run.side_effect = FileNotFoundError()

        result = self.extractor.extract(
            code="console.log('test');",
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "javascript",
                "file_path": "test.js",
            },
        )

        # Should return empty metrics, not crash
        assert result["total_security_findings"] == 0
        assert result["security_score"] == 100.0

    @patch('subprocess.run')
    def test_eslint_timeout(self, mock_run):
        """Test ESLint timeout is handled gracefully."""
        # Skip npm prefix call, directly raise timeout for ESLint
        def run_side_effect(*args, **kwargs):
            cmd = args[0]
            if 'npm' in cmd[0]:
                # Return error for npm
                result = MagicMock()
                result.returncode = 1
                return result
            else:
                # Timeout for ESLint
                raise subprocess.TimeoutExpired(cmd="eslint", timeout=60)

        mock_run.side_effect = run_side_effect

        result = self.extractor.extract(
            code="const x = 1;",
            classes=[],
            functions=[],
            context={"language": "javascript", "file_path": "test.js"}
        )

        assert result["total_security_findings"] == 0
        assert result["findings"] == []

    @patch('subprocess.run')
    def test_eslint_unexpected_exception(self, mock_run):
        """Test ESLint handles unexpected exceptions gracefully."""
        # Create a function to handle multiple subprocess calls
        call_count = [0]

        def run_side_effect(*args, **kwargs):
            cmd = args[0]
            call_count[0] += 1

            # First call is npm prefix - return failure
            if call_count[0] == 1:
                result = MagicMock()
                result.returncode = 1
                return result
            # Second call is ESLint - raise OSError (caught by error handler)
            else:
                raise OSError("Unexpected error")

        mock_run.side_effect = run_side_effect

        result = self.extractor.extract(
            code="const x = 1;",
            classes=[],
            functions=[],
            context={"language": "javascript", "file_path": "test.js"}
        )

        assert result["total_security_findings"] == 0

    @patch('subprocess.run')
    def test_eslint_json_parse_error(self, mock_run):
        """Test ESLint with invalid JSON output."""
        # npm prefix fails
        npm_result = MagicMock()
        npm_result.returncode = 1

        # ESLint returns invalid JSON
        eslint_result = MagicMock()
        eslint_result.stdout = "INVALID JSON {{"
        eslint_result.returncode = 0

        mock_run.side_effect = [npm_result, eslint_result]

        result = self.extractor._run_eslint_security(
            code="const x = 1;",
            file_path="test.js",
            language="javascript"
        )

        assert result == []

    @patch('subprocess.run')
    def test_eslint_npm_prefix_success(self, mock_run):
        """Test ESLint with successful npm root -g detection."""
        # npm root -g succeeds
        npm_result = MagicMock()
        npm_result.returncode = 0
        npm_result.stdout = "/usr/local/lib/node_modules\n"

        # ESLint succeeds
        eslint_result = MagicMock()
        eslint_result.stdout = '[{"filePath":"test.js","messages":[],"errorCount":0}]'
        eslint_result.returncode = 0

        mock_run.side_effect = [npm_result, eslint_result]

        result = self.extractor.extract(
            code="const x = 1;",
            classes=[],
            functions=[],
            context={"language": "javascript", "file_path": "test.js"}
        )

        # Verify npm root was called
        assert mock_run.call_count == 2
        assert 'npm' in mock_run.call_args_list[0][0][0][0]

    @patch('subprocess.run')
    def test_eslint_npm_prefix_failure(self, mock_run):
        """Test ESLint continues when npm root -g times out."""
        # npm times out
        # ESLint succeeds
        eslint_result = MagicMock()
        eslint_result.stdout = '[{"filePath":"test.js","messages":[],"errorCount":0}]'
        eslint_result.returncode = 0

        mock_run.side_effect = [
            subprocess.TimeoutExpired(cmd="npm", timeout=5),
            eslint_result
        ]

        result = self.extractor.extract(
            code="const x = 1;",
            classes=[],
            functions=[],
            context={"language": "javascript", "file_path": "test.js"}
        )

        # Should continue despite npm failure
        assert result is not None
        assert result["total_security_findings"] == 0

    @patch('subprocess.run')
    def test_eslint_npm_prefix_nonzero_return(self, mock_run):
        """Test ESLint when npm root -g returns non-zero."""
        # npm fails with non-zero return
        npm_result = MagicMock()
        npm_result.returncode = 1
        npm_result.stdout = ""

        # ESLint succeeds
        eslint_result = MagicMock()
        eslint_result.stdout = '[{"filePath":"test.js","messages":[],"errorCount":0}]'
        eslint_result.returncode = 0

        mock_run.side_effect = [npm_result, eslint_result]

        result = self.extractor.extract(
            code="const x = 1;",
            classes=[],
            functions=[],
            context={"language": "javascript", "file_path": "test.js"}
        )

        assert result is not None

    def test_eslint_filter_non_security_rules(self):
        """Test ESLint parsing filters out non-security rules."""
        eslint_report = [{
            "filePath": "test.js",
            "messages": [
                {
                    "ruleId": "no-unused-vars",  # Not a security rule
                    "severity": 2,
                    "message": "Unused variable",
                    "line": 1
                },
                {
                    "ruleId": "security/detect-eval-with-expression",
                    "severity": 2,
                    "message": "eval detected",
                    "line": 2
                }
            ]
        }]

        findings = self.extractor._parse_eslint_results(eslint_report, "test.js")

        # Should only include security rules
        assert len(findings) == 1
        assert findings[0]["rule_id"] == "security/detect-eval-with-expression"

    def test_eslint_empty_rule_id(self):
        """Test ESLint parsing handles empty/None ruleId."""
        eslint_report = [{
            "filePath": "test.js",
            "messages": [{
                "ruleId": None,
                "severity": 2,
                "message": "Issue",
                "line": 1
            }]
        }]

        findings = self.extractor._parse_eslint_results(eslint_report, "test.js")

        assert findings == []

    def test_eslint_no_messages_key(self):
        """Test ESLint parsing with missing messages array."""
        eslint_report = [{"filePath": "test.js"}]  # No "messages" key

        findings = self.extractor._parse_eslint_results(eslint_report, "test.js")

        assert findings == []

    @patch('subprocess.run')
    def test_eslint_nodejs_globals_allowed(self, mock_run):
        """Test ESLint config allows Node.js globals without errors."""
        # npm fails
        npm_result = MagicMock()
        npm_result.returncode = 1

        # ESLint succeeds with no errors for globals
        eslint_result = MagicMock()
        eslint_result.stdout = '[{"filePath":"test.js","messages":[],"errorCount":0}]'
        eslint_result.returncode = 0

        mock_run.side_effect = [npm_result, eslint_result]

        code = """
        console.log('test');
        process.env.NODE_ENV;
        require('module');
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            context={"language": "javascript", "file_path": "test.js"}
        )

        # Should not report undefined-variable errors
        assert result is not None

    def test_map_eslint_to_owasp_known_mappings(self):
        """Test ESLint OWASP mapping for known rules."""
        assert self.extractor._map_eslint_to_owasp("detect-eval-with-expression") == "A03:2021-Injection"
        assert self.extractor._map_eslint_to_owasp("detect-buffer-noassert") == "A05:2021-Security-Misconfiguration"
        assert self.extractor._map_eslint_to_owasp("detect-possible-timing-attacks") == "A02:2021-Cryptographic-Failures"

    def test_map_eslint_to_owasp_unknown_rule(self):
        """Test ESLint OWASP mapping returns None for unknown rules."""
        result = self.extractor._map_eslint_to_owasp("unknown-rule")

        assert result is None
