"""
High risk integration test fixture.

Expected detections:
- AWS Access Key ID: 2 instances (lines 20, 25)
- AWS Secret Access Key: 2 instances (lines 21, 26)
- GitHub Personal Access Token: 1 instance (line 30)
- Slack Webhook URL: 1 instance (line 34)
- PostgreSQL connection string with password: 1 instance (line 38)
- RSA Private Key: 1 instance (line 42)
- Stripe Secret Key: 1 instance (line 64)
- SendGrid API Key: 1 instance (line 68)
- Total secrets: 10
- Severity: All critical
- Risk: HIGH (8+ critical secrets in single file)
"""

import boto3
import requests

# Multiple AWS credentials (CRITICAL - Lines 20-21)
AWS_ACCESS_KEY_PRIMARY = "AKIAIOSFODNN7REALKEY"
AWS_SECRET_KEY_PRIMARY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYzAbCdEfGhI"

# Backup AWS credentials (CRITICAL - Lines 25-26)
AWS_ACCESS_KEY_BACKUP = "AKIAI44QH8DHBREALKEY"
AWS_SECRET_KEY_BACKUP = "je7MtGbClwBF/2Zp9Utk/h3yCo8nvbXyZaBcDe"

# GitHub token for API access (CRITICAL - Line 30)
GITHUB_TOKEN = "ghp_1234567890abcdefghijklmnopqrstuvwxyzAB"

# Slack webhook for notifications (CRITICAL - Line 34)
SLACK_WEBHOOK = "https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX"

# Database connection string (CRITICAL - Line 38)
DATABASE_URL = "postgresql://admin:SuperS3cr3tP@ss!@prod-db.example.com:5432/maindb"

# RSA private key for SSH (CRITICAL - Line 42)
SSH_PRIVATE_KEY = """-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmn
opqrstuvwxyz1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqr
stuvwxyz1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuv
wxyz1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz
1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzABCD
EFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890ABCDEFGH
IJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890ABCDEFGHIJKL
MNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890ABCDEFGHIJKLMNwE
AgMBAAECggEABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz123
4567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz12345678
90ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890AB
CDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890ABCDEF
GHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890ABCDEFGHIJ
KLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz1234567890ABCDEFGHIJKLg=
-----END RSA PRIVATE KEY-----"""


class HighRiskApplication:
    """Application with multiple critical security vulnerabilities."""

    def __init__(self):
        # All credentials hard-coded (extremely insecure)
        self.aws_primary = (AWS_ACCESS_KEY_PRIMARY, AWS_SECRET_KEY_PRIMARY)
        self.aws_backup = (AWS_ACCESS_KEY_BACKUP, AWS_SECRET_KEY_BACKUP)
        # Stripe key (CRITICAL - Line 64)
        self.stripe_key = "sk_live_51AbCdEfGhIjKlMnOpQrStUvWxYz1234567890AbCdEfGhIjKlMnOpQrStUvWxYz"
        self.github_token = GITHUB_TOKEN
        # SendGrid key (CRITICAL - Line 68)
        self.sendgrid_key = "SG.1234567890aBcDeFgHiJkLmNoPqRsTuVwXyZ.1234567890aBcDeFgHiJkLmNoPqRsTuVwXyZ1234567890"
        self.slack_webhook = SLACK_WEBHOOK
        self.db_url = DATABASE_URL
        self.ssh_key = SSH_PRIVATE_KEY

    def connect_aws(self):
        """Connect to AWS using primary credentials."""
        try:
            client = boto3.client(
                's3',
                aws_access_key_id=self.aws_primary[0],
                aws_secret_access_key=self.aws_primary[1]
            )
            return client
        except Exception:
            # Fallback to backup credentials
            client = boto3.client(
                's3',
                aws_access_key_id=self.aws_backup[0],
                aws_secret_access_key=self.aws_backup[1]
            )
            return client

    def send_slack_alert(self, message):
        """Send alert to Slack."""
        payload = {"text": message}
        response = requests.post(self.slack_webhook, json=payload)
        return response.ok

    def create_github_issue(self, repo, title, body):
        """Create GitHub issue."""
        headers = {
            "Authorization": f"Bearer {self.github_token}",
            "Accept": "application/vnd.github.v3+json"
        }
        url = f"https://api.github.com/repos/{repo}/issues"
        data = {"title": title, "body": body}
        response = requests.post(url, headers=headers, json=data)
        return response.json()

    def process_payment(self, amount):
        """Process payment with Stripe."""
        headers = {"Authorization": f"Bearer {self.stripe_key}"}
        data = {"amount": amount * 100, "currency": "usd"}
        response = requests.post(
            "https://api.stripe.com/v1/payment_intents",
            headers=headers,
            data=data
        )
        return response.json()

    def send_email(self, to, subject, body):
        """Send email via SendGrid."""
        headers = {
            "Authorization": f"Bearer {self.sendgrid_key}",
            "Content-Type": "application/json"
        }
        data = {
            "personalizations": [{"to": [{"email": to}]}],
            "from": {"email": "noreply@example.com"},
            "subject": subject,
            "content": [{"type": "text/plain", "value": body}]
        }
        response = requests.post(
            "https://api.sendgrid.com/v3/mail/send",
            headers=headers,
            json=data
        )
        return response.ok


# This file represents a HIGH RISK security vulnerability
# Multiple critical secrets exposed in a single file
# Immediate remediation required:
# 1. Move all secrets to environment variables
# 2. Rotate all exposed credentials
# 3. Implement secrets management (AWS Secrets Manager, HashiCorp Vault)
# 4. Add pre-commit hooks to prevent secret commits
# 5. Audit version control history for exposed secrets
