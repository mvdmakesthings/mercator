"""
Secret Detection Metrics Extractor.

Detects potential secrets, API keys, tokens, and credentials hardcoded in source code
using comprehensive regex patterns. Identifies security vulnerabilities where sensitive
data should be externalized to environment variables, secret management systems, or
secure configuration files.

Security Impact:
----------------
Hardcoded secrets pose severe security risks:
- **Credential Exposure**: Secrets in version control are accessible to anyone with repo access
- **Credential Leakage**: Public repositories expose secrets to the internet
- **Lateral Movement**: Compromised credentials can be used to access other systems
- **Compliance Violations**: Many regulations (PCI DSS, HIPAA, SOC 2) prohibit hardcoded secrets
- **Difficult Rotation**: Changing hardcoded credentials requires code changes and redeployment

Secret Types Detected:
----------------------
This extractor identifies the following categories of secrets:

1. **Cloud Provider Credentials**:
   - AWS Access Keys (AKIA...)
   - AWS Secret Keys (40-char base64)
   - Google API Keys (AIza...)

2. **Service Tokens**:
   - GitHub Personal Access Tokens (ghp_...)
   - Slack Tokens (xoxb-, xoxp-, xoxa-, etc.)
   - Slack Webhook URLs
   - Stripe API Keys (sk_live_...)

3. **Cryptographic Keys**:
   - Private Keys (RSA, EC, DSA, PGP, OpenSSH)

4. **Generic Secrets**:
   - API Key assignments (api_key = "...")
   - Password assignments (password = "...")

Detection Algorithm:
-------------------
1. **Line-by-Line Scanning**: Reads all code lines, including comments (since commented
   secrets are still security risks if committed to version control)

2. **Pattern Matching**: Applies regex patterns for each secret type

3. **Placeholder Filtering**: Excludes common test/example placeholders:
   - "test", "example", "xxx", "dummy", "your_", "sample", "fake"
   - These reduce false positives from documentation and test code

4. **Confidence Scoring**: Calculates confidence based on:
   - Pattern match quality
   - Entropy (randomness) of the value
   - Context (variable names, comments)
   - Length and character distribution

5. **Severity Classification**:
   - **Critical**: Production credentials (Stripe live keys, AWS keys)
   - **High**: Service tokens (GitHub, Slack)
   - **Medium**: Generic API keys
   - **Low**: Passwords (could be test data)

Metrics Calculated:
-------------------
- total_secrets_found: Total count of detected secrets
- high_confidence_secrets: Secrets with confidence >= 0.7
- critical_secrets: Count of critical severity secrets
- secrets_by_type: Distribution across secret types
- secrets_by_severity: Distribution across severity levels
- has_secrets: Boolean flag indicating any secrets found
- secrets: Detailed list of findings with line numbers and snippets

Recommended Actions:
--------------------
For any detected secrets:
1. **Immediate**: Remove from code, rotate credentials if already committed
2. **Environment Variables**: Use environment-based configuration
3. **Secret Management**: Use AWS Secrets Manager, Azure Key Vault, HashiCorp Vault
4. **Git History**: Rewrite history if secrets were committed (git filter-branch, BFG)
5. **Pre-commit Hooks**: Install tools like git-secrets, detect-secrets, truffleHog
6. **CI/CD Scanning**: Integrate secret scanning in pipelines (GitHub Advanced Security, GitLab Secret Detection)

False Positives:
----------------
This extractor may flag:
- Documentation examples (use placeholder filtering)
- Test fixtures with dummy credentials
- Comments explaining secret formats

To reduce false positives:
- Use clear placeholder patterns ("YOUR_API_KEY_HERE")
- Store test credentials in separate test fixture files
- Add extractor-specific ignore comments if needed (future enhancement)

References:
-----------
- OWASP: Hardcoded Passwords/Secrets: https://owasp.org/www-community/vulnerabilities/Use_of_hard-coded_password
- CWE-798: Use of Hard-coded Credentials: https://cwe.mitre.org/data/definitions/798.html
- GitHub Secret Scanning: https://docs.github.com/en/code-security/secret-scanning
"""

import json
import logging
import os
import re
import subprocess
from typing import Any, Dict, List, Optional, Tuple

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import validate_code_string
from code_analysis.utils.entropy import (
    calculate_shannon_entropy,
    has_high_entropy,
    calculate_entropy_for_secret_types,
)

logger = logging.getLogger(__name__)


class SecretDetectionExtractor:
    """
    Extracts secret detection metrics from code.

    Scans source code for hardcoded secrets, API keys, tokens, and credentials
    using comprehensive regex patterns with entropy-based validation. Provides
    severity classification and confidence scoring for each detection.

    Features:
    - Regex pattern matching for known secret formats
    - Shannon entropy analysis for high-randomness detection
    - Optional Gitleaks integration for comprehensive scanning
    - Confidence scoring with entropy boosting

    Metrics calculated:
    - total_secrets_found: Total count of detected secrets
    - high_confidence_secrets: Count of secrets with confidence >= 0.7
    - critical_secrets: Count of critical severity secrets
    - secrets_by_type: Dict mapping secret type → count
    - secrets_by_severity: Dict mapping severity → count
    - has_secrets: Boolean flag indicating any secrets detected
    - avg_secret_entropy: Average Shannon entropy of detected secrets
    - max_secret_entropy: Maximum entropy value found
    - high_entropy_secrets: Count of secrets with entropy > 4.0
    - secrets: List of detailed findings (type, line, snippet, confidence, severity, entropy)

    Dependencies:
    - None (scans raw code text)

    Optional Dependencies:
    - Gitleaks CLI tool (for enhanced secret detection)
    """

    name = "secret_detection"
    depends_on: List[str] = []

    # Comprehensive secret patterns
    # Format: (pattern_name, compiled_regex, severity)
    SECRET_PATTERNS = [
        # AWS Credentials
        (
            "aws_access_key",
            re.compile(r"AKIA[0-9A-Z]{16}"),
            "critical",
        ),
        # AWS Secret Key - variable assignment (e.g., AWS_SECRET_ACCESS_KEY = "..." or "Secret Key: ...")
        # Allow optional suffixes like _PRIMARY, _BACKUP, etc. after 'key'
        (
            "aws_secret_key",
            re.compile(r"(?i)secret[_\s-]+(access[_\s-]+)?key\w*\s*[:=]\s*['\"]?([0-9a-zA-Z/+=]{32,})['\"]?"),
            "critical",
        ),
        # AWS Secret Key - dictionary value (e.g., "secret_key": "...")
        (
            "aws_secret_key",
            re.compile(r"(?i)['\"]secret[_-]?(access[_-]?)?key['\"]?\s*:\s*['\"]?([0-9a-zA-Z/+=]{32,})['\"]?"),
            "critical",
        ),
        # GitHub Tokens (all formats: ghp_, gho_, ghu_, ghr_, ghs_)
        (
            "github_token",
            re.compile(r"ghp_[0-9a-zA-Z]{36,}"),
            "high",
        ),
        (
            "github_oauth_token",
            re.compile(r"gho_[0-9a-zA-Z]{36,}"),
            "high",
        ),
        (
            "github_app_token",
            re.compile(r"ghu_[0-9a-zA-Z]{36,}"),
            "high",
        ),
        (
            "github_refresh_token",
            re.compile(r"ghr_[0-9a-zA-Z]{36,}"),
            "high",
        ),
        # Slack Tokens (xoxb-, xoxp-, xoxa-, xoxr-, xoxs-)
        (
            "slack_token",
            re.compile(r"xox[baprs]-[0-9]{10,12}-[0-9]{10,12}-[0-9]{10,12}-[a-z0-9]{32}"),
            "high",
        ),
        # Slack Webhook URLs
        (
            "slack_webhook",
            re.compile(r"https://hooks\.slack\.com/services/T[a-zA-Z0-9_]{8,12}/B[a-zA-Z0-9_]{8,12}/[a-zA-Z0-9_]{24}"),
            "high",
        ),
        # Stripe API Keys
        (
            "stripe_api_key",
            re.compile(r"sk_live_[0-9a-zA-Z]{24,}"),
            "critical",
        ),
        (
            "stripe_test_key",
            re.compile(r"sk_test_[0-9a-zA-Z]{24,}"),
            "medium",
        ),
        # Google API Keys
        (
            "google_api_key",
            re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
            "high",
        ),
        # SendGrid API Keys (flexible lengths - real keys vary)
        (
            "sendgrid_api_key",
            re.compile(r"SG\.[a-zA-Z0-9_-]{20,}\.[a-zA-Z0-9_-]{40,}"),
            "high",
        ),
        # Twilio Account SID and Auth Token
        (
            "twilio_account_sid",
            re.compile(r"AC[a-z0-9]{32}"),
            "high",
        ),
        (
            "twilio_auth_token",
            re.compile(r"(?i)auth[_-]?token[\'\"\s]*[:=]\s*[\'\"]([a-z0-9]{32})[\'\"]"),
            "high",
        ),
        # Private Keys
        (
            "private_key_rsa",
            re.compile(r"-----BEGIN RSA PRIVATE KEY-----"),
            "critical",
        ),
        (
            "private_key_ec",
            re.compile(r"-----BEGIN EC PRIVATE KEY-----"),
            "critical",
        ),
        (
            "private_key_openssh",
            re.compile(r"-----BEGIN OPENSSH PRIVATE KEY-----"),
            "critical",
        ),
        (
            "private_key_dsa",
            re.compile(r"-----BEGIN DSA PRIVATE KEY-----"),
            "critical",
        ),
        (
            "private_key_pgp",
            re.compile(r"-----BEGIN PGP PRIVATE KEY BLOCK-----"),
            "critical",
        ),
        # Generic API Keys and Secrets (catches api_key, secret_key, service_key, app_secret, webhook_secret, etc.)
        (
            "generic_api_key",
            re.compile(r"(?i)(api[_-]?key|secret[_-]?key|service[_-]?key|app[_-]?secret|webhook[_-]?secret|client[_-]?secret)[\'\"\s]*[:=]\s*[\'\"]([0-9a-zA-Z\-_]{20,})[\'\"]"),
            "medium",
        ),
        # Generic high-entropy string assignments (catches KEY, TOKEN, HASH, SALT patterns with 20+ char values)
        (
            "generic_api_key",
            re.compile(r"(?i)(key|token|hash|salt|secret)\d*\s*=\s*[\'\"]([0-9a-zA-Z\-_]{20,})[\'\"]"),
            "medium",
        ),
        # Connection strings with passwords (URL format: postgres, mysql, mongodb, etc.)
        (
            "password_assignment",
            re.compile(r"(?i)(postgresql|mysql|mongodb|mariadb|oracle|mssql|sqlite)://[^:]+:([^@]{8,})@"),
            "low",
        ),
        # Connection strings with Password= or Pwd= (e.g., SQL Server, MySQL)
        (
            "password_assignment",
            re.compile(r"(?i)(Password|Pwd)\s*=\s*([^;\"']{8,})[;\"']"),
            "low",
        ),
        # Generic Password assignments
        (
            "password_assignment",
            re.compile(r"(?i)[pP][aA][sS][sS][wW][oO][rR][dD]\s*=\s*[\'\"]([^\'\"]{8,})[\'\"]"),
            "low",
        ),
        # Bearer Tokens
        (
            "bearer_token",
            re.compile(r"Bearer\s+[0-9a-zA-Z\-._~+/]+=*"),
            "medium",
        ),
        # JWT Tokens (Base64.Base64.Base64 pattern)
        # Accept any base64 in middle section (payload can be very long)
        (
            "jwt_token",
            re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"),
            "medium",
        ),
    ]

    # Common placeholder patterns that indicate test/example code
    # Note: These patterns should be specific enough to avoid filtering real secrets
    PLACEHOLDER_PATTERNS = [
        # "your" or "my" at start with separator (e.g., YOUR_API_KEY, your-secret, my_token)
        re.compile(r"(?i)^(your|my)[_-]"),
        # Common placeholder keywords at start with separator
        # e.g., test_password, dummy-key, sample_token, fake_secret, replace_this, insert_key
        re.compile(r"(?i)^(test|dummy|sample|fake|example|replace|insert|enter)[_-]"),
        # "here" or "placeholder" at end with separator (e.g., api_key_here, secret-placeholder)
        re.compile(r"(?i)[_-](here|placeholder)$"),
        # Placeholder keywords repeated or as majority of string
        # Match if keyword appears 2+ times (e.g., DUMMYDUMMY, TESTTESTTEST)
        re.compile(r"(?i)(test|dummy|sample|fake){2,}"),
        # Placeholder keywords as standalone value (whole string, case-insensitive)
        # e.g., "test", "dummy", "sample", "fake" by themselves
        re.compile(r"(?i)^(test|dummy|sample|fake|insert|enter|replace)$"),
        # xxx, XXXX, etc. (3-10 x's, case-insensitive, whole string)
        re.compile(r"(?i)^x{3,10}$"),
        # <YOUR_API_KEY> format
        re.compile(r"<[^>]+>"),
        # {API_KEY} or {{API_KEY}} (must be entire string)
        re.compile(r"^\{+[^}]+\}+$"),
        # ${API_KEY} (must be entire string)
        re.compile(r"^\$\{[^}]+\}$"),
        # [API_KEY] (must be entire string)
        re.compile(r"^\[.*\]$"),
        # Obviously fake patterns (must be whole string)
        re.compile(r"^(000000+|111111+|123456+|654321+)$"),
        # All lowercase single word (likely a placeholder word like "password", "secret")
        re.compile(r"^[a-z]+$"),
    ]

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Detect hardcoded secrets in source code.

        Scans code line-by-line for patterns matching known secret formats,
        filters placeholders, calculates confidence scores with entropy analysis,
        and optionally integrates Gitleaks for comprehensive detection.

        Args:
            code: Source code string to scan
            classes: Extracted class information (not used)
            functions: Extracted function information (not used)
            ast_root: Optional AST root node (not used)
            context: Optional context dict (may contain 'file_path' for Gitleaks)

        Returns:
            Dictionary containing:
            - total_secrets_found: Total count of detected secrets
            - high_confidence_secrets: Count with confidence >= 0.7
            - critical_secrets: Count of critical severity secrets
            - secrets_by_type: Dict of secret type → count
            - secrets_by_severity: Dict of severity → count
            - has_secrets: Boolean indicating any secrets found
            - avg_secret_entropy: Average entropy of detected secrets
            - max_secret_entropy: Maximum entropy found
            - high_entropy_secrets: Count of secrets with entropy > 4.0
            - secrets: List of detailed findings with metadata

        Example:
            >>> result = extractor.extract(code, [], [], None, {"file_path": "app.py"})
            >>> print(f"Found {result['total_secrets_found']} secrets")
            >>> print(f"Critical: {result['critical_secrets']}")
            >>> print(f"Average entropy: {result['avg_secret_entropy']}")
            >>> for secret in result['secrets']:
            ...     print(f"Line {secret['line']}: {secret['type']} (confidence: {secret['confidence']}, entropy: {secret['entropy']})")
        """
        # Validate input
        validate_code_string(code)

        if not code.strip():
            return {
                "total_secrets_found": 0,
                "high_confidence_secrets": 0,
                "critical_secrets": 0,
                "secrets_by_type": {},
                "secrets_by_severity": {"critical": 0, "high": 0, "medium": 0, "low": 0},
                "has_secrets": False,
                "avg_secret_entropy": 0.0,
                "max_secret_entropy": 0.0,
                "high_entropy_secrets": 0,
                "secrets": [],
            }

        # Scan code for secrets using built-in patterns
        builtin_secrets = self._scan_code(code)

        # Optionally run Gitleaks if file_path is available
        gitleaks_secrets = []
        if context and "file_path" in context:
            gitleaks_secrets = self._run_gitleaks(context.get("file_path"))

        # Merge results, avoiding duplicates
        if gitleaks_secrets:
            secrets = self._merge_secrets(builtin_secrets, gitleaks_secrets)
        else:
            secrets = builtin_secrets

        # Calculate aggregate metrics
        total_secrets = len(secrets)
        high_confidence = sum(1 for s in secrets if s["confidence"] >= 0.7)
        critical_count = sum(1 for s in secrets if s["severity"] == "critical")

        secrets_by_type = self._group_by_type(secrets)
        secrets_by_severity = self._group_by_severity(secrets)

        # Calculate entropy metrics
        if secrets:
            entropies = [s["entropy"] for s in secrets]
            avg_entropy = sum(entropies) / len(entropies)
            max_entropy = max(entropies)
            high_entropy_count = sum(1 for e in entropies if e > 4.0)
        else:
            avg_entropy = 0.0
            max_entropy = 0.0
            high_entropy_count = 0

        return {
            "total_secrets_found": total_secrets,
            "high_confidence_secrets": high_confidence,
            "critical_secrets": critical_count,
            "secrets_by_type": secrets_by_type,
            "secrets_by_severity": secrets_by_severity,
            "has_secrets": total_secrets > 0,
            "avg_secret_entropy": round(avg_entropy, 2),
            "max_secret_entropy": round(max_entropy, 2),
            "high_entropy_secrets": high_entropy_count,
            "secrets": secrets,
        }

    def _scan_code(self, code: str) -> List[Dict[str, Any]]:
        """
        Scan code line-by-line for secret patterns.

        Performs regex pattern matching and calculates Shannon entropy
        for each detected secret to improve confidence scoring.

        Args:
            code: Source code string

        Returns:
            List of detected secrets with metadata including entropy
        """
        secrets = []
        seen_secrets = set()  # Track (line, value) to avoid duplicates
        lines = code.splitlines()

        for line_num, line in enumerate(lines, start=1):
            # Skip lines that are clearly documentation showing bad examples
            # Look for patterns like: // NEVER DO THIS, // BAD, etc.
            # But NOT "Don't use this key" which is just a warning comment
            if re.search(r"//\s*NEVER\s+(DO\s+THIS|USE|STORE)", line, re.IGNORECASE):
                continue
            if re.search(r"#\s*NEVER\s+(DO\s+THIS|USE|STORE)", line, re.IGNORECASE):
                continue
            # Skip lines in array of bad examples
            if re.search(r"bad\s*:\s*\[", line, re.IGNORECASE):
                continue

            # Skip lines using environment variables (GOOD practice, not secrets)
            # Python: os.getenv(), os.environ.get(), os.environ[]
            # JavaScript: process.env.
            # Ruby: ENV[]
            if re.search(r"(os\.getenv|os\.environ|process\.env|ENV\[)", line):
                continue

            # Check each pattern
            for secret_type, pattern, severity in self.SECRET_PATTERNS:
                matches = pattern.finditer(line)

                for match in matches:
                    # Extract matched value
                    if match.groups():
                        # Pattern has capture group (e.g., api_key = "VALUE")
                        # Use the last non-None captured group (the actual secret value)
                        # For patterns like (key|token|hash)\d*\s*=\s*"([value])", we want group 2, not group 1
                        value = None
                        for i in range(len(match.groups()), 0, -1):
                            group_val = match.group(i)
                            if group_val is not None:
                                # If this is group 1 and it's a short word (likely variable name prefix), skip it
                                if i == 1 and len(group_val) <= 10 and group_val.isalpha():
                                    continue
                                value = group_val
                                break
                        if value is None:
                            value = match.group(0)
                    else:
                        # Pattern matches entire value
                        value = match.group(0)

                    # Filter placeholders
                    if self._is_placeholder(value):
                        continue

                    # Check for duplicate detection (same value on same line)
                    secret_key = (line_num, value)
                    if secret_key in seen_secrets:
                        continue
                    seen_secrets.add(secret_key)

                    # Calculate entropy for the secret value
                    entropy = calculate_shannon_entropy(value)

                    # Calculate confidence with entropy
                    confidence, entropy_value = self._calculate_confidence(value, secret_type, entropy)

                    # Create snippet (truncate for safety)
                    snippet = self._create_snippet(line, match.start(), match.end())

                    secrets.append({
                        "type": secret_type,
                        "line": line_num,
                        "snippet": snippet,
                        "confidence": confidence,
                        "severity": severity,
                        "entropy": entropy_value,
                    })

        return secrets

    def _is_placeholder(self, value: str) -> bool:
        """
        Check if a value appears to be a placeholder/example.

        Detects common placeholder patterns used in documentation and
        test code to reduce false positives.

        Args:
            value: The detected secret value

        Returns:
            True if value appears to be a placeholder, False otherwise

        Examples:
            >>> self._is_placeholder("YOUR_API_KEY_HERE")  # True
            >>> self._is_placeholder("test_key_123")       # True
            >>> self._is_placeholder("aBc123XyZ987")       # False (looks real)
        """
        if not value:
            return True

        # Check against placeholder patterns
        for pattern in self.PLACEHOLDER_PATTERNS:
            if pattern.search(value):
                return True

        # Check for excessive repetition (e.g., "aaaaaaa")
        if len(value) > 5:
            unique_chars = len(set(value.lower()))
            if unique_chars <= 2:
                return True

        return False

    def _calculate_confidence(self, value: str, secret_type: str, entropy: Optional[float] = None) -> Tuple[float, float]:
        """
        Calculate confidence score for a detected secret.

        Uses multiple heuristics including Shannon entropy to estimate likelihood
        that the detected value is a real secret vs. a false positive.

        Scoring factors:
        - Length (longer = more confident)
        - Shannon entropy (randomness, higher = more confident)
        - Character diversity (more varied = more confident)
        - Secret type (some types have higher base confidence)
        - Entropy-based randomness detection

        Args:
            value: The detected secret value
            secret_type: Type of secret (aws_access_key, github_token, etc.)
            entropy: Pre-calculated Shannon entropy (will calculate if None)

        Returns:
            Tuple of (confidence_score, entropy_value)
            - confidence_score: Float between 0.0 and 1.0
            - entropy_value: Shannon entropy of the value

        Examples:
            >>> conf, ent = self._calculate_confidence("AKIAIOSFODNN7EXAMPLE", "aws_access_key")
            >>> conf
            0.92  # High confidence - matches AWS format + high entropy
            >>> ent
            4.17
            >>> conf, ent = self._calculate_confidence("test123", "generic_api_key")
            >>> conf
            0.35  # Low confidence - low entropy
            >>> ent
            2.52
        """
        if not value:
            return 0.0, 0.0

        # Calculate entropy if not provided
        if entropy is None:
            entropy = calculate_shannon_entropy(value)

        confidence = 0.5  # Base confidence

        # Factor 1: Length
        if len(value) >= 32:
            confidence += 0.2
        elif len(value) >= 20:
            confidence += 0.1

        # Factor 2: Character diversity (basic entropy approximation)
        unique_chars = len(set(value))
        diversity_ratio = unique_chars / len(value)

        if diversity_ratio > 0.6:
            confidence += 0.2
        elif diversity_ratio > 0.4:
            confidence += 0.1

        # Factor 3: Contains mix of upper, lower, and digits
        has_upper = any(c.isupper() for c in value)
        has_lower = any(c.islower() for c in value)
        has_digit = any(c.isdigit() for c in value)

        char_variety = sum([has_upper, has_lower, has_digit])
        if char_variety >= 3:
            confidence += 0.15
        elif char_variety >= 2:
            confidence += 0.05

        # Factor 4: Secret type base confidence adjustment
        high_confidence_types = {
            "aws_access_key",  # Very specific format
            "github_token",
            "github_oauth_token",
            "github_app_token",
            "github_refresh_token",
            "slack_token",
            "slack_webhook",
            "stripe_api_key",
            "sendgrid_api_key",
            "twilio_account_sid",
            "private_key_rsa",
            "private_key_ec",
            "private_key_openssh",
        }

        if secret_type in high_confidence_types:
            confidence += 0.1

        # Factor 5: Shannon entropy boost
        # High entropy (> 4.0) suggests random/encoded data (likely a real secret)
        if has_high_entropy(value, threshold=4.0):
            confidence += 0.2

        # Factor 6: Very high entropy further boost
        # Analyze entropy characteristics
        entropy_analysis = calculate_entropy_for_secret_types(value)
        if entropy_analysis.get("appears_random", False):
            confidence += 0.1

        # Cap at 1.0
        return min(round(confidence, 2), 1.0), round(entropy, 2)

    def _classify_severity(self, secret_type: str, confidence: float) -> str:
        """
        Classify severity level for a detected secret.

        Severity indicates the potential security impact if the secret
        is compromised.

        Args:
            secret_type: Type of secret
            confidence: Confidence score (0.0-1.0)

        Returns:
            Severity level: "critical", "high", "medium", or "low"

        Classification:
            - critical: Production credentials, private keys
            - high: Service tokens with broad access
            - medium: Generic API keys, test credentials
            - low: Passwords (could be test data), low confidence detections
        """
        # Get base severity from pattern definition
        for pattern_type, _, severity in self.SECRET_PATTERNS:
            if pattern_type == secret_type:
                base_severity = severity
                break
        else:
            base_severity = "medium"

        # Downgrade if low confidence
        if confidence < 0.5:
            severity_map = {
                "critical": "high",
                "high": "medium",
                "medium": "low",
                "low": "low",
            }
            return severity_map.get(base_severity, "low")

        return base_severity

    def _create_snippet(self, line: str, start: int, end: int, max_length: int = 50) -> str:
        """
        Create a safe snippet showing context around the secret.

        Truncates the secret value to avoid exposing full credentials
        in analysis output.

        Args:
            line: Full line of code
            start: Start position of secret in line
            end: End position of secret in line
            max_length: Maximum snippet length (default: 50 chars)

        Returns:
            Truncated snippet with "..." indicating truncation

        Example:
            >>> line = "api_key = 'AKIAIOSFODNN7EXAMPLEKEY12345'"
            >>> snippet = self._create_snippet(line, 10, 41)
            >>> print(snippet)
            "api_key = 'AKIAIOSFO...'"
        """
        # Get context before and after secret
        context_before = line[:start]
        secret_value = line[start:end]
        context_after = line[end:]

        # Truncate secret to first 10 chars + "..."
        if len(secret_value) > 10:
            secret_truncated = secret_value[:10] + "..."
        else:
            secret_truncated = secret_value

        # Build snippet
        snippet = context_before + secret_truncated + context_after

        # Truncate overall snippet if too long
        if len(snippet) > max_length:
            snippet = snippet[:max_length] + "..."

        return snippet.strip()

    def _group_by_type(self, secrets: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Aggregate secrets by type.

        Args:
            secrets: List of detected secrets

        Returns:
            Dictionary mapping secret type → count

        Example:
            >>> secrets = [
            ...     {"type": "aws_access_key", ...},
            ...     {"type": "aws_access_key", ...},
            ...     {"type": "github_token", ...}
            ... ]
            >>> self._group_by_type(secrets)
            {"aws_access_key": 2, "github_token": 1}
        """
        type_counts: Dict[str, int] = {}

        for secret in secrets:
            secret_type = secret["type"]
            type_counts[secret_type] = type_counts.get(secret_type, 0) + 1

        return type_counts

    def _group_by_severity(self, secrets: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Aggregate secrets by severity level.

        Args:
            secrets: List of detected secrets

        Returns:
            Dictionary mapping severity → count

        Example:
            >>> secrets = [
            ...     {"severity": "critical", ...},
            ...     {"severity": "high", ...},
            ...     {"severity": "critical", ...}
            ... ]
            >>> self._group_by_severity(secrets)
            {"critical": 2, "high": 1, "medium": 0, "low": 0}
        """
        # Initialize all severity levels to 0
        severity_counts = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
        }

        for secret in secrets:
            severity = secret["severity"]
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        return severity_counts

    def _run_gitleaks(self, file_path: Optional[str]) -> List[Dict[str, Any]]:
        """
        Optional: Run Gitleaks for comprehensive secret scanning.

        Gitleaks is an external tool that provides additional secret detection
        using its own extensive ruleset. This method gracefully falls back if
        Gitleaks is not installed or encounters errors.

        Args:
            file_path: Path to file being analyzed (optional)

        Returns:
            List of additional secrets found by Gitleaks

        Note:
            Requires Gitleaks CLI to be installed:
            - macOS: brew install gitleaks
            - Linux: Download from https://github.com/gitleaks/gitleaks/releases
            - Windows: scoop install gitleaks
        """
        if not file_path or not os.path.exists(file_path):
            return []

        try:
            # Run Gitleaks in detect mode with JSON output
            result = subprocess.run(
                [
                    'gitleaks',
                    'detect',
                    '--source', file_path,
                    '--report-format', 'json',
                    '--no-git',  # Don't require git repo
                    '--report-path', '-',  # Output to stdout
                ],
                capture_output=True,
                text=True,
                timeout=30
            )

            # Parse JSON output if available
            if result.stdout:
                try:
                    gitleaks_findings = json.loads(result.stdout)
                    return self._parse_gitleaks_results(gitleaks_findings)
                except json.JSONDecodeError:
                    logger.debug(f"Failed to parse Gitleaks JSON output for {file_path}")
                    return []

        except FileNotFoundError:
            # Gitleaks not installed - silently continue
            logger.debug("Gitleaks CLI not found - skipping Gitleaks scan")
        except subprocess.TimeoutExpired:
            logger.warning(f"Gitleaks scan timed out for {file_path}")
        except (OSError, ValueError, subprocess.CalledProcessError) as e:
            # Specific exceptions from Gitleaks execution:
            # - OSError: Permission errors, file system issues
            # - ValueError: Invalid data or parsing errors
            # - CalledProcessError: Gitleaks execution errors
            # Graceful degradation: return empty results, analysis continues without secrets scan
            logger.debug(f"Gitleaks scan failed for {file_path}: {e}")

        return []

    def _parse_gitleaks_results(self, gitleaks_findings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Parse Gitleaks JSON output into our secret format.

        Gitleaks JSON format:
        [
            {
                "Description": "AWS Access Key",
                "StartLine": 42,
                "EndLine": 42,
                "StartColumn": 15,
                "EndColumn": 35,
                "Match": "AKIAIOSFODNN7EXAMPLE",
                "Secret": "AKIAIOSFODNN7EXAMPLE",
                "File": "path/to/file.py",
                "RuleID": "aws-access-token",
                "Entropy": 4.5,
                ...
            }
        ]

        Args:
            gitleaks_findings: List of Gitleaks finding dictionaries

        Returns:
            List of secrets in our format
        """
        parsed_secrets = []

        for finding in gitleaks_findings:
            # Map Gitleaks rule to our secret type
            rule_id = finding.get("RuleID", "unknown")
            secret_type = self._map_gitleaks_rule(rule_id)

            # Extract secret value
            secret_value = finding.get("Secret", finding.get("Match", ""))

            # Calculate entropy if not provided
            gitleaks_entropy = finding.get("Entropy")
            if gitleaks_entropy is not None:
                entropy = gitleaks_entropy
            else:
                entropy = calculate_shannon_entropy(secret_value)

            # Calculate confidence
            confidence, entropy_value = self._calculate_confidence(
                secret_value,
                secret_type,
                entropy
            )

            # Determine severity from rule description
            description = finding.get("Description", "").lower()
            if "aws" in description or "private key" in description or "stripe" in description:
                severity = "critical"
            elif "github" in description or "slack" in description or "token" in description:
                severity = "high"
            else:
                severity = "medium"

            # Create snippet from match
            snippet = secret_value[:10] + "..." if len(secret_value) > 10 else secret_value

            parsed_secrets.append({
                "type": secret_type,
                "line": finding.get("StartLine", 0),
                "snippet": snippet,
                "confidence": confidence,
                "severity": severity,
                "entropy": entropy_value,
                "source": "gitleaks",  # Mark as Gitleaks finding
            })

        return parsed_secrets

    def _map_gitleaks_rule(self, rule_id: str) -> str:
        """
        Map Gitleaks rule ID to our secret type naming.

        Args:
            rule_id: Gitleaks rule identifier

        Returns:
            Corresponding secret type in our taxonomy
        """
        # Map common Gitleaks rules to our types
        rule_mapping = {
            "aws-access-token": "aws_access_key",
            "aws-secret-key": "aws_secret_key",
            "github-pat": "github_token",
            "github-oauth": "github_oauth_token",
            "github-app-token": "github_app_token",
            "github-refresh-token": "github_refresh_token",
            "slack-access-token": "slack_token",
            "slack-webhook-url": "slack_webhook",
            "stripe-access-token": "stripe_api_key",
            "google-api-key": "google_api_key",
            "private-key": "private_key_rsa",
            "generic-api-key": "generic_api_key",
            "jwt": "jwt_token",
        }

        return rule_mapping.get(rule_id, f"gitleaks_{rule_id}")

    def _merge_secrets(
        self,
        builtin_secrets: List[Dict[str, Any]],
        gitleaks_secrets: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Merge built-in and Gitleaks detections, avoiding duplicates.

        Deduplication strategy:
        - Same line + same type = duplicate (keep higher confidence)
        - Same line + different type = keep both

        Args:
            builtin_secrets: Secrets detected by built-in patterns
            gitleaks_secrets: Secrets detected by Gitleaks

        Returns:
            Merged list of unique secrets
        """
        # Start with all built-in secrets
        merged = list(builtin_secrets)

        # Track (line, type) pairs for deduplication
        existing_keys = {(s["line"], s["type"]) for s in builtin_secrets}

        for gitleaks_secret in gitleaks_secrets:
            key = (gitleaks_secret["line"], gitleaks_secret["type"])

            if key in existing_keys:
                # Duplicate found - replace if Gitleaks has higher confidence
                for i, existing in enumerate(merged):
                    if existing["line"] == key[0] and existing["type"] == key[1]:
                        if gitleaks_secret["confidence"] > existing["confidence"]:
                            merged[i] = gitleaks_secret
                        break
            else:
                # New finding from Gitleaks
                merged.append(gitleaks_secret)
                existing_keys.add(key)

        return merged
