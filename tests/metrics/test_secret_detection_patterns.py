"""
Tests for SecretDetectionExtractor - Pattern Matching Tests.

This module tests secret type detection, severity classification, and
multi-language pattern matching functionality.

Based on OWASP and CWE-798 guidelines for detecting hard-coded credentials.
"""

from pathlib import Path

import pytest

from code_analysis.metrics.extractors.secret_detection import SecretDetectionExtractor


class TestSecretTypeDetection:
    """Test suite for secret type detection patterns."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SecretDetectionExtractor()
        self.fixtures_base = Path(__file__).parent.parent / "code_samples" / "secrets"

    # ========================================================================
    # AWS Secrets
    # ========================================================================

    def test_aws_access_key_detection(self):
        """Test detection of AWS access keys."""
        fixture_path = self.fixtures_base / "python" / "aws_credentials.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        assert result["total_secrets_found"] >= 2
        assert "aws_access_key" in result["secrets_by_type"]
        assert result["secrets_by_type"]["aws_access_key"] >= 2
        assert result["has_secrets"] is True
        assert result["secrets_by_severity"]["critical"] >= 2

    def test_aws_secret_access_key_detection(self):
        """Test detection of AWS secret access keys."""
        fixture_path = self.fixtures_base / "python" / "aws_credentials.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        # AWS secret keys should be detected
        assert "aws_secret_key" in result["secrets_by_type"]
        assert result["secrets_by_type"]["aws_secret_key"] >= 2
        assert result["secrets_by_severity"]["critical"] >= 2

    def test_multiple_aws_credentials(self):
        """Test detection of multiple AWS credential pairs."""
        fixture_path = self.fixtures_base / "python" / "aws_credentials.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        # Should detect both access keys and secret keys
        total_aws_secrets = (
            result["secrets_by_type"].get("aws_access_key", 0) +
            result["secrets_by_type"].get("aws_secret_key", 0)
        )
        assert total_aws_secrets >= 4  # At least 2 pairs

    # ========================================================================
    # GitHub Secrets
    # ========================================================================

    def test_github_personal_token_detection(self):
        """Test detection of GitHub personal access tokens."""
        fixture_path = self.fixtures_base / "python" / "github_tokens.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        assert "github_token" in result["secrets_by_type"]
        assert result["secrets_by_type"]["github_token"] >= 1
        assert result["secrets_by_severity"]["high"] >= 1

    def test_github_oauth_token_detection(self):
        """Test detection of GitHub OAuth tokens (gho_ prefix)."""
        code = """
        # GitHub OAuth token
        GITHUB_OAUTH_TOKEN = "gho_1234567890abcdefghijklmnopqrstuvwxyzAB"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "github_oauth_token" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["high"] >= 1

    def test_github_app_token_detection(self):
        """Test detection of GitHub App tokens (ghu_ prefix)."""
        code = """
        # GitHub App User token
        GITHUB_APP_TOKEN = "ghu_1234567890abcdefghijklmnopqrstuvwxyzAB"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "github_app_token" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["high"] >= 1

    # ========================================================================
    # Slack Secrets
    # ========================================================================

    def test_slack_webhook_detection(self):
        """Test detection of Slack webhook URLs."""
        fixture_path = self.fixtures_base / "javascript" / "slack_webhooks.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "javascript", "file_path": str(fixture_path)},
        )

        assert "slack_webhook" in result["secrets_by_type"]
        assert result["secrets_by_type"]["slack_webhook"] >= 2
        assert result["secrets_by_severity"]["high"] >= 2

    def test_slack_bot_token_detection(self):
        """Test detection of Slack bot tokens (xoxb- prefix)."""
        fixture_path = self.fixtures_base / "javascript" / "slack_webhooks.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "javascript", "file_path": str(fixture_path)},
        )

        assert "slack_token" in result["secrets_by_type"]
        assert result["secrets_by_type"]["slack_token"] >= 1

    def test_slack_user_token_detection(self):
        """Test detection of Slack user tokens (xoxp- prefix)."""
        fixture_path = self.fixtures_base / "javascript" / "slack_webhooks.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "javascript", "file_path": str(fixture_path)},
        )

        # Slack user token should be detected in bearer authorization
        # The fixture contains xoxp token in line 42
        secrets = result["secrets"]
        slack_secrets = [s for s in secrets if "slack" in s["type"] or "bearer" in s["type"]]
        assert len(slack_secrets) >= 3  # webhooks + bot token + user token (in bearer)

    # ========================================================================
    # API Keys
    # ========================================================================

    def test_stripe_live_key_detection(self):
        """Test detection of Stripe live API keys."""
        code = """
        # Stripe production key
        STRIPE_SECRET_KEY = "sk_live_51AbCdEfGhIjKlMnOpQrStUvWxYz1234567890"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "stripe_api_key" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["critical"] >= 1

    def test_stripe_test_key_detection(self):
        """Test detection of Stripe test API keys."""
        code = """
        # Stripe test key
        STRIPE_TEST_KEY = "sk_test_51AbCdEfGhIjKlMnOpQrStUvWxYz1234567890"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "stripe_test_key" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["medium"] >= 1

    def test_google_api_key_detection(self):
        """Test detection of Google API keys (AIza prefix)."""
        code = """
        # Google Maps API key
        GOOGLE_API_KEY = "AIzaSyDaGmWKa4JsXZ-HjGw7ISLn_3namBGewQe"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "google_api_key" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["high"] >= 1

    def test_generic_api_key_detection(self):
        """Test detection of generic API key assignments."""
        fixture_path = self.fixtures_base / "javascript" / "api_keys.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "javascript", "file_path": str(fixture_path)},
        )

        assert "generic_api_key" in result["secrets_by_type"]
        assert result["secrets_by_type"]["generic_api_key"] >= 1

    # ========================================================================
    # Passwords
    # ========================================================================

    def test_database_password_detection(self):
        """Test detection of hardcoded database passwords."""
        fixture_path = self.fixtures_base / "python" / "database_passwords.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        # Should detect password assignments
        assert "password_assignment" in result["secrets_by_type"]
        assert result["secrets_by_type"]["password_assignment"] >= 1

    def test_hardcoded_password_assignment(self):
        """Test detection of hardcoded password variable assignments."""
        code = """
        # Database credentials
        DB_USER = "admin"
        DB_PASSWORD = "SuperSecretP@ssw0rd!"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "password_assignment" in result["secrets_by_type"]
        assert result["secrets_by_type"]["password_assignment"] >= 1

    def test_connection_string_with_password(self):
        """Test detection of connection strings with passwords."""
        fixture_path = self.fixtures_base / "csharp" / "connection_strings.cs"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "csharp", "file_path": str(fixture_path)},
        )

        # Connection strings contain passwords
        assert "password_assignment" in result["secrets_by_type"]
        assert result["secrets_by_type"]["password_assignment"] >= 1

    # ========================================================================
    # Private Keys
    # ========================================================================

    def test_rsa_private_key_detection(self):
        """Test detection of RSA private keys."""
        fixture_path = self.fixtures_base / "python" / "private_keys.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        assert "private_key_rsa" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["critical"] >= 1

    def test_ssh_private_key_detection(self):
        """Test detection of SSH/OpenSSH private keys."""
        code = """
        SSH_KEY = '''-----BEGIN OPENSSH PRIVATE KEY-----
        b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAABlwAAAAdzc2gtcn
        -----END OPENSSH PRIVATE KEY-----'''
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "private_key_openssh" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["critical"] >= 1

    def test_pem_certificate_detection(self):
        """Test detection of EC private keys (PEM format)."""
        code = """
        EC_KEY = '''-----BEGIN EC PRIVATE KEY-----
        MHcCAQEEIIGlRvKQqmXkZqTnQNqDHlpqQJL9v7tNPJqN9YGlCFx6oAoGCCqGSM49
        -----END EC PRIVATE KEY-----'''
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "private_key_ec" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["critical"] >= 1

    # ========================================================================
    # Additional Patterns
    # ========================================================================

    def test_jwt_token_detection(self):
        """Test detection of JWT tokens."""
        code = """
        # JWT token
        auth_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "jwt_token" in result["secrets_by_type"]
        assert result["secrets_by_severity"]["medium"] >= 1

    def test_bearer_token_detection(self):
        """Test detection of bearer tokens in authorization headers."""
        code = """
        headers = {
            'Authorization': 'Bearer 1234567890abcdefghijklmnopqrstuvwxyz'
        }
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert "bearer_token" in result["secrets_by_type"]
        assert result["secrets_by_type"]["bearer_token"] >= 1

    def test_oauth_client_secret(self):
        """Test detection of OAuth client secrets."""
        code = """
        OAUTH_CONFIG = {
            'client_id': 'my-app-123',
            'client_secret': 'oauth_client_secret_1234567890abcdefghijklmnop'
        }
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Should detect as generic API key or password
        assert result["total_secrets_found"] >= 1

    def test_sendgrid_api_key(self):
        """Test detection of SendGrid API keys (SG. prefix)."""
        fixture_path = self.fixtures_base / "integration" / "high_risk.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        # SendGrid keys have a specific pattern and should be detected as sendgrid_api_key
        assert "sendgrid_api_key" in result["secrets_by_type"]

    def test_twilio_credentials(self):
        """Test detection of Twilio-like API credentials."""
        code = """
        # Twilio credentials
        TWILIO_ACCOUNT_SID = "ACabcdef1234567890abcdef1234567890"
        TWILIO_AUTH_TOKEN = "auth_token_1234567890abcdef1234567890abcdef"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Should detect as generic API keys
        assert result["total_secrets_found"] >= 1


class TestSeverityClassification:
    """Test suite for severity classification."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SecretDetectionExtractor()

    def test_critical_severity_aws_keys(self):
        """Test that AWS keys are classified as critical."""
        code = """
        AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7REALKEY"
        AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYzAbCdEfGhI"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["secrets_by_severity"]["critical"] >= 2
        aws_secrets = [s for s in result["secrets"] if "aws" in s["type"]]
        assert all(s["severity"] == "critical" for s in aws_secrets)

    def test_critical_severity_private_keys(self):
        """Test that private keys are classified as critical."""
        code = """
        RSA_KEY = '''-----BEGIN RSA PRIVATE KEY-----
        MIIEpAIBAAKCAQEA1234567890
        -----END RSA PRIVATE KEY-----'''
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["secrets_by_severity"]["critical"] >= 1
        assert result["critical_secrets"] >= 1  # has_critical_secrets derived from this

    def test_high_severity_github_tokens(self):
        """Test that GitHub tokens are classified as high severity."""
        code = """
        GITHUB_TOKEN = "ghp_1234567890abcdefghijklmnopqrstuvwxyzAB"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["secrets_by_severity"]["high"] >= 1
        github_secrets = [s for s in result["secrets"] if "github" in s["type"]]
        assert all(s["severity"] == "high" for s in github_secrets)

    def test_medium_severity_generic_api_keys(self):
        """Test that generic API keys are classified as medium severity."""
        code = """
        api_key = "generic_api_key_1234567890abcdefghijklmnop"
        """

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["secrets_by_severity"]["medium"] >= 1

    def test_severity_distribution(self):
        """Test that severity counts are properly initialized and calculated."""
        fixture_path = Path(__file__).parent.parent / "code_samples" / "secrets" / "integration" / "mixed_severity.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        # Verify all severity levels exist in result
        assert "critical" in result["secrets_by_severity"]
        assert "high" in result["secrets_by_severity"]
        assert "medium" in result["secrets_by_severity"]
        assert "low" in result["secrets_by_severity"]

        # Mixed severity file should have secrets at multiple levels
        severity_counts = result["secrets_by_severity"]
        non_zero_severities = sum(1 for count in severity_counts.values() if count > 0)
        assert non_zero_severities >= 2  # At least 2 different severity levels


class TestMultiLanguage:
    """Test suite for multi-language secret detection."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = SecretDetectionExtractor()
        self.fixtures_base = Path(__file__).parent.parent / "code_samples" / "secrets"

    def test_python_secrets_detection(self):
        """Test secret detection in Python code."""
        fixture_path = self.fixtures_base / "python" / "aws_credentials.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "python", "file_path": str(fixture_path)},
        )

        assert result["total_secrets_found"] >= 4
        assert result["has_secrets"] is True

    def test_javascript_secrets_detection(self):
        """Test secret detection in JavaScript code."""
        fixture_path = self.fixtures_base / "javascript" / "slack_webhooks.js"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "javascript", "file_path": str(fixture_path)},
        )

        assert result["total_secrets_found"] >= 3
        assert "slack_webhook" in result["secrets_by_type"]

    def test_csharp_secrets_detection(self):
        """Test secret detection in C# code."""
        fixture_path = self.fixtures_base / "csharp" / "connection_strings.cs"
        code = fixture_path.read_text()

        result = self.extractor.extract(
            code=code,
            classes=[],
            functions=[],
            ast_root=None,
            context={"language": "csharp", "file_path": str(fixture_path)},
        )

        assert result["total_secrets_found"] >= 4
        assert "password_assignment" in result["secrets_by_type"]

    def test_mixed_language_secrets(self):
        """Test that detection works across different language syntaxes."""
        python_code = 'API_KEY = "api_key_1234567890abcdefghijklmnop"'
        javascript_code = "const API_KEY = 'api_key_1234567890abcdefghijklmnop';"
        csharp_code = 'private const string API_KEY = "api_key_1234567890abcdefghijklmnop";'

        python_result = self.extractor.extract(code=python_code, classes=[], functions=[], ast_root=None, context=None)
        js_result = self.extractor.extract(code=javascript_code, classes=[], functions=[], ast_root=None, context=None)
        cs_result = self.extractor.extract(code=csharp_code, classes=[], functions=[], ast_root=None, context=None)

        # All should detect the generic API key
        assert python_result["total_secrets_found"] >= 1
        assert js_result["total_secrets_found"] >= 1
        assert cs_result["total_secrets_found"] >= 1

    def test_language_agnostic_patterns(self):
        """Test that patterns work regardless of language syntax."""
        # AWS key should be detected in any language
        aws_key = "AKIAIOSFODNN7REALKEY"

        python_code = f'AWS_KEY = "{aws_key}"'
        javascript_code = f"const AWS_KEY = '{aws_key}';"
        csharp_code = f'private const string AWS_KEY = "{aws_key}";'
        ruby_code = f"AWS_KEY = '{aws_key}'"

        for code in [python_code, javascript_code, csharp_code, ruby_code]:
            result = self.extractor.extract(
                code=code,
                classes=[],
                functions=[],
                ast_root=None,
                context=None,
            )
            assert result["total_secrets_found"] >= 1
            assert "aws_access_key" in result["secrets_by_type"]
