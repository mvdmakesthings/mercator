"""
GitHub token test fixture.

Expected detections:
- GitHub Personal Access Token (classic): 1 instance (line 14)
- GitHub Personal Access Token (fine-grained): 1 instance (line 18)
- GitHub OAuth Token: 1 instance (line 31)
- Total secrets: 3
- Severity: All critical
"""

import requests

# Classic GitHub personal access token (CRITICAL - Line 14)
GITHUB_TOKEN = "ghp_1234567890abcdefghijklmnopqrstuvwxyzAB"

# Fine-grained personal access token (CRITICAL - Line 18)
GITHUB_FINE_GRAINED_TOKEN = "github_pat_11AAAAAAAAAAAAAAAAAAAAAAAA_1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def create_github_issue(repo, title, body):
    """Create GitHub issue using hard-coded token."""
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

    url = f"https://api.github.com/repos/{repo}/issues"

    # OAuth token in URL (CRITICAL - Line 31)
    oauth_url = "https://api.github.com/user?access_token=gho_1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZab"

    data = {"title": title, "body": body}
    response = requests.post(url, headers=headers, json=data)
    return response.json()


class GitHubClient:
    """GitHub API client with embedded token."""

    def __init__(self):
        self.base_url = "https://api.github.com"
        # Should use environment variable: os.getenv('GITHUB_TOKEN')
        self.token = GITHUB_TOKEN
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }

    def get_user(self, username):
        """Get GitHub user information."""
        url = f"{self.base_url}/users/{username}"
        response = requests.get(url, headers=self.headers)
        return response.json()
