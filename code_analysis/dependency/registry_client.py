"""
Package Registry API client for version checking.

This module provides a client for querying package registries to check
if dependencies have newer versions available.

Supported Registries:
- PyPI (Python packages): https://pypi.org
- npm (JavaScript/Node.js packages): https://registry.npmjs.org
- RubyGems (Ruby gems): https://rubygems.org

Features:
    - Query latest versions from package registries
    - Query release dates for dependency age tracking
    - 24-hour caching to minimize API calls
    - Semantic version comparison
    - Comprehensive error handling

Example:
    >>> client = PackageRegistryClient()
    >>> latest = client.query_latest_version("flask", "PyPI")
    >>> print(f"Latest version: {latest}")
    Latest version: 3.0.0
"""

import hashlib
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import requests
from packaging.version import InvalidVersion, Version, parse

from code_analysis.dependency.models import PackageEcosystem

logger = logging.getLogger(__name__)


class PackageRegistryClient:
    """
    Client for querying package registries for version information.

    Provides methods to query the latest version and release dates
    for packages across PyPI, npm, and RubyGems with caching support.

    Attributes:
        cache_dir: Directory for caching API responses
        cache_ttl: Cache time-to-live in seconds (default: 24 hours)
        timeout: Request timeout in seconds

    Example:
        >>> client = PackageRegistryClient()
        >>> latest = client.query_latest_version("requests", "PyPI")
        >>> print(f"Latest requests version: {latest}")
        Latest requests version: 2.31.0
    """

    # Registry API endpoints
    PYPI_URL = "https://pypi.org/pypi/{package}/json"
    NPM_URL = "https://registry.npmjs.org/{package}"
    RUBYGEMS_URL = "https://rubygems.org/api/v1/gems/{gem}.json"
    RUBYGEMS_VERSIONS_URL = "https://rubygems.org/api/v1/versions/{gem}.json"

    def __init__(
        self,
        cache_dir: Optional[str] = None,
        cache_ttl: int = 86400,  # 24 hours in seconds
        timeout: int = 30,
    ):
        """
        Initialize Package Registry client.

        Args:
            cache_dir: Directory for caching responses (default: .registry_cache)
            cache_ttl: Cache TTL in seconds (default: 24 hours)
            timeout: Request timeout in seconds (default: 30)
        """
        self.cache_dir = Path(cache_dir or ".registry_cache")
        self.cache_ttl = cache_ttl
        self.timeout = timeout

        # Create cache directory if it doesn't exist
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def query_latest_version(
        self, package_name: str, ecosystem: str
    ) -> Optional[str]:
        """
        Query the latest version of a package from its registry.

        Args:
            package_name: Package name (e.g., "flask", "react", "rails")
            ecosystem: Package ecosystem (e.g., "PyPI", "npm", "RubyGems")

        Returns:
            Latest version string or None if query failed

        Example:
            >>> client = PackageRegistryClient()
            >>> latest = client.query_latest_version("express", "npm")
            >>> print(latest)
            4.18.2
        """
        # Check cache first
        cache_key = f"version_{package_name}_{ecosystem}"
        cached_result = self._get_cached_result(cache_key)
        if cached_result is not None:
            logger.debug(f"Cache hit for {package_name} ({ecosystem})")
            return cached_result.get("version")

        # Query appropriate registry based on ecosystem
        try:
            ecosystem_enum = PackageEcosystem(ecosystem)
        except ValueError:
            logger.warning(f"Unsupported ecosystem: {ecosystem}")
            return None

        if ecosystem_enum == PackageEcosystem.PYPI:
            version = self._query_pypi_version(package_name)
        elif ecosystem_enum == PackageEcosystem.NPM:
            version = self._query_npm_version(package_name)
        elif ecosystem_enum == PackageEcosystem.RUBYGEMS:
            version = self._query_rubygems_version(package_name)
        else:
            logger.warning(f"Version querying not implemented for {ecosystem}")
            return None

        # Cache the result
        if version:
            self._cache_result(cache_key, {"version": version})

        return version

    def query_release_date(
        self, package_name: str, version: str, ecosystem: str
    ) -> Optional[datetime]:
        """
        Query the release date of a specific package version.

        Args:
            package_name: Package name
            version: Specific version to query
            ecosystem: Package ecosystem

        Returns:
            Release date as datetime or None if not found

        Example:
            >>> client = PackageRegistryClient()
            >>> date = client.query_release_date("flask", "2.0.0", "PyPI")
            >>> print(date.strftime("%Y-%m-%d"))
            2021-05-11
        """
        # Check cache first
        cache_key = f"date_{package_name}_{version}_{ecosystem}"
        cached_result = self._get_cached_result(cache_key)
        if cached_result is not None:
            # Parse cached date string back to datetime
            date_str = cached_result.get("release_date")
            if date_str:
                return datetime.fromisoformat(date_str)
            return None

        # Query appropriate registry
        try:
            ecosystem_enum = PackageEcosystem(ecosystem)
        except ValueError:
            return None

        if ecosystem_enum == PackageEcosystem.PYPI:
            release_date = self._query_pypi_release_date(package_name, version)
        elif ecosystem_enum == PackageEcosystem.NPM:
            release_date = self._query_npm_release_date(package_name, version)
        elif ecosystem_enum == PackageEcosystem.RUBYGEMS:
            release_date = self._query_rubygems_release_date(package_name, version)
        else:
            return None

        # Cache the result
        if release_date:
            self._cache_result(
                cache_key, {"release_date": release_date.isoformat()}
            )

        return release_date

    def is_version_outdated(
        self, current_version: str, latest_version: str
    ) -> bool:
        """
        Compare two versions to determine if current is outdated.

        Uses semantic versioning comparison via the packaging library.

        Args:
            current_version: Current installed version
            latest_version: Latest available version

        Returns:
            True if current version is older than latest

        Example:
            >>> client = PackageRegistryClient()
            >>> client.is_version_outdated("1.0.0", "2.0.0")
            True
            >>> client.is_version_outdated("2.0.0", "2.0.0")
            False
        """
        try:
            current = parse(current_version)
            latest = parse(latest_version)
            return current < latest
        except InvalidVersion as e:
            logger.warning(
                f"Invalid version comparison: {current_version} vs {latest_version}: {e}"
            )
            # Fall back to string comparison
            return current_version != latest_version

    # Private methods for querying specific registries

    def _query_pypi_version(self, package_name: str) -> Optional[str]:
        """Query PyPI for latest package version."""
        url = self.PYPI_URL.format(package=package_name)
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            return data.get("info", {}).get("version")
        except (requests.RequestException, ValueError, KeyError) as e:
            logger.warning(f"Failed to query PyPI for {package_name}: {e}")
            return None

    def _query_npm_version(self, package_name: str) -> Optional[str]:
        """Query npm registry for latest package version."""
        url = self.NPM_URL.format(package=package_name)
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            # Latest version is in dist-tags.latest
            return data.get("dist-tags", {}).get("latest")
        except requests.HTTPError as e:
            # 404 errors are expected for private/scoped packages not on public npm
            if e.response.status_code == 404:
                logger.debug(f"Package not found in npm registry (likely private): {package_name}")
            else:
                logger.warning(f"Failed to query npm for {package_name}: {e}")
            return None
        except (requests.RequestException, ValueError, KeyError) as e:
            logger.warning(f"Failed to query npm for {package_name}: {e}")
            return None

    def _query_rubygems_version(self, gem_name: str) -> Optional[str]:
        """Query RubyGems for latest gem version."""
        url = self.RUBYGEMS_URL.format(gem=gem_name)
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            return data.get("version")
        except (requests.RequestException, ValueError, KeyError) as e:
            logger.warning(f"Failed to query RubyGems for {gem_name}: {e}")
            return None

    def _query_pypi_release_date(
        self, package_name: str, version: str
    ) -> Optional[datetime]:
        """Query PyPI for package version release date."""
        url = self.PYPI_URL.format(package=package_name)
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

            # Release info is in releases dict
            releases = data.get("releases", {})
            version_info = releases.get(version, [])

            if version_info and len(version_info) > 0:
                # Get upload_time from first file in the release
                upload_time_str = version_info[0].get("upload_time_iso_8601")
                if upload_time_str:
                    # Parse ISO 8601 datetime
                    return datetime.fromisoformat(upload_time_str.replace("Z", "+00:00"))

            return None
        except (requests.RequestException, ValueError, KeyError) as e:
            logger.warning(
                f"Failed to query PyPI release date for {package_name}@{version}: {e}"
            )
            return None

    def _query_npm_release_date(
        self, package_name: str, version: str
    ) -> Optional[datetime]:
        """Query npm registry for package version release date."""
        url = self.NPM_URL.format(package=package_name)
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

            # Time info is in time dict
            time_dict = data.get("time", {})
            time_str = time_dict.get(version)

            if time_str:
                # Parse ISO 8601 datetime
                return datetime.fromisoformat(time_str.replace("Z", "+00:00"))

            return None
        except (requests.RequestException, ValueError, KeyError) as e:
            logger.warning(
                f"Failed to query npm release date for {package_name}@{version}: {e}"
            )
            return None

    def _query_rubygems_release_date(
        self, gem_name: str, version: str
    ) -> Optional[datetime]:
        """Query RubyGems for gem version release date."""
        url = self.RUBYGEMS_VERSIONS_URL.format(gem=gem_name)
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

            # versions is a list of version objects
            for version_obj in data:
                if version_obj.get("number") == version:
                    created_at = version_obj.get("created_at")
                    if created_at:
                        # Parse ISO 8601 datetime
                        return datetime.fromisoformat(created_at.replace("Z", "+00:00"))

            return None
        except (requests.RequestException, ValueError, KeyError) as e:
            logger.warning(
                f"Failed to query RubyGems release date for {gem_name}@{version}: {e}"
            )
            return None

    # Cache methods (similar to OSV client)

    def _get_cache_path(self, cache_key: str) -> Path:
        """Generate cache file path for a given key."""
        # Use hash to avoid filesystem issues with special characters
        key_hash = hashlib.md5(cache_key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.json"

    def _get_cached_result(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached result if valid."""
        cache_path = self._get_cache_path(cache_key)

        if not cache_path.exists():
            return None

        try:
            # Check if cache is still valid
            cache_age = datetime.now().timestamp() - cache_path.stat().st_mtime
            if cache_age > self.cache_ttl:
                logger.debug(f"Cache expired for {cache_key}")
                cache_path.unlink()  # Delete expired cache
                return None

            # Load cached data
            with open(cache_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data

        except (OSError, ValueError, TypeError) as e:
            logger.warning(f"Failed to read cache for {cache_key}: {e}")
            return None

    def _cache_result(self, cache_key: str, data: Dict[str, Any]) -> None:
        """Cache result to disk."""
        cache_path = self._get_cache_path(cache_key)

        try:
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(data, f)
            logger.debug(f"Cached result for {cache_key}")
        except OSError as e:
            logger.warning(f"Failed to cache result for {cache_key}: {e}")
