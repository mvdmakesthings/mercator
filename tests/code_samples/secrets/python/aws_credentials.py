"""
AWS credentials test fixture.

Expected detections:
- AWS Access Key ID: 2 instances (lines 14, 19)
- AWS Secret Access Key: 2 instances (lines 15, 20)
- Total secrets: 4
- Severity: All critical
"""

import boto3


# Hard-coded AWS credentials in variables (CRITICAL - Lines 14-15)
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7REALKEY"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYzAbCdEfGhI"

# AWS credentials in configuration dict (CRITICAL - Lines 19-20)
aws_config = {
    "access_key": "AKIAI44QH8DHBREALKEY",
    "secret_key": "je7MtGbClwBF/2Zp9Utk/h3yCo8nvbXyZaBcDe",
    "region": "us-west-2"
}


class S3Client:
    """S3 client with embedded credentials (bad practice)."""

    def __init__(self):
        # This should use environment variables or IAM roles instead
        self.client = boto3.client(
            's3',
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY
        )

    def upload_file(self, file_path, bucket, key):
        """Upload file to S3."""
        return self.client.upload_file(file_path, bucket, key)


def get_aws_session():
    """Create AWS session with hard-coded credentials."""
    # Insecure: credentials should come from environment or IAM
    session = boto3.Session(
        aws_access_key_id=aws_config["access_key"],
        aws_secret_access_key=aws_config["secret_key"],
        region_name=aws_config["region"]
    )
    return session
