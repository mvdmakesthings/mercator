"""
Tests for SecretDetectionExtractor - Gitleaks Integration Tests.

This module tests integration with the Gitleaks external tool for enhanced
secret detection, including error handling, result parsing, and secret merging.
"""

import pytest

from code_analysis.metrics.extractors.secret_detection import SecretDetectionExtractor


class TestGitleaksIntegration:
    """Test Gitleaks integration functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SecretDetectionExtractor()

    def test_gitleaks_not_installed(self):
        """Test graceful handling when Gitleaks is not installed."""
        from unittest.mock import patch
        import subprocess

        code = 'AWS_KEY = "AKIAIOSFODNN7REALKEY"'

        # Mock subprocess.run to raise FileNotFoundError (Gitleaks not found)
        with patch('subprocess.run', side_effect=FileNotFoundError()):
            result = self.extractor.extract(
                code=code,
                classes=[],
                functions=[],
                ast_root=None,
                context={"file_path": "/tmp/test.py"},
            )

            # Should still detect secrets with built-in patterns
            assert result["total_secrets_found"] >= 1
            assert "aws_access_key" in result["secrets_by_type"]
            # No Gitleaks results should be added
            assert all("source" not in s or s.get("source") != "gitleaks" for s in result["secrets"])

    @pytest.mark.slow
    @pytest.mark.integration
    def test_gitleaks_timeout(self):
        """Test handling of Gitleaks timeout."""
        from unittest.mock import patch
        import subprocess

        code = 'AWS_KEY = "AKIAIOSFODNN7REALKEY"'

        # Mock subprocess.run to raise TimeoutExpired
        with patch('subprocess.run', side_effect=subprocess.TimeoutExpired('gitleaks', 30)):
            result = self.extractor.extract(
                code=code,
                classes=[],
                functions=[],
                ast_root=None,
                context={"file_path": "/tmp/test.py"},
            )

            # Should still detect secrets with built-in patterns
            assert result["total_secrets_found"] >= 1
            assert "aws_access_key" in result["secrets_by_type"]

    def test_gitleaks_json_parse_error(self):
        """Test handling of invalid Gitleaks JSON output."""
        from unittest.mock import patch, Mock

        code = 'AWS_KEY = "AKIAIOSFODNN7REALKEY"'

        # Mock subprocess.run to return invalid JSON
        mock_result = Mock()
        mock_result.stdout = "Invalid JSON {{{{"
        mock_result.returncode = 0

        with patch('subprocess.run', return_value=mock_result):
            result = self.extractor.extract(
                code=code,
                classes=[],
                functions=[],
                ast_root=None,
                context={"file_path": "/tmp/test.py"},
            )

            # Should still detect secrets with built-in patterns
            assert result["total_secrets_found"] >= 1
            assert "aws_access_key" in result["secrets_by_type"]

    def test_gitleaks_empty_output(self):
        """Test handling of empty Gitleaks output."""
        from unittest.mock import patch, Mock

        code = 'AWS_KEY = "AKIAIOSFODNN7REALKEY"'

        # Mock subprocess.run to return empty output
        mock_result = Mock()
        mock_result.stdout = ""
        mock_result.returncode = 0

        with patch('subprocess.run', return_value=mock_result):
            result = self.extractor.extract(
                code=code,
                classes=[],
                functions=[],
                ast_root=None,
                context={"file_path": "/tmp/test.py"},
            )

            # Should still detect secrets with built-in patterns
            assert result["total_secrets_found"] >= 1

    @pytest.mark.slow
    @pytest.mark.integration
    def test_gitleaks_successful_detection(self):
        """Test successful Gitleaks integration with valid JSON output."""
        from unittest.mock import patch, Mock
        import json

        code = 'AWS_KEY = "AKIAIOSFODNN7REALKEY"'

        # Mock Gitleaks finding
        gitleaks_findings = [
            {
                "Description": "AWS Access Key",
                "StartLine": 1,
                "EndLine": 1,
                "StartColumn": 10,
                "EndColumn": 29,
                "Match": "AKIAIOSFODNN7REALKEY",
                "Secret": "AKIAIOSFODNN7REALKEY",
                "File": "/tmp/test.py",
                "RuleID": "aws-access-token",
                "Entropy": 4.5,
            }
        ]

        mock_result = Mock()
        mock_result.stdout = json.dumps(gitleaks_findings)
        mock_result.returncode = 1  # Gitleaks returns 1 when secrets found

        with patch('subprocess.run', return_value=mock_result):
            result = self.extractor.extract(
                code=code,
                classes=[],
                functions=[],
                ast_root=None,
                context={"file_path": "/tmp/test.py"},
            )

            # Should detect secrets from both built-in and Gitleaks
            assert result["total_secrets_found"] >= 1
            assert "aws_access_key" in result["secrets_by_type"]

    def test_parse_gitleaks_results_multiple_findings(self):
        """Test parsing multiple Gitleaks findings."""
        gitleaks_findings = [
            {
                "Description": "AWS Access Key",
                "StartLine": 1,
                "Match": "AKIAIOSFODNN7REALKEY",
                "Secret": "AKIAIOSFODNN7REALKEY",
                "RuleID": "aws-access-token",
            },
            {
                "Description": "GitHub Personal Access Token",
                "StartLine": 2,
                "Match": "ghp_1234567890abcdefghijklmnopqrstuvwxyzAB",
                "Secret": "ghp_1234567890abcdefghijklmnopqrstuvwxyzAB",
                "RuleID": "github-pat",
            },
            {
                "Description": "Private Key",
                "StartLine": 5,
                "Match": "-----BEGIN RSA PRIVATE KEY-----",
                "Secret": "-----BEGIN RSA PRIVATE KEY-----",
                "RuleID": "private-key",
            }
        ]

        parsed = self.extractor._parse_gitleaks_results(gitleaks_findings)

        assert len(parsed) == 3
        assert parsed[0]["type"] == "aws_access_key"
        assert parsed[0]["severity"] == "critical"
        assert parsed[1]["type"] == "github_token"
        assert parsed[1]["severity"] == "high"
        assert parsed[2]["type"] == "private_key_rsa"
        assert parsed[2]["severity"] == "critical"

    def test_map_gitleaks_rule_known_rules(self):
        """Test mapping of known Gitleaks rule IDs."""
        test_cases = [
            ("aws-access-token", "aws_access_key"),
            ("aws-secret-key", "aws_secret_key"),
            ("github-pat", "github_token"),
            ("github-oauth", "github_oauth_token"),
            ("slack-access-token", "slack_token"),
            ("slack-webhook-url", "slack_webhook"),
            ("stripe-access-token", "stripe_api_key"),
            ("google-api-key", "google_api_key"),
            ("jwt", "jwt_token"),
        ]

        for gitleaks_rule, expected_type in test_cases:
            result = self.extractor._map_gitleaks_rule(gitleaks_rule)
            assert result == expected_type, f"Failed to map {gitleaks_rule} to {expected_type}"

    def test_map_gitleaks_rule_unknown_rule(self):
        """Test mapping of unknown Gitleaks rule IDs."""
        unknown_rule = "custom-secret-pattern"
        result = self.extractor._map_gitleaks_rule(unknown_rule)
        assert result == f"gitleaks_{unknown_rule}"

    def test_merge_secrets_no_duplicates(self):
        """Test merging secrets with no duplicates."""
        builtin_secrets = [
            {"type": "aws_access_key", "line": 1, "snippet": "...", "confidence": 0.9, "severity": "critical", "entropy": 4.0},
            {"type": "github_token", "line": 2, "snippet": "...", "confidence": 0.8, "severity": "high", "entropy": 4.2},
        ]

        gitleaks_secrets = [
            {"type": "slack_webhook", "line": 3, "snippet": "...", "confidence": 0.85, "severity": "high", "entropy": 4.1, "source": "gitleaks"},
        ]

        merged = self.extractor._merge_secrets(builtin_secrets, gitleaks_secrets)

        assert len(merged) == 3
        # All three unique secrets should be present
        types = [s["type"] for s in merged]
        assert "aws_access_key" in types
        assert "github_token" in types
        assert "slack_webhook" in types

    def test_merge_secrets_with_duplicates_keep_higher_confidence(self):
        """Test merging secrets with duplicates - keeps higher confidence."""
        builtin_secrets = [
            {"type": "aws_access_key", "line": 1, "snippet": "...", "confidence": 0.7, "severity": "critical", "entropy": 3.8},
        ]

        # Gitleaks found same secret with higher confidence
        gitleaks_secrets = [
            {"type": "aws_access_key", "line": 1, "snippet": "...", "confidence": 0.95, "severity": "critical", "entropy": 4.5, "source": "gitleaks"},
        ]

        merged = self.extractor._merge_secrets(builtin_secrets, gitleaks_secrets)

        assert len(merged) == 1
        # Should keep Gitleaks version with higher confidence
        assert merged[0]["confidence"] == 0.95
        assert merged[0].get("source") == "gitleaks"

    def test_classify_severity_with_low_confidence(self):
        """Test severity downgrading for low confidence detections."""
        # Critical secret with low confidence should be downgraded to high
        severity = self.extractor._classify_severity("aws_access_key", confidence=0.4)
        assert severity == "high"

        # High severity with low confidence should be downgraded to medium
        severity = self.extractor._classify_severity("github_token", confidence=0.3)
        assert severity == "medium"

        # Medium severity with low confidence should be downgraded to low
        severity = self.extractor._classify_severity("generic_api_key", confidence=0.45)
        assert severity == "low"

        # Low severity stays low
        severity = self.extractor._classify_severity("password_assignment", confidence=0.2)
        assert severity == "low"

    def test_run_gitleaks_no_file_path(self):
        """Test _run_gitleaks when no file path is provided."""
        result = self.extractor._run_gitleaks(None)
        assert result == []

    def test_run_gitleaks_nonexistent_file(self):
        """Test _run_gitleaks when file doesn't exist."""
        result = self.extractor._run_gitleaks("/nonexistent/file.py")
        assert result == []

    @pytest.mark.slow
    @pytest.mark.integration
    def test_run_gitleaks_general_exception(self):
        """Test _run_gitleaks handling of unexpected exceptions."""
        from unittest.mock import patch
        import os
        import subprocess

        # Create a temporary file
        test_file = "/tmp/test_gitleaks.py"
        with open(test_file, 'w') as f:
            f.write('AWS_KEY = "AKIAIOSFODNN7REALKEY"')

        try:
            # Mock subprocess.run to raise OSError (which IS handled in the code)
            with patch('subprocess.run', side_effect=OSError("File system error")):
                result = self.extractor._run_gitleaks(test_file)
                assert result == []
        finally:
            # Clean up
            if os.path.exists(test_file):
                os.remove(test_file)

    def test_parse_gitleaks_results_with_entropy(self):
        """Test parsing Gitleaks results that include entropy values."""
        gitleaks_findings = [
            {
                "Description": "Stripe API Key",
                "StartLine": 10,
                "Match": "sk_live_1234567890abcdefghijklmnopqrstuvwxyz",
                "Secret": "sk_live_1234567890abcdefghijklmnopqrstuvwxyz",
                "RuleID": "stripe-access-token",
                "Entropy": 4.8,  # High entropy from Gitleaks
            }
        ]

        parsed = self.extractor._parse_gitleaks_results(gitleaks_findings)

        assert len(parsed) == 1
        assert parsed[0]["type"] == "stripe_api_key"
        assert parsed[0]["severity"] == "critical"
        assert parsed[0]["entropy"] > 0.0
        assert "source" in parsed[0]
        assert parsed[0]["source"] == "gitleaks"

    def test_parse_gitleaks_results_without_entropy(self):
        """Test parsing Gitleaks results without entropy values (calculates own)."""
        gitleaks_findings = [
            {
                "Description": "Generic Token",
                "StartLine": 5,
                "Match": "api_key_1234567890abcdefghijklmnop",
                "Secret": "api_key_1234567890abcdefghijklmnop",
                "RuleID": "generic-api-key",
                # No Entropy field - should calculate
            }
        ]

        parsed = self.extractor._parse_gitleaks_results(gitleaks_findings)

        assert len(parsed) == 1
        assert parsed[0]["type"] == "generic_api_key"
        # Should have calculated entropy
        assert "entropy" in parsed[0]
        assert parsed[0]["entropy"] > 0.0

    def test_parse_gitleaks_results_severity_mapping(self):
        """Test severity assignment based on Gitleaks descriptions."""
        test_cases = [
            # Critical: AWS
            {
                "Description": "AWS Secret Access Key",
                "StartLine": 1,
                "Match": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYzAbCdEfGhI",
                "Secret": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYzAbCdEfGhI",
                "RuleID": "aws-secret-key",
            },
            # Critical: Stripe
            {
                "Description": "Stripe Live API Key",
                "StartLine": 2,
                "Match": "sk_live_test",
                "Secret": "sk_live_test",
                "RuleID": "stripe-access-token",
            },
            # Critical: Private Key
            {
                "Description": "Private Key Found",
                "StartLine": 3,
                "Match": "-----BEGIN RSA PRIVATE KEY-----",
                "Secret": "-----BEGIN RSA PRIVATE KEY-----",
                "RuleID": "private-key",
            },
            # High: GitHub
            {
                "Description": "GitHub Token Detected",
                "StartLine": 4,
                "Match": "ghp_test",
                "Secret": "ghp_test",
                "RuleID": "github-pat",
            },
            # High: Slack
            {
                "Description": "Slack Token",
                "StartLine": 5,
                "Match": "xoxb-test",
                "Secret": "xoxb-test",
                "RuleID": "slack-access-token",
            },
            # Medium: Generic
            {
                "Description": "Generic Secret",
                "StartLine": 6,
                "Match": "generic_secret",
                "Secret": "generic_secret",
                "RuleID": "generic-api-key",
            },
        ]

        parsed = self.extractor._parse_gitleaks_results(test_cases)

        assert len(parsed) == 6
        # Check severity assignments
        assert parsed[0]["severity"] == "critical"  # AWS
        assert parsed[1]["severity"] == "critical"  # Stripe
        assert parsed[2]["severity"] == "critical"  # Private key
        assert parsed[3]["severity"] == "high"      # GitHub
        assert parsed[4]["severity"] == "high"      # Slack
        assert parsed[5]["severity"] == "medium"    # Generic
