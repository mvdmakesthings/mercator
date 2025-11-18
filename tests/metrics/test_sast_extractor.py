"""
Tests for SASTExtractor.

This module tests SAST (Static Application Security Testing) functionality,
including Bandit integration for Python and ESLint security plugin for JavaScript/TypeScript.

Tests cover:
- Bandit integration with real vulnerability detection
- ESLint security integration
- SARIF-like output formatting
- Metrics calculation
- Error handling and graceful degradation
- Tool availability detection
"""

import subprocess
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from code_analysis.metrics.extractors.sast import SASTExtractor


class TestSASTExtractor:
    """Test suite for SASTExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SASTExtractor()
        self.fixtures_base = Path(__file__).parent.parent / "code_samples" / "sast"

    # ========================================================================
    # 1. Metadata Tests (2 tests)
    # ========================================================================

    def test_extractor_metadata(self):
        """Test that extractor has correct name."""
        assert self.extractor.name == "sast"

    def test_extractor_dependencies(self):
        """Test that extractor has no dependencies."""
        assert self.extractor.depends_on == []

    # ========================================================================
    # 2. Empty Input Tests (5 tests)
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

    def test_clean_python_code(self):
        """Test clean Python code with no vulnerabilities."""
        fixture_path = self.fixtures_base / "python" / "clean_code.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        # Clean code should have minimal or no findings
        # Note: Bandit might flag some things, but security_score should be high
        assert result["security_score"] >= 80.0

    # ========================================================================
    # 3. Python Bandit Integration Tests (7 tests)
    # ========================================================================

    @pytest.mark.slow
    @pytest.mark.integration
    def test_bandit_sql_injection_detection(self):
        """Test Bandit detects SQL injection vulnerabilities."""
        fixture_path = self.fixtures_base / "python" / "sql_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        # Should detect SQL injection vulnerabilities
        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check that SQL injection category is present
        findings = result["findings"]
        sql_findings = [f for f in findings if "SQL" in f.get("category", "")]

        # Bandit should detect SQL injection (test B608)
        assert len(sql_findings) > 0

    @pytest.mark.slow
    @pytest.mark.integration
    def test_bandit_command_injection_detection(self):
        """Test Bandit detects command injection vulnerabilities."""
        fixture_path = self.fixtures_base / "python" / "command_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for command injection findings
        findings = result["findings"]
        cmd_findings = [f for f in findings if "Command Injection" in f.get("category", "")]

        assert len(cmd_findings) > 0

    @pytest.mark.slow
    @pytest.mark.integration
    def test_bandit_code_injection_detection(self):
        """Test Bandit detects code injection (eval/exec) vulnerabilities."""
        fixture_path = self.fixtures_base / "python" / "code_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for code injection findings (eval/exec)
        findings = result["findings"]
        code_injection = [f for f in findings if "Code Injection" in f.get("category", "")]

        assert len(code_injection) > 0

    @pytest.mark.slow
    @pytest.mark.integration
    def test_bandit_hardcoded_password_detection(self):
        """Test Bandit detects hardcoded passwords."""
        fixture_path = self.fixtures_base / "python" / "hardcoded_secrets.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for hardcoded credential findings
        findings = result["findings"]
        password_findings = [f for f in findings if "Hardcoded" in f.get("category", "")]

        assert len(password_findings) > 0

    @pytest.mark.slow
    @pytest.mark.integration
    def test_bandit_weak_crypto_detection(self):
        """Test Bandit detects weak cryptography."""
        fixture_path = self.fixtures_base / "python" / "weak_crypto.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for weak cryptography findings
        findings = result["findings"]
        crypto_findings = [f for f in findings if "Crypto" in f.get("category", "")]

        assert len(crypto_findings) > 0

    @pytest.mark.slow
    @pytest.mark.integration
    def test_bandit_insecure_deserialization_detection(self):
        """Test Bandit detects insecure deserialization."""
        fixture_path = self.fixtures_base / "python" / "insecure_deserialization.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        assert result["total_security_findings"] > 0
        assert result["has_security_issues"] is True

        # Check for deserialization findings
        findings = result["findings"]
        deser_findings = [f for f in findings if "Deserialization" in f.get("category", "")]

        assert len(deser_findings) > 0

    def test_bandit_sarif_output_format(self):
        """Test that Bandit findings are formatted in SARIF-like structure."""
        fixture_path = self.fixtures_base / "python" / "code_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        findings = result["findings"]
        assert len(findings) > 0

        # Validate SARIF-like structure
        for finding in findings:
            assert "rule_id" in finding
            assert "rule_name" in finding
            assert "severity" in finding
            assert "confidence" in finding
            assert "message" in finding
            assert "line" in finding
            assert "file_path" in finding
            assert "tool" in finding
            assert "category" in finding

            # Validate severity values
            assert finding["severity"] in ["critical", "high", "medium", "low"]

            # Validate confidence values
            assert finding["confidence"] in ["high", "medium", "low"]

            # Validate tool is Bandit
            assert finding["tool"] == "bandit"

    # ========================================================================
    # 4. JavaScript ESLint Integration Tests (5 tests)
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
    # 5. Metrics Calculation Tests (6 tests)
    # ========================================================================

    def test_metrics_severity_counts(self):
        """Test severity-based counting in metrics."""
        fixture_path = self.fixtures_base / "python" / "code_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        # Verify severity counts add up
        total = (
            result["critical_findings"]
            + result["high_severity_findings"]
            + result["medium_severity_findings"]
            + result["low_severity_findings"]
        )

        assert total == result["total_security_findings"]

    def test_metrics_findings_by_tool(self):
        """Test findings_by_tool metric."""
        fixture_path = self.fixtures_base / "python" / "code_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        assert "findings_by_tool" in result
        assert isinstance(result["findings_by_tool"], dict)

        # Should have bandit counts
        if result["total_security_findings"] > 0:
            assert "bandit" in result["findings_by_tool"]

    def test_metrics_findings_by_category(self):
        """Test findings_by_category metric."""
        fixture_path = self.fixtures_base / "python" / "code_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        assert "findings_by_category" in result
        assert isinstance(result["findings_by_category"], dict)

        # Should have at least one category
        if result["total_security_findings"] > 0:
            assert len(result["findings_by_category"]) > 0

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
        fixture_path = self.fixtures_base / "python" / "code_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        assert "high_confidence_findings" in result
        assert isinstance(result["high_confidence_findings"], int)
        assert result["high_confidence_findings"] >= 0

    # ========================================================================
    # 6. Error Handling Tests (4 tests)
    # ========================================================================

    @patch('subprocess.run')
    def test_bandit_not_installed(self, mock_run):
        """Test graceful degradation when Bandit not installed."""
        # Simulate Bandit not found
        mock_run.side_effect = FileNotFoundError()

        result = self.extractor.extract(
            code="print('test')",
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": "test.py",
            },
        )

        # Should return empty metrics, not crash
        assert result["total_security_findings"] == 0
        assert result["security_score"] == 100.0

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
    def test_bandit_timeout(self, mock_run):
        """Test handling of Bandit timeout."""
        # Simulate timeout
        mock_run.side_effect = subprocess.TimeoutExpired(cmd="bandit", timeout=60)

        result = self.extractor.extract(
            code="print('test')",
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": "test.py",
            },
        )

        # Should return empty metrics, not crash
        assert result["total_security_findings"] == 0
        assert result["security_score"] == 100.0

    @patch('subprocess.run')
    def test_bandit_json_parse_error(self, mock_run):
        """Test handling of invalid JSON from Bandit."""
        # Simulate invalid JSON output
        mock_result = MagicMock()
        mock_result.stdout = "INVALID JSON {{"
        mock_result.returncode = 0
        mock_run.return_value = mock_result

        result = self.extractor.extract(
            code="print('test')",
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": "test.py",
            },
        )

        # Should return empty metrics, not crash
        assert result["total_security_findings"] == 0
        assert result["security_score"] == 100.0

    # ========================================================================
    # 7. OWASP and CWE Mapping Tests (3 tests)
    # ========================================================================

    def test_owasp_mapping_bandit(self):
        """Test OWASP category mapping for Bandit findings."""
        fixture_path = self.fixtures_base / "python" / "sql_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        findings = result["findings"]

        # At least some findings should have OWASP mappings
        owasp_findings = [f for f in findings if f.get("owasp")]
        assert len(owasp_findings) > 0

        # Validate OWASP format
        for finding in owasp_findings:
            assert finding["owasp"].startswith("A")
            assert ":2021" in finding["owasp"]

    def test_cwe_mapping_bandit(self):
        """Test CWE ID mapping for Bandit findings."""
        fixture_path = self.fixtures_base / "python" / "code_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        findings = result["findings"]

        # Some findings should have CWE IDs
        cwe_findings = [f for f in findings if f.get("cwe_id")]
        assert len(cwe_findings) > 0

        # Validate CWE ID is an integer
        for finding in cwe_findings:
            assert isinstance(finding["cwe_id"], int)

    def test_more_info_urls(self):
        """Test that findings include more_info URLs."""
        fixture_path = self.fixtures_base / "python" / "code_injection.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": str(fixture_path),
            },
        )

        findings = result["findings"]
        assert len(findings) > 0

        # All findings should have more_info
        for finding in findings:
            assert "more_info" in finding
            assert isinstance(finding["more_info"], str)

            # Should be a URL
            if finding["more_info"]:
                assert finding["more_info"].startswith("http")

    # ========================================================================
    # 8. Integration Tests (2 tests)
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

    def test_multiple_vulnerability_types(self):
        """Test detection of multiple vulnerability types in one file."""
        # Create code with multiple issues
        code = """
import sqlite3
import os

def bad_function(user_id, filename):
    # SQL injection
    query = f"SELECT * FROM users WHERE id = '{user_id}'"

    # Command injection
    os.system(f"cat {filename}")

    # Code injection
    eval(user_id)
"""

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={
                "language": "python",
                "file_path": "multi_vuln.py",
            },
        )

        # Should detect multiple issues
        assert result["total_security_findings"] >= 3

        # Should have multiple categories
        assert len(result["findings_by_category"]) >= 2

        # Security score should be impacted
        assert result["security_score"] < 70.0


    # =========================================================================
    # Section 9: Edge Cases and Error Handling
    # =========================================================================

    @patch('subprocess.run')
    def test_bandit_no_stdout_output(self, mock_run):
        """Test Bandit with no stdout output returns empty results."""
        mock_result = MagicMock()
        mock_result.stdout = ""  # Empty output
        mock_result.returncode = 0
        mock_run.return_value = mock_result

        result = self.extractor.extract(
            code="print('clean code')",
            classes=[],
            functions=[],
            context={"language": "python", "file_path": "test.py"}
        )

        assert result["total_security_findings"] == 0
        assert result["findings"] == []

    def test_bandit_report_no_results_key(self):
        """Test Bandit report parsing with missing 'results' key."""
        bandit_report = {"errors": [], "metrics": {}}  # No "results" key

        findings = self.extractor._parse_bandit_results(
            bandit_report,
            file_path="test.py"
        )

        assert findings == []

    def test_bandit_malformed_cwe_info(self):
        """Test Bandit report with non-dict CWE info."""
        bandit_report = {
            "results": [{
                "test_id": "B101",
                "test_name": "assert_used",
                "issue_severity": "LOW",
                "issue_confidence": "HIGH",
                "issue_text": "Use of assert detected",
                "line_number": 5,
                "more_info": "https://example.com",
                "issue_cwe": "invalid_string"  # Not a dict
            }]
        }

        findings = self.extractor._parse_bandit_results(bandit_report, "test.py")

        assert len(findings) == 1
        assert findings[0]["cwe_id"] is None

    def test_bandit_missing_fields_defaults(self):
        """Test Bandit report with minimal/missing fields uses defaults."""
        bandit_report = {
            "results": [{
                # Minimal data, most fields missing
            }]
        }

        findings = self.extractor._parse_bandit_results(bandit_report, "test.py")

        assert len(findings) == 1
        assert findings[0]["rule_id"] == "UNKNOWN"
        assert findings[0]["severity"] == "medium"
        assert findings[0]["line"] == 0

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
        # Skip npm prefix call, raise RuntimeError for ESLint
        def run_side_effect(*args, **kwargs):
            cmd = args[0]
            if 'npm' in cmd[0]:
                result = MagicMock()
                result.returncode = 1
                return result
            else:
                raise RuntimeError("Unexpected error")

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


    # =========================================================================
    # Section 10: Mapping Functions
    # =========================================================================

    def test_map_to_owasp_known_mappings(self):
        """Test Bandit OWASP mapping for known test names."""
        # Test known Bandit test -> OWASP mappings
        assert self.extractor._map_to_owasp("B608", "sql_injection") == "A03:2021-Injection"
        assert self.extractor._map_to_owasp("B105", "hardcoded_password") == "A02:2021-Cryptographic-Failures"
        assert self.extractor._map_to_owasp("B101", "assert_used") == "A01:2021-Broken-Access-Control"

    def test_map_to_owasp_unknown_test(self):
        """Test Bandit OWASP mapping returns None for unknown test names."""
        result = self.extractor._map_to_owasp("B999", "unknown_test_name")

        assert result is None

    def test_map_eslint_to_owasp_known_mappings(self):
        """Test ESLint OWASP mapping for known rules."""
        assert self.extractor._map_eslint_to_owasp("detect-eval-with-expression") == "A03:2021-Injection"
        assert self.extractor._map_eslint_to_owasp("detect-buffer-noassert") == "A05:2021-Security-Misconfiguration"
        assert self.extractor._map_eslint_to_owasp("detect-possible-timing-attacks") == "A02:2021-Cryptographic-Failures"

    def test_map_eslint_to_owasp_unknown_rule(self):
        """Test ESLint OWASP mapping returns None for unknown rules."""
        result = self.extractor._map_eslint_to_owasp("unknown-rule")

        assert result is None
