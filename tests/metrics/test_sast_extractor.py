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
from typing import Dict, Any
from unittest.mock import Mock, patch, MagicMock

import pytest

from code_analysis.metrics.extractors.sast import SASTExtractor
from code_analysis.models import ClassInfo, FunctionInfo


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
