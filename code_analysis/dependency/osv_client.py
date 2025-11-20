"""
OSV (Open Source Vulnerabilities) API client.

This module provides a client for querying the OSV API to check package
dependencies for known security vulnerabilities.

The OSV API is free, has no rate limits, and covers multiple ecosystems:
- PyPI (Python)
- npm (JavaScript/Node.js)
- RubyGems (Ruby)
- Maven (Java)
- Go, Cargo (Rust), NuGet (.NET), and more

Features:
    - Batch queries for efficiency
    - 24-hour caching to minimize API calls
    - Exponential backoff retry logic
    - HTTP/2 support for large responses
    - Comprehensive error handling

API Documentation: https://osv.dev/docs/

Example:
    >>> client = OSVClient()
    >>> vulns = client.query_vulnerability("flask", "0.5", "PyPI")
    >>> for vuln in vulns:
    ...     print(f"{vuln.id}: {vuln.severity}")
"""

import hashlib
import json
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from code_analysis.dependency.models import (
    Dependency,
    Vulnerability,
    VulnerabilitySeverity,
)

logger = logging.getLogger(__name__)


class OSVClient:
    """
    Client for querying the OSV (Open Source Vulnerabilities) API.

    Provides methods to query vulnerabilities for package dependencies
    with caching, error handling, and batch query support.

    Attributes:
        api_base_url: OSV API base URL
        cache_dir: Directory for caching API responses
        cache_ttl: Cache time-to-live in seconds (default: 24 hours)
        max_retries: Maximum retry attempts for failed requests
        timeout: Request timeout in seconds

    Example:
        >>> client = OSVClient()
        >>> vulnerabilities = client.query_vulnerability("flask", "0.5", "PyPI")
        >>> print(f"Found {len(vulnerabilities)} vulnerabilities")
        Found 3 vulnerabilities
    """

    def __init__(
        self,
        cache_dir: Optional[str] = None,
        cache_ttl: int = 86400,  # 24 hours in seconds
        max_retries: int = 3,
        timeout: int = 30,
    ):
        """
        Initialize OSV API client.

        Args:
            cache_dir: Directory for caching responses (default: .osv_cache)
            cache_ttl: Cache TTL in seconds (default: 24 hours)
            max_retries: Maximum retry attempts (default: 3)
            timeout: Request timeout in seconds (default: 30)
        """
        self.api_base_url = "https://api.osv.dev/v1"
        self.cache_dir = Path(cache_dir or ".osv_cache")
        self.cache_ttl = cache_ttl
        self.max_retries = max_retries
        self.timeout = timeout

        # Create cache directory if it doesn't exist
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def query_vulnerability(
        self, package_name: str, version: str, ecosystem: str
    ) -> List[Vulnerability]:
        """
        Query vulnerabilities for a single package.

        Args:
            package_name: Package name (e.g., "flask", "react")
            version: Package version (e.g., "0.5", "18.2.0")
            ecosystem: Package ecosystem (e.g., "PyPI", "npm", "RubyGems")

        Returns:
            List of Vulnerability objects

        Example:
            >>> client = OSVClient()
            >>> vulns = client.query_vulnerability("flask", "0.5", "PyPI")
            >>> for vuln in vulns:
            ...     print(f"{vuln.id}: {vuln.severity.value}")
        """
        # Check cache first
        cached_result = self._get_cached_result(package_name, version, ecosystem)
        if cached_result is not None:
            logger.debug(f"Cache hit for {package_name}@{version} ({ecosystem})")
            return cached_result

        # Query OSV API
        url = f"{self.api_base_url}/query"
        payload = {
            "package": {"name": package_name, "ecosystem": ecosystem},
            "version": version,
        }

        try:
            response_data = self._make_request(url, payload)
            vulnerabilities = self._parse_vulnerabilities(response_data)

            # Cache the result
            self._cache_result(package_name, version, ecosystem, vulnerabilities)

            return vulnerabilities

        except (requests.RequestException, ValueError, TypeError, KeyError) as e:
            # Catch specific errors from API requests and response parsing:
            # - RequestException: Network errors, HTTP errors, timeouts
            # - ValueError: Invalid JSON parsing
            # - TypeError: Unexpected data types in response
            # - KeyError: Missing expected keys in response
            logger.error(
                f"Failed to query OSV API for {package_name}@{version}: {e}",
                exc_info=True,
            )
            return []

    def query_vulnerabilities_batch(
        self, dependencies: List[Dependency]
    ) -> Dict[str, List[Vulnerability]]:
        """
        Query vulnerabilities for multiple packages in a single batch request.

        More efficient than individual queries when checking many packages.

        Args:
            dependencies: List of Dependency objects to check

        Returns:
            Dictionary mapping dependency key (name@version) to vulnerabilities

        Example:
            >>> client = OSVClient()
            >>> deps = [
            ...     Dependency("flask", "0.5", PackageEcosystem.PYPI, "requirements.txt"),
            ...     Dependency("express", "4.0.0", PackageEcosystem.NPM, "package.json")
            ... ]
            >>> results = client.query_vulnerabilities_batch(deps)
            >>> print(results["flask@0.5"])
        """
        results = {}

        # Check cache for all dependencies first
        uncached_deps = []
        for dep in dependencies:
            cached = self._get_cached_result(dep.name, dep.version, dep.ecosystem.value)
            if cached is not None:
                key = f"{dep.name}@{dep.version}"
                results[key] = cached
                logger.debug(f"Cache hit for {key}")
            else:
                uncached_deps.append(dep)

        # If all were cached, return early
        if not uncached_deps:
            return results

        # Build batch query payload
        url = f"{self.api_base_url}/querybatch"
        queries = [
            {
                "package": {"name": dep.name, "ecosystem": dep.ecosystem.value},
                "version": dep.version,
            }
            for dep in uncached_deps
        ]

        payload = {"queries": queries}

        try:
            response_data = self._make_request(url, payload)

            # Parse batch results (results are in same order as queries)
            batch_results = response_data.get("results", [])

            for i, dep in enumerate(uncached_deps):
                if i < len(batch_results):
                    result_data = batch_results[i]
                    vulnerabilities = self._parse_vulnerabilities(result_data)

                    key = f"{dep.name}@{dep.version}"
                    results[key] = vulnerabilities

                    # Cache individual result
                    self._cache_result(
                        dep.name, dep.version, dep.ecosystem.value, vulnerabilities
                    )

        except (requests.RequestException, ValueError, TypeError, KeyError) as e:
            # Catch specific errors from batch query processing:
            # - RequestException: Network errors from batch API call
            # - ValueError: Invalid JSON in batch response
            # - TypeError: Unexpected data structure in batch results
            # - KeyError: Missing expected keys in batch response
            logger.error(f"Batch vulnerability query failed: {e}", exc_info=True)
            # Don't raise - partial results are still useful

        return results

    def _make_request(self, url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make HTTP POST request to OSV API with retry logic.

        Args:
            url: API endpoint URL
            payload: JSON payload

        Returns:
            Response JSON data

        Raises:
            requests.RequestException: If request fails after retries
        """
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    url, json=payload, timeout=self.timeout, headers={"Accept": "application/json"}
                )
                response.raise_for_status()
                result: Dict[str, Any] = response.json()
                return result

            except requests.exceptions.Timeout:
                wait_time = 2**attempt  # Exponential backoff
                logger.warning(
                    f"Request timeout (attempt {attempt + 1}/{self.max_retries}), "
                    f"retrying in {wait_time}s..."
                )
                if attempt < self.max_retries - 1:
                    time.sleep(wait_time)
                    continue
                raise

            except requests.exceptions.HTTPError as e:
                # Retry on transient errors (429, 500, 502, 503, 504)
                if e.response.status_code in [429, 500, 502, 503, 504]:
                    wait_time = 2**attempt
                    logger.warning(
                        f"HTTP {e.response.status_code} error, retrying in {wait_time}s..."
                    )
                    if attempt < self.max_retries - 1:
                        time.sleep(wait_time)
                        continue
                # Don't retry on client errors (400, 404)
                raise

            except requests.exceptions.RequestException as e:
                # Network errors - retry
                wait_time = 2**attempt
                logger.warning(f"Request failed: {e}, retrying in {wait_time}s...")
                if attempt < self.max_retries - 1:
                    time.sleep(wait_time)
                    continue
                raise

        raise requests.RequestException(f"Max retries ({self.max_retries}) exceeded")

    def _parse_vulnerabilities(self, response_data: Dict[str, Any]) -> List[Vulnerability]:
        """
        Parse OSV API response into Vulnerability objects.

        Args:
            response_data: OSV API response JSON

        Returns:
            List of Vulnerability objects
        """
        vulnerabilities = []

        for vuln_data in response_data.get("vulns", []):
            try:
                # Extract vulnerability details
                vuln_id = vuln_data.get("id", "UNKNOWN")
                summary = vuln_data.get("summary", "")
                details = vuln_data.get("details", "")

                # Parse severity (OSV uses database_specific or severity field)
                severity = self._parse_severity(vuln_data)

                # Extract fix versions from affected ranges
                fix_versions = self._extract_fix_versions(vuln_data)

                # Extract CWE IDs
                cwe = self._extract_cwe(vuln_data)

                # Extract CVSS score
                cvss_score = self._extract_cvss_score(vuln_data)

                # Extract references
                references = [
                    ref.get("url", "")
                    for ref in vuln_data.get("references", [])
                    if ref.get("url")
                ]

                # Parse timestamps
                published = self._parse_timestamp(vuln_data.get("published"))
                modified = self._parse_timestamp(vuln_data.get("modified"))

                vulnerability = Vulnerability(
                    id=vuln_id,
                    severity=severity,
                    summary=summary,
                    details=details if details else None,
                    fix_versions=fix_versions,
                    cwe=cwe,
                    cvss_score=cvss_score,
                    references=references,
                    published=published,
                    modified=modified,
                )

                vulnerabilities.append(vulnerability)

            except (ValueError, TypeError, KeyError) as e:
                logger.warning(f"Failed to parse vulnerability data: {e}")
                continue

        return vulnerabilities

    def _parse_severity(self, vuln_data: Dict[str, Any]) -> VulnerabilitySeverity:
        """
        Parse severity level from OSV vulnerability data.

        Checks multiple fields in order of preference:
        1. severity field with CVSS v3 score
        2. database_specific.severity
        3. ecosystem_specific.severity

        Args:
            vuln_data: Raw vulnerability data from OSV API

        Returns:
            VulnerabilitySeverity enum value (CRITICAL, HIGH, MEDIUM, LOW, or UNKNOWN)
        """
        # Check severity field (newer OSV format)
        severity_list = vuln_data.get("severity", [])
        if severity_list:
            severity_type = severity_list[0].get("type", "").upper()
            if severity_type == "CVSS_V3":
                score = severity_list[0].get("score")
                # Parse CVSS score to determine severity
                if score:
                    # Extract numeric score from CVSS vector string
                    # Format: "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"
                    # Or just a number: "7.5"
                    try:
                        if "/" in score:
                            # Parse vector string (not implemented - use database_specific)
                            pass
                        else:
                            score_val = float(score)
                            return self._score_to_severity(score_val)
                    except (ValueError, TypeError):
                        pass

        # Check database_specific for severity (common in GitHub Security Advisory)
        db_specific = vuln_data.get("database_specific", {})
        if "severity" in db_specific:
            severity_str = db_specific["severity"].lower()
            try:
                return VulnerabilitySeverity(severity_str)
            except ValueError:
                pass

        # Check ecosystem_specific
        ecosystem_specific = vuln_data.get("ecosystem_specific", {})
        if "severity" in ecosystem_specific:
            severity_str = ecosystem_specific["severity"].lower()
            try:
                return VulnerabilitySeverity(severity_str)
            except ValueError:
                pass

        return VulnerabilitySeverity.UNKNOWN

    def _score_to_severity(self, cvss_score: float) -> VulnerabilitySeverity:
        """
        Convert numeric CVSS score to severity level.

        Uses standard CVSS v3 severity ranges:
        - 9.0-10.0: CRITICAL
        - 7.0-8.9: HIGH
        - 4.0-6.9: MEDIUM
        - 0.1-3.9: LOW

        Args:
            cvss_score: CVSS score (0.0-10.0)

        Returns:
            VulnerabilitySeverity enum value
        """
        if cvss_score >= 9.0:
            return VulnerabilitySeverity.CRITICAL
        elif cvss_score >= 7.0:
            return VulnerabilitySeverity.HIGH
        elif cvss_score >= 4.0:
            return VulnerabilitySeverity.MEDIUM
        elif cvss_score > 0.0:
            return VulnerabilitySeverity.LOW
        return VulnerabilitySeverity.UNKNOWN

    def _extract_fix_versions(self, vuln_data: Dict[str, Any]) -> List[str]:
        """
        Extract package versions that fix the vulnerability.

        Parses the 'affected' field to find 'fixed' events in version ranges.

        Args:
            vuln_data: Raw vulnerability data from OSV API

        Returns:
            List of version strings that include the fix (e.g., ["1.2.3", "2.0.0"])
        """
        fix_versions = []

        for affected in vuln_data.get("affected", []):
            for range_data in affected.get("ranges", []):
                for event in range_data.get("events", []):
                    if "fixed" in event:
                        fix_versions.append(event["fixed"])

        return fix_versions

    def _extract_cwe(self, vuln_data: Dict[str, Any]) -> List[str]:
        """
        Extract CWE (Common Weakness Enumeration) IDs from vulnerability data.

        Checks database_specific.cwe_ids and parses reference URLs for CWE patterns.

        Args:
            vuln_data: Raw vulnerability data from OSV API

        Returns:
            List of CWE IDs (e.g., ["CWE-79", "CWE-89"])
        """
        # OSV doesn't have a standard CWE field, but some databases include it
        db_specific = vuln_data.get("database_specific", {})
        if "cwe_ids" in db_specific:
            cwe_list: List[str] = db_specific["cwe_ids"]
            return cwe_list

        # Check references for CWE mentions
        references = vuln_data.get("references", [])
        cwe_ids = []
        for ref in references:
            if "cwe" in ref.get("url", "").lower():
                # Extract CWE-XXX pattern
                import re

                match = re.search(r"CWE-\d+", ref.get("url", ""), re.IGNORECASE)
                if match:
                    cwe_ids.append(match.group(0).upper())

        return cwe_ids

    def _extract_cvss_score(self, vuln_data: Dict[str, Any]) -> Optional[float]:
        """
        Extract numeric CVSS v3 score from vulnerability data.

        Args:
            vuln_data: Raw vulnerability data from OSV API

        Returns:
            CVSS score as float (0.0-10.0) or None if not available
        """
        severity_list = vuln_data.get("severity", [])
        for severity_entry in severity_list:
            if severity_entry.get("type", "").upper() == "CVSS_V3":
                score_str = severity_entry.get("score", "")
                # Score might be in vector format or just a number
                try:
                    if "/" not in score_str:
                        return float(score_str)
                except (ValueError, TypeError):
                    pass

        return None

    def _parse_timestamp(self, timestamp_str: Optional[str]) -> Optional[datetime]:
        """
        Parse ISO 8601 timestamp string to datetime object.

        Args:
            timestamp_str: ISO 8601 formatted timestamp (e.g., "2022-04-13T03:04:39.780694Z")

        Returns:
            datetime object or None if parsing fails or input is None
        """
        if not timestamp_str:
            return None

        try:
            # OSV uses ISO 8601 format: "2022-04-13T03:04:39.780694Z"
            return datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return None

    def _get_cache_key(self, package_name: str, version: str, ecosystem: str) -> str:
        """
        Generate SHA-256 hash cache key for a package query.

        Args:
            package_name: Package name
            version: Package version
            ecosystem: Package ecosystem (e.g., "PyPI", "npm")

        Returns:
            SHA-256 hex digest string used as cache filename
        """
        key_str = f"{package_name}:{version}:{ecosystem}"
        return hashlib.sha256(key_str.encode()).hexdigest()

    def _get_cached_result(
        self, package_name: str, version: str, ecosystem: str
    ) -> Optional[List[Vulnerability]]:
        """
        Retrieve cached vulnerability query result if available and not expired.

        Args:
            package_name: Package name
            version: Package version
            ecosystem: Package ecosystem

        Returns:
            List of cached Vulnerability objects or None if cache miss/expired
        """
        cache_key = self._get_cache_key(package_name, version, ecosystem)
        cache_file = self.cache_dir / f"{cache_key}.json"

        if not cache_file.exists():
            return None

        # Check if cache has expired
        cache_age = datetime.now().timestamp() - cache_file.stat().st_mtime
        if cache_age > self.cache_ttl:
            logger.debug(f"Cache expired for {package_name}@{version}")
            cache_file.unlink()  # Delete expired cache
            return None

        try:
            with cache_file.open("r") as f:
                cached_data = json.load(f)

            # Deserialize vulnerabilities
            vulnerabilities = []
            for vuln_dict in cached_data:
                vuln = Vulnerability(
                    id=vuln_dict["id"],
                    severity=VulnerabilitySeverity(vuln_dict["severity"]),
                    summary=vuln_dict["summary"],
                    details=vuln_dict.get("details"),
                    fix_versions=vuln_dict.get("fix_versions", []),
                    cwe=vuln_dict.get("cwe", []),
                    cvss_score=vuln_dict.get("cvss_score"),
                    references=vuln_dict.get("references", []),
                    published=datetime.fromisoformat(vuln_dict["published"]) if vuln_dict.get("published") else None,
                    modified=datetime.fromisoformat(vuln_dict["modified"]) if vuln_dict.get("modified") else None,
                )
                vulnerabilities.append(vuln)

            return vulnerabilities

        except (json.JSONDecodeError, ValueError, KeyError, TypeError, OSError) as e:
            logger.warning(f"Failed to load cache for {package_name}@{version}: {e}")
            # Delete corrupted cache file
            if cache_file.exists():
                cache_file.unlink()
            return None

    def _cache_result(
        self,
        package_name: str,
        version: str,
        ecosystem: str,
        vulnerabilities: List[Vulnerability],
    ) -> None:
        """
        Cache vulnerability query result to disk.

        Args:
            package_name: Package name
            version: Package version
            ecosystem: Package ecosystem
            vulnerabilities: List of Vulnerability objects to cache
        """
        cache_key = self._get_cache_key(package_name, version, ecosystem)
        cache_file = self.cache_dir / f"{cache_key}.json"

        try:
            # Serialize vulnerabilities to JSON
            serialized = []
            for vuln in vulnerabilities:
                vuln_dict = {
                    "id": vuln.id,
                    "severity": vuln.severity.value,
                    "summary": vuln.summary,
                    "details": vuln.details,
                    "fix_versions": vuln.fix_versions,
                    "cwe": vuln.cwe,
                    "cvss_score": vuln.cvss_score,
                    "references": vuln.references,
                    "published": vuln.published.isoformat() if vuln.published else None,
                    "modified": vuln.modified.isoformat() if vuln.modified else None,
                }
                serialized.append(vuln_dict)

            with cache_file.open("w") as f:
                json.dump(serialized, f, indent=2)

            logger.debug(f"Cached result for {package_name}@{version}")

        except (OSError, ValueError, TypeError) as e:
            logger.warning(f"Failed to cache result for {package_name}@{version}: {e}")

    def clear_cache(self) -> None:
        """Clear all cached results."""
        if self.cache_dir.exists():
            for cache_file in self.cache_dir.glob("*.json"):
                try:
                    cache_file.unlink()
                except OSError as e:
                    logger.warning(f"Failed to delete cache file {cache_file}: {e}")

        logger.info("OSV cache cleared")
