"""
Clean code test fixture with no secrets.

Expected detections:
- Total secrets: 0

This file contains patterns that might look like secrets but are actually:
- Environment variable references (good practice)
- Placeholder values
- Comments about security
- Configuration keys (not secret values)
"""

import os
from typing import Optional


class SecureConfiguration:
    """Example of secure configuration management."""

    def __init__(self):
        # Good practice: load from environment variables
        self.api_key = os.getenv('API_KEY')
        self.database_url = os.getenv('DATABASE_URL')
        self.aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
        self.aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
        self.github_token = os.getenv('GITHUB_TOKEN')

    def get_database_config(self) -> dict:
        """Get database configuration from environment."""
        return {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': int(os.getenv('DB_PORT', '5432')),
            'database': os.getenv('DB_NAME', 'app_db'),
            'user': os.getenv('DB_USER', 'app_user'),
            'password': os.getenv('DB_PASSWORD')  # From environment, not hard-coded
        }


def connect_to_api(endpoint: str) -> Optional[dict]:
    """
    Connect to API using token from environment.

    Security note: Never hard-code API keys or tokens in source code.
    Always use environment variables or a secrets management service.
    """
    api_token = os.getenv('API_TOKEN')

    if not api_token:
        raise ValueError("API_TOKEN environment variable not set")

    # Use the token from environment (not shown in code)
    headers = {
        'Authorization': f'Bearer {api_token}',
        'Content-Type': 'application/json'
    }

    # Make API request (implementation details omitted)
    return None


class AWSClientSecure:
    """AWS client using IAM roles or environment variables."""

    def __init__(self):
        # These are just configuration keys, not secret values
        self.config_keys = {
            'access_key_id': 'AWS_ACCESS_KEY_ID',
            'secret_access_key': 'AWS_SECRET_ACCESS_KEY',
            'region': 'AWS_REGION'
        }

        # Load actual values from environment
        self.credentials = {
            key: os.getenv(env_var)
            for key, env_var in self.config_keys.items()
        }

    def get_credentials(self) -> dict:
        """Return credentials loaded from environment."""
        return self.credentials


# Example configuration template (placeholders only)
CONFIG_TEMPLATE = {
    'database': {
        'url': '${DATABASE_URL}',  # Placeholder, not actual secret
        'password': '${DB_PASSWORD}'  # Placeholder, not actual secret
    },
    'api': {
        'key': '${API_KEY}',  # Placeholder, not actual secret
        'secret': '${API_SECRET}'  # Placeholder, not actual secret
    },
    'github': {
        'token': '${GITHUB_TOKEN}'  # Placeholder, not actual secret
    }
}


# Documentation about secret patterns (not actual secrets)
SECRET_PATTERNS = {
    'aws_access_key': r'AKIA[0-9A-Z]{16}',  # Regex pattern, not secret
    'aws_secret_key': r'[A-Za-z0-9/+=]{40}',  # Pattern description
    'github_token': r'ghp_[a-zA-Z0-9]{36}',  # Pattern format
    'api_key': r'[a-f0-9]{32}'  # Generic pattern
}


def validate_secret_format(secret_type: str, value: str) -> bool:
    """
    Validate if a secret value matches expected format.

    This function checks format only, it doesn't contain actual secrets.
    """
    import re
    pattern = SECRET_PATTERNS.get(secret_type)
    if pattern:
        return bool(re.match(pattern, value))
    return False


# Example of using secrets manager (no actual secrets)
def get_secret_from_vault(secret_name: str) -> str:
    """
    Retrieve secret from HashiCorp Vault or AWS Secrets Manager.

    This is the recommended approach for production environments.
    Secrets are stored encrypted and accessed at runtime.
    """
    # Implementation would use vault client
    # No secrets are hard-coded here
    vault_url = os.getenv('VAULT_URL', 'http://localhost:8200')
    vault_token = os.getenv('VAULT_TOKEN')

    # Pseudo-code for vault access
    # actual_secret = vault_client.get_secret(secret_name)
    return ""  # Placeholder return
