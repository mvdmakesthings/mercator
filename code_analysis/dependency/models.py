"""
Dependency analysis data models.

This module defines Pydantic models for representing dependencies,
vulnerabilities, and dependency health information across multiple
package ecosystems (Python, JavaScript/TypeScript, Ruby).

Models:
    Dependency: Represents a package dependency
    Vulnerability: Represents a security vulnerability (CVE/GHSA)
    DependencyHealth: Health status of a dependency (outdated, vulnerable)
    VulnerabilitySeverity: Severity levels for vulnerabilities
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import List, Optional


class VulnerabilitySeverity(str, Enum):
    """
    Vulnerability severity levels.

    Based on CVSS v3.0 severity ratings:
    - CRITICAL: CVSS 9.0-10.0
    - HIGH: CVSS 7.0-8.9
    - MEDIUM: CVSS 4.0-6.9
    - LOW: CVSS 0.1-3.9
    - INFO: Informational only
    - UNKNOWN: Severity not available
    """

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"
    UNKNOWN = "unknown"


class PackageEcosystem(str, Enum):
    """
    Supported package ecosystems.

    Matches OSV API ecosystem identifiers.
    """

    PYPI = "PyPI"  # Python
    NPM = "npm"  # JavaScript/Node.js
    RUBYGEMS = "RubyGems"  # Ruby
    MAVEN = "Maven"  # Java
    NUGET = "NuGet"  # .NET
    GO = "Go"  # Go modules
    CARGO = "crates.io"  # Rust
    UNKNOWN = "unknown"


@dataclass
class Dependency:
    """
    Represents a package dependency.

    Attributes:
        name: Package name (e.g., "flask", "react", "rails")
        version: Installed version (e.g., "2.0.1", "18.2.0")
        ecosystem: Package ecosystem (PyPI, npm, RubyGems, etc.)
        manifest_file: Path to manifest file where dependency was found
        is_dev: Whether this is a development dependency
        extras: Optional extras/features (e.g., ["security"] for requests[security])

    Example:
        >>> dep = Dependency(
        ...     name="flask",
        ...     version="0.5",
        ...     ecosystem=PackageEcosystem.PYPI,
        ...     manifest_file="requirements.txt"
        ... )
        >>> print(f"{dep.name}=={dep.version}")
        flask==0.5
    """

    name: str
    version: str
    ecosystem: PackageEcosystem
    manifest_file: str
    is_dev: bool = False
    extras: Optional[List[str]] = None

    def __post_init__(self) -> None:
        """Validate and normalize dependency data."""
        # Ensure ecosystem is PackageEcosystem enum
        if isinstance(self.ecosystem, str):
            try:
                self.ecosystem = PackageEcosystem(self.ecosystem)
            except ValueError:
                self.ecosystem = PackageEcosystem.UNKNOWN

    def __str__(self) -> str:
        """String representation: name==version."""
        extras_str = f"[{','.join(self.extras)}]" if self.extras else ""
        return f"{self.name}{extras_str}=={self.version}"


@dataclass
class Vulnerability:
    """
    Represents a security vulnerability.

    Based on OSV (Open Source Vulnerabilities) schema.

    Attributes:
        id: Vulnerability ID (e.g., "CVE-2024-1234", "GHSA-xxxx-xxxx-xxxx")
        severity: Severity level (critical, high, medium, low)
        summary: Brief description of the vulnerability
        details: Detailed description (optional)
        fix_versions: List of versions that fix the vulnerability
        cwe: Common Weakness Enumeration IDs (e.g., ["CWE-79"])
        cvss_score: CVSS v3.0 score (0.0-10.0, optional)
        references: URLs to advisories and patches
        published: Publication date (optional)
        modified: Last modified date (optional)

    Example:
        >>> vuln = Vulnerability(
        ...     id="CVE-2024-1234",
        ...     severity=VulnerabilitySeverity.HIGH,
        ...     summary="Cross-site scripting vulnerability",
        ...     fix_versions=["1.0.1", "2.0.0"],
        ...     cwe=["CWE-79"],
        ...     cvss_score=7.5
        ... )
        >>> print(f"{vuln.id}: {vuln.severity.value.upper()}")
        CVE-2024-1234: HIGH
    """

    id: str
    severity: VulnerabilitySeverity
    summary: str
    details: Optional[str] = None
    fix_versions: Optional[List[str]] = None
    cwe: Optional[List[str]] = None
    cvss_score: Optional[float] = None
    references: Optional[List[str]] = None
    published: Optional[datetime] = None
    modified: Optional[datetime] = None

    def __post_init__(self) -> None:
        """Validate and normalize vulnerability data."""
        # Ensure severity is VulnerabilitySeverity enum
        if isinstance(self.severity, str):
            try:
                self.severity = VulnerabilitySeverity(self.severity.lower())
            except ValueError:
                self.severity = VulnerabilitySeverity.UNKNOWN

        # Ensure fix_versions is a list
        if self.fix_versions is None:
            self.fix_versions = []

        # Ensure cwe is a list
        if self.cwe is None:
            self.cwe = []

        # Ensure references is a list
        if self.references is None:
            self.references = []

    def __str__(self) -> str:
        """String representation: ID (severity)."""
        return f"{self.id} ({self.severity.value.upper()})"


@dataclass
class DependencyHealth:
    """
    Represents the health status of a dependency.

    Combines version information, vulnerability data, and health metrics
    for a single package dependency.

    Attributes:
        dependency: The dependency being analyzed
        latest_version: Latest available version (None if unknown)
        is_outdated: Whether current version is behind latest
        vulnerabilities: List of known vulnerabilities
        vulnerability_count: Total vulnerability count
        critical_count: Count of critical severity vulnerabilities
        high_count: Count of high severity vulnerabilities
        medium_count: Count of medium severity vulnerabilities
        low_count: Count of low severity vulnerabilities
        health_score: Composite health score (0-100, higher is better)

    Example:
        >>> dep = Dependency(name="flask", version="0.5", ecosystem=PackageEcosystem.PYPI, manifest_file="requirements.txt")
        >>> vuln = Vulnerability(id="CVE-2019-1010083", severity=VulnerabilitySeverity.HIGH, summary="XSS vulnerability", fix_versions=["1.0"])
        >>> health = DependencyHealth(
        ...     dependency=dep,
        ...     latest_version="3.0.0",
        ...     is_outdated=True,
        ...     vulnerabilities=[vuln]
        ... )
        >>> print(f"Health score: {health.health_score}/100")
        Health score: 30/100
    """

    dependency: Dependency
    latest_version: Optional[str] = None
    is_outdated: bool = False
    vulnerabilities: Optional[List[Vulnerability]] = None

    def __post_init__(self) -> None:
        """Calculate derived health metrics."""
        if self.vulnerabilities is None:
            self.vulnerabilities = []

    @property
    def vulnerability_count(self) -> int:
        """Total number of vulnerabilities."""
        return len(self.vulnerabilities or [])

    @property
    def critical_count(self) -> int:
        """Count of critical severity vulnerabilities."""
        return sum(
            1
            for v in (self.vulnerabilities or [])
            if v.severity == VulnerabilitySeverity.CRITICAL
        )

    @property
    def high_count(self) -> int:
        """Count of high severity vulnerabilities."""
        return sum(
            1 for v in (self.vulnerabilities or []) if v.severity == VulnerabilitySeverity.HIGH
        )

    @property
    def medium_count(self) -> int:
        """Count of medium severity vulnerabilities."""
        return sum(
            1
            for v in (self.vulnerabilities or [])
            if v.severity == VulnerabilitySeverity.MEDIUM
        )

    @property
    def low_count(self) -> int:
        """Count of low severity vulnerabilities."""
        return sum(
            1 for v in (self.vulnerabilities or []) if v.severity == VulnerabilitySeverity.LOW
        )

    @property
    def health_score(self) -> float:
        """
        Calculate composite health score (0-100).

        Scoring formula:
        - Start at 100
        - -50 points per critical vulnerability
        - -30 points per high vulnerability
        - -15 points per medium vulnerability
        - -5 points per low vulnerability
        - -10 points if outdated
        - Minimum score: 0

        Returns:
            Health score from 0-100 (100 = perfectly healthy)
        """
        score = 100.0

        # Deduct points for vulnerabilities
        score -= self.critical_count * 50
        score -= self.high_count * 30
        score -= self.medium_count * 15
        score -= self.low_count * 5

        # Deduct points for being outdated
        if self.is_outdated:
            score -= 10

        # Ensure score doesn't go below 0
        return max(0.0, score)

    def __str__(self) -> str:
        """String representation: dependency name and health score."""
        return f"{self.dependency.name}: {self.health_score}/100 (vulns: {self.vulnerability_count})"
