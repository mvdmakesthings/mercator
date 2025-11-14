"""
Dependency analysis module for Mercator.

This module provides tools for analyzing package dependencies across
multiple ecosystems (Python, JavaScript/TypeScript, Ruby) including:
- Manifest file parsing
- Vulnerability scanning via OSV API
- Dependency health metrics

Modules:
    models: Data models for dependencies and vulnerabilities
    manifest_parsers: Parsers for various dependency manifest formats
    osv_client: Client for querying OSV (Open Source Vulnerabilities) API
"""

from code_analysis.dependency.models import (
    Dependency,
    DependencyHealth,
    PackageEcosystem,
    Vulnerability,
    VulnerabilitySeverity,
)

__all__ = [
    "Dependency",
    "Vulnerability",
    "DependencyHealth",
    "VulnerabilitySeverity",
    "PackageEcosystem",
]
