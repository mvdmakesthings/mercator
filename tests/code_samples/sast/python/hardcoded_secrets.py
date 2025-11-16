"""
Hardcoded Password Vulnerability Test Fixture.

This file contains intentionally vulnerable code to test SAST detection.
DO NOT use these patterns in production code.

OWASP: A02:2021-Cryptographic-Failures
CWE-798: Use of Hard-coded Credentials
"""


def vulnerable_hardcoded_password():
    """Hardcoded password in code."""
    # VULNERABLE: Hardcoded password
    password = "SuperSecret123!"
    username = "admin"

    # Authenticate with hardcoded credentials
    authenticate(username, password)


def vulnerable_database_connection():
    """Hardcoded database credentials."""
    # VULNERABLE: Hardcoded database password
    db_config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'rootpassword123',  # Hardcoded password
        'database': 'myapp'
    }

    return db_config


def vulnerable_api_key():
    """Hardcoded API key."""
    # VULNERABLE: Hardcoded API key
    api_key = "sk_live_51234567890abcdef"

    return api_key


def vulnerable_secret_key():
    """Hardcoded secret key."""
    # VULNERABLE: Hardcoded secret key
    SECRET_KEY = "django-insecure-abcd1234-secret-key-5678efgh"

    return SECRET_KEY


def safe_environment_variable():
    """Safe: Load credentials from environment."""
    import os

    # SAFE: Load from environment variables
    password = os.environ.get('DB_PASSWORD')
    api_key = os.environ.get('API_KEY')

    return password, api_key


def authenticate(username, password):
    """Dummy authentication function."""
    pass
