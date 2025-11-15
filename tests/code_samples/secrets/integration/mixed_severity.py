"""
Mixed severity integration test fixture.

Expected detections:
- AWS Access Key (critical): 1 instance (line 20)
- AWS Secret Access Key (critical): 1 instance (line 21)
- Generic API Key (high): 2 instances (lines 25, 29)
- Hard-coded password (medium): 3 instances (lines 33, 37, 41)
- Total secrets: 7
- Severity breakdown: 2 critical, 2 high, 3 medium
"""

import os
import hashlib
import hmac

# Critical severity secrets
# AWS credentials (CRITICAL - Lines 20-21)
AWS_ACCESS_KEY = "AKIAIOSFODNN7REALKEY"
AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYzAbCdEfGhI"

# High severity secrets
# Third-party API key (HIGH - Line 25)
EXTERNAL_API_KEY = "api_key_1234567890abcdefghijklmnopqrstuvwxyz"

# Internal service API key (HIGH - Line 29)
INTERNAL_SERVICE_KEY = "internal_service_key_abcdefghijklmnopqrstuvwxyz1234567890"

# Medium severity secrets
# Database password (MEDIUM - Line 33)
DB_PASSWORD = "DatabaseP@ssw0rd123"

# Application secret for session signing (MEDIUM - Line 37)
APP_SECRET = "application-secret-key-for-sessions"

# HMAC secret for webhooks (MEDIUM - Line 41)
WEBHOOK_SECRET = "webhook-signing-secret-12345"


class MixedSecurityApp:
    """Application with mixed security issues."""

    def __init__(self):
        # Critical: AWS credentials
        self.aws_access = AWS_ACCESS_KEY
        self.aws_secret = AWS_SECRET_KEY

        # High: API keys
        self.external_api = EXTERNAL_API_KEY
        self.internal_api = INTERNAL_SERVICE_KEY

        # Medium: Application secrets
        self.db_password = DB_PASSWORD
        self.app_secret = APP_SECRET
        self.webhook_secret = WEBHOOK_SECRET

        # Good: Environment variables (no secrets detected)
        self.db_host = os.getenv('DB_HOST', 'localhost')
        self.api_endpoint = os.getenv('API_ENDPOINT')
        self.environment = os.getenv('ENVIRONMENT', 'development')

    def verify_webhook(self, payload, signature):
        """Verify webhook signature using hard-coded secret."""
        # Medium severity: webhook secret should be in environment
        expected = hmac.new(
            self.webhook_secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected, signature)

    def sign_session(self, session_data):
        """Sign session data using hard-coded secret."""
        # Medium severity: app secret should be in environment
        return hmac.new(
            self.app_secret.encode(),
            session_data.encode(),
            hashlib.sha256
        ).hexdigest()

    def call_external_api(self, endpoint):
        """Call external API using hard-coded key."""
        # High severity: API key should be in environment
        import requests
        headers = {"X-API-Key": self.external_api}
        response = requests.get(endpoint, headers=headers)
        return response.json()

    def call_internal_service(self, endpoint, data):
        """Call internal microservice."""
        # High severity: service key should be in environment
        import requests
        headers = {"Authorization": f"Bearer {self.internal_api}"}
        response = requests.post(endpoint, headers=headers, json=data)
        return response.json()


class ConfigurationIssues:
    """Examples of different severity configuration issues."""

    # Critical: Cloud provider credentials
    cloud_config = {
        "provider": "aws",
        "access_key": AWS_ACCESS_KEY,
        "secret_key": AWS_SECRET_KEY,
        "region": "us-west-2"
    }

    # High: Third-party service credentials
    service_config = {
        "external_api": {
            "url": "https://api.external.com",
            "key": EXTERNAL_API_KEY
        },
        "internal_api": {
            "url": "http://internal-service",
            "key": INTERNAL_SERVICE_KEY
        }
    }

    # Medium: Application-level secrets
    app_config = {
        "database": {
            "host": "localhost",
            "port": 5432,
            "user": "appuser",
            "password": DB_PASSWORD
        },
        "session": {
            "secret": APP_SECRET,
            "timeout": 3600
        },
        "webhooks": {
            "secret": WEBHOOK_SECRET
        }
    }

    # Good: Non-sensitive configuration
    public_config = {
        "app_name": "MixedSecurityApp",
        "version": "1.0.0",
        "features": {
            "logging": True,
            "monitoring": True,
            "caching": False
        },
        "timeouts": {
            "connection": 30,
            "request": 60
        }
    }


def demonstrate_severity_levels():
    """
    Demonstrate different severity levels of secrets.

    Critical: Cloud provider credentials, private keys
    High: Third-party API keys, authentication tokens
    Medium: Database passwords, signing secrets, encryption keys
    Low: Internal configuration values (usually not flagged)
    """
    severity_examples = {
        "critical": [
            "AWS credentials",
            "Azure storage keys",
            "GCP service account keys",
            "Private SSH/RSA keys"
        ],
        "high": [
            "GitHub personal access tokens",
            "Stripe API keys",
            "SendGrid API keys",
            "OAuth client secrets"
        ],
        "medium": [
            "Database passwords",
            "JWT signing secrets",
            "Session secrets",
            "Webhook signing secrets"
        ],
        "low": [
            "Configuration values",
            "Feature flags",
            "Timeout settings"
        ]
    }

    return severity_examples
