"""
Placeholders test fixture - should NOT trigger secret detection.

Expected detections:
- Total secrets: 0

This file contains patterns that look like secrets but are actually:
- Placeholder values with clear indicators (YOUR_, REPLACE_, etc.)
- Example values in documentation
- Template variables
- Test/dummy data markers
- Environment variable references

These should be filtered out by the secret detection logic.
"""

import os


# Placeholder AWS credentials (should NOT trigger)
AWS_ACCESS_KEY_ID = "YOUR_AWS_ACCESS_KEY_ID"
AWS_SECRET_ACCESS_KEY = "YOUR_AWS_SECRET_ACCESS_KEY"
AWS_REGION = "us-east-1"

# Example credentials from documentation (should NOT trigger)
EXAMPLE_API_KEY = "your-api-key-here"
EXAMPLE_SECRET = "replace-with-your-secret"
EXAMPLE_TOKEN = "insert-token-here"

# Template variables (should NOT trigger)
DATABASE_URL_TEMPLATE = "${DATABASE_URL}"
API_KEY_TEMPLATE = "{{API_KEY}}"
SECRET_KEY_TEMPLATE = "<YOUR_SECRET_KEY>"

# Dummy/fake credentials clearly marked (should NOT trigger)
DUMMY_PASSWORD = "dummy-password"
FAKE_API_KEY = "fake-api-key-12345"
TEST_SECRET = "test-secret-not-real"
SAMPLE_TOKEN = "sample-token-for-testing"

# Placeholder patterns (should NOT trigger)
PLACEHOLDER_KEY = "PLACEHOLDER_KEY"
REPLACE_ME_SECRET = "REPLACE_ME_WITH_REAL_SECRET"
INSERT_KEY_HERE = "INSERT_YOUR_KEY_HERE"

# Environment variable references (should NOT trigger)
config = {
    'api_key': os.getenv('API_KEY'),
    'secret_key': os.getenv('SECRET_KEY'),
    'database_url': os.getenv('DATABASE_URL'),
    'aws_access_key': os.environ.get('AWS_ACCESS_KEY_ID'),
    'aws_secret_key': os.environ.get('AWS_SECRET_ACCESS_KEY')
}

# Configuration templates (should NOT trigger)
CONFIG_TEMPLATE = """
[database]
host = localhost
port = 5432
username = your_username
password = your_password

[api]
key = your_api_key
secret = your_api_secret

[aws]
access_key = YOUR_AWS_ACCESS_KEY
secret_key = YOUR_AWS_SECRET_KEY
region = us-west-2
"""

# Example .env file content (should NOT trigger)
ENV_EXAMPLE = """
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=myapp
DB_USER=myuser
DB_PASSWORD=your_password_here

# API Keys
API_KEY=your_api_key
API_SECRET=your_api_secret

# AWS Credentials
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key

# Third-party Services
STRIPE_SECRET_KEY=sk_test_your_stripe_key
SENDGRID_API_KEY=SG.your_sendgrid_key
GITHUB_TOKEN=ghp_your_github_token
"""


class PlaceholderConfiguration:
    """Configuration class with placeholder values."""

    def __init__(self):
        # All placeholders (should NOT trigger)
        self.api_key = "YOUR_API_KEY"
        self.api_secret = "YOUR_API_SECRET"
        self.db_password = "your-database-password"
        self.jwt_secret = "your-jwt-secret-key"
        self.encryption_key = "your-encryption-key"

    def load_from_environment(self):
        """Load actual values from environment variables."""
        # Good practice: load from environment
        self.api_key = os.getenv('API_KEY', self.api_key)
        self.api_secret = os.getenv('API_SECRET', self.api_secret)
        self.db_password = os.getenv('DB_PASSWORD', self.db_password)
        self.jwt_secret = os.getenv('JWT_SECRET', self.jwt_secret)
        self.encryption_key = os.getenv('ENCRYPTION_KEY', self.encryption_key)


# Documentation examples (should NOT trigger)
DOCUMENTATION = """
Example Usage:

    # Set your API key
    export API_KEY="your-api-key-here"

    # Configure AWS credentials
    export AWS_ACCESS_KEY_ID="your-access-key"
    export AWS_SECRET_ACCESS_KEY="your-secret-key"

    # Database connection
    export DATABASE_URL="postgresql://user:password@host:5432/dbname"

Replace 'your-api-key-here' with your actual API key.
Replace 'your-access-key' with your actual AWS access key.
Replace 'password' with your actual database password.
"""

# Test data markers (should NOT trigger)
TEST_CREDENTIALS = {
    'username': 'test_user',
    'password': 'test_password',
    'api_key': 'test_api_key',
    'token': 'test_token_12345'
}

# Dummy data for unit tests (should NOT trigger)
DUMMY_DATA = {
    'aws': {
        'access_key': 'AKIADUMMYDUMMYDUMMY',
        'secret_key': 'dummysecretkeydummysecretkeydummysecret'
    },
    'github': {
        'token': 'ghp_dummytokendummytokendummytokendumy'
    },
    'stripe': {
        'key': 'sk_test_dummy_stripe_key_for_testing_only'
    }
}

# Example format strings (should NOT trigger)
FORMAT_EXAMPLES = {
    'aws_access_key': 'AKIA[A-Z0-9]{16}',
    'aws_secret_key': '[A-Za-z0-9/+=]{40}',
    'github_token': 'ghp_[a-zA-Z0-9]{36}',
    'stripe_key': 'sk_(test|live)_[A-Za-z0-9]{24,}'
}

# Placeholder connection strings (should NOT trigger)
CONNECTION_STRINGS = {
    'postgres': 'postgresql://username:password@hostname:5432/database',
    'mysql': 'mysql://root:password@localhost:3306/myapp',
    'mongodb': 'mongodb://user:password@cluster.mongodb.net/dbname',
    'redis': 'redis://:password@localhost:6379/0'
}


def get_configuration_instructions():
    """Return instructions for configuration."""
    return """
    Configuration Instructions:

    1. Copy .env.example to .env
    2. Replace placeholder values:
       - YOUR_API_KEY → your actual API key
       - YOUR_SECRET → your actual secret
       - your_password → your actual password

    3. Never commit .env to version control
    4. Use environment-specific .env files

    Placeholder formats to replace:
    - YOUR_* → your actual values
    - your-* → your actual values
    - *_here → your actual values
    - REPLACE_* → your actual values
    - INSERT_* → your actual values
    - PLACEHOLDER_* → your actual values
    """


def validate_no_placeholders(config_dict):
    """Check if configuration still contains placeholder values."""
    placeholder_patterns = [
        'your_', 'your-', 'YOUR_',
        'replace', 'REPLACE',
        'insert', 'INSERT',
        'placeholder', 'PLACEHOLDER',
        'dummy', 'DUMMY',
        'fake', 'FAKE',
        'test', 'TEST',
        'sample', 'SAMPLE',
        'example', 'EXAMPLE',
        '_here', '-here'
    ]

    issues = []
    for key, value in config_dict.items():
        if isinstance(value, str):
            value_lower = value.lower()
            for pattern in placeholder_patterns:
                if pattern.lower() in value_lower:
                    issues.append(f"{key} contains placeholder: {value}")

    return issues
