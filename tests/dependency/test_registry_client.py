"""
Tests for PackageRegistryClient.

This module tests package registry API client for querying latest versions
and release dates across multiple package ecosystems:
- PyPI (Python packages): https://pypi.org
- npm (JavaScript/Node.js packages): https://registry.npmjs.org
- RubyGems (Ruby gems): https://rubygems.org

Test structure follows the comprehensive pattern with unit tests (mocked API calls)
and integration tests (real API calls marked as slow).
"""

import json
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import requests
from packaging.version import InvalidVersion

from code_analysis.dependency.models import PackageEcosystem
from code_analysis.dependency.registry_client import PackageRegistryClient


class TestPackageRegistryClient:
    """Comprehensive test suite for PackageRegistryClient."""

    def setup_method(self):
        """Set up test fixtures."""
        self.cache_dir = tempfile.mkdtemp()
        self.client = PackageRegistryClient(
            cache_dir=self.cache_dir, cache_ttl=3600, timeout=30
        )

    # ========================================================================
    # 1. Initialization Tests (2 tests)
    # ========================================================================

    def test_client_initialization(self):
        """Test client initialization with default parameters."""
        client = PackageRegistryClient()

        assert client.cache_dir.exists()
        assert client.cache_ttl == 86400  # 24 hours default
        assert client.timeout == 30

    def test_client_initialization_custom_params(self):
        """Test client initialization with custom parameters."""
        cache_dir = tempfile.mkdtemp()
        client = PackageRegistryClient(
            cache_dir=cache_dir, cache_ttl=7200, timeout=60
        )

        assert client.cache_dir == Path(cache_dir)
        assert client.cache_ttl == 7200
        assert client.timeout == 60

    # ========================================================================
    # 2. PyPI Version Query Tests (6 tests)
    # ========================================================================

    @patch("requests.get")
    def test_query_pypi_latest_version(self, mock_get):
        """Test querying latest version from PyPI."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "info": {"version": "3.0.0"}
        }
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("flask", "PyPI")

        assert version == "3.0.0"
        mock_get.assert_called_once()
        assert "pypi.org/pypi/flask" in mock_get.call_args[0][0]

    @patch("requests.get")
    def test_query_pypi_version_caching(self, mock_get):
        """Test that PyPI queries are cached."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"info": {"version": "2.0.0"}}
        mock_get.return_value = mock_response

        # First call - should hit API
        version1 = self.client.query_latest_version("requests", "PyPI")
        assert version1 == "2.0.0"
        assert mock_get.call_count == 1

        # Second call - should use cache
        version2 = self.client.query_latest_version("requests", "PyPI")
        assert version2 == "2.0.0"
        assert mock_get.call_count == 1  # No additional API call

    @patch("requests.get")
    def test_query_pypi_package_not_found(self, mock_get):
        """Test handling of non-existent PyPI package."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("nonexistent-package", "PyPI")

        assert version is None

    @patch("requests.get")
    def test_query_pypi_network_error(self, mock_get):
        """Test handling of network errors for PyPI."""
        mock_get.side_effect = requests.exceptions.RequestException("Network error")

        version = self.client.query_latest_version("flask", "PyPI")

        assert version is None

    @patch("requests.get")
    def test_query_pypi_invalid_json_response(self, mock_get):
        """Test handling of invalid JSON response from PyPI."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("flask", "PyPI")

        assert version is None

    @patch("requests.get")
    def test_query_pypi_missing_version_field(self, mock_get):
        """Test handling of missing version field in PyPI response."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"info": {}}  # Missing 'version'
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("flask", "PyPI")

        assert version is None

    # ========================================================================
    # 3. npm Version Query Tests (6 tests)
    # ========================================================================

    @patch("requests.get")
    def test_query_npm_latest_version(self, mock_get):
        """Test querying latest version from npm registry."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "dist-tags": {"latest": "4.18.2"}
        }
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("express", "npm")

        assert version == "4.18.2"
        assert "registry.npmjs.org/express" in mock_get.call_args[0][0]

    @patch("requests.get")
    def test_query_npm_version_caching(self, mock_get):
        """Test that npm queries are cached."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"dist-tags": {"latest": "18.2.0"}}
        mock_get.return_value = mock_response

        # First call - should hit API
        version1 = self.client.query_latest_version("react", "npm")
        assert version1 == "18.2.0"
        assert mock_get.call_count == 1

        # Second call - should use cache
        version2 = self.client.query_latest_version("react", "npm")
        assert version2 == "18.2.0"
        assert mock_get.call_count == 1

    @patch("requests.get")
    def test_query_npm_package_not_found(self, mock_get):
        """Test handling of non-existent npm package."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("nonexistent-npm-pkg", "npm")

        assert version is None

    @patch("requests.get")
    def test_query_npm_network_error(self, mock_get):
        """Test handling of network errors for npm."""
        mock_get.side_effect = requests.exceptions.RequestException("Network error")

        version = self.client.query_latest_version("express", "npm")

        assert version is None

    @patch("requests.get")
    def test_query_npm_invalid_json_response(self, mock_get):
        """Test handling of invalid JSON response from npm."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("express", "npm")

        assert version is None

    @patch("requests.get")
    def test_query_npm_missing_dist_tags(self, mock_get):
        """Test handling of missing dist-tags in npm response."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}  # Missing 'dist-tags'
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("express", "npm")

        assert version is None

    # ========================================================================
    # 4. RubyGems Version Query Tests (6 tests)
    # ========================================================================

    @patch("requests.get")
    def test_query_rubygems_latest_version(self, mock_get):
        """Test querying latest version from RubyGems."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"version": "7.0.8"}
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("rails", "RubyGems")

        assert version == "7.0.8"
        assert "rubygems.org/api/v1/gems/rails" in mock_get.call_args[0][0]

    @patch("requests.get")
    def test_query_rubygems_version_caching(self, mock_get):
        """Test that RubyGems queries are cached."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"version": "3.1.0"}
        mock_get.return_value = mock_response

        # First call - should hit API
        version1 = self.client.query_latest_version("rspec", "RubyGems")
        assert version1 == "3.1.0"
        assert mock_get.call_count == 1

        # Second call - should use cache
        version2 = self.client.query_latest_version("rspec", "RubyGems")
        assert version2 == "3.1.0"
        assert mock_get.call_count == 1

    @patch("requests.get")
    def test_query_rubygems_gem_not_found(self, mock_get):
        """Test handling of non-existent RubyGems gem."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("nonexistent-gem", "RubyGems")

        assert version is None

    @patch("requests.get")
    def test_query_rubygems_network_error(self, mock_get):
        """Test handling of network errors for RubyGems."""
        mock_get.side_effect = requests.exceptions.RequestException("Network error")

        version = self.client.query_latest_version("rails", "RubyGems")

        assert version is None

    @patch("requests.get")
    def test_query_rubygems_invalid_json_response(self, mock_get):
        """Test handling of invalid JSON response from RubyGems."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("rails", "RubyGems")

        assert version is None

    @patch("requests.get")
    def test_query_rubygems_missing_version_field(self, mock_get):
        """Test handling of missing version field in RubyGems response."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}  # Missing 'version'
        mock_get.return_value = mock_response

        version = self.client.query_latest_version("rails", "RubyGems")

        assert version is None

    # ========================================================================
    # 5. Unsupported Ecosystem Tests (2 tests)
    # ========================================================================

    def test_query_unsupported_ecosystem(self):
        """Test querying an unsupported ecosystem."""
        version = self.client.query_latest_version("package", "Maven")

        assert version is None

    def test_query_invalid_ecosystem_string(self):
        """Test querying with invalid ecosystem string."""
        version = self.client.query_latest_version("package", "invalid_ecosystem")

        assert version is None

    # ========================================================================
    # 6. Release Date Query Tests (15 tests)
    # ========================================================================

    @patch("requests.get")
    def test_query_pypi_release_date(self, mock_get):
        """Test querying release date from PyPI."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "releases": {
                "2.0.0": [
                    {"upload_time_iso_8601": "2021-05-11T12:00:00Z"}
                ]
            }
        }
        mock_get.return_value = mock_response

        release_date = self.client.query_release_date("flask", "2.0.0", "PyPI")

        assert release_date is not None
        assert isinstance(release_date, datetime)
        assert release_date.year == 2021
        assert release_date.month == 5
        assert release_date.day == 11

    @patch("requests.get")
    def test_query_pypi_release_date_not_found(self, mock_get):
        """Test querying release date for non-existent version."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "releases": {}  # Version not in releases
        }
        mock_get.return_value = mock_response

        release_date = self.client.query_release_date("flask", "999.0.0", "PyPI")

        assert release_date is None

    @patch("requests.get")
    def test_query_pypi_release_date_empty_files(self, mock_get):
        """Test handling of version with no release files."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "releases": {
                "1.0.0": []  # Empty release files list
            }
        }
        mock_get.return_value = mock_response

        release_date = self.client.query_release_date("package", "1.0.0", "PyPI")

        assert release_date is None

    @patch("requests.get")
    def test_query_pypi_release_date_caching(self, mock_get):
        """Test that PyPI release date queries are cached."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "releases": {
                "2.28.1": [
                    {"upload_time_iso_8601": "2022-06-29T10:00:00Z"}
                ]
            }
        }
        mock_get.return_value = mock_response

        # First call
        date1 = self.client.query_release_date("requests", "2.28.1", "PyPI")
        assert date1 is not None
        assert mock_get.call_count == 1

        # Second call - should use cache
        date2 = self.client.query_release_date("requests", "2.28.1", "PyPI")
        assert date2 is not None
        assert date1 == date2
        assert mock_get.call_count == 1

    @patch("requests.get")
    def test_query_npm_release_date(self, mock_get):
        """Test querying release date from npm."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "time": {
                "4.18.0": "2022-04-25T14:30:00.000Z"
            }
        }
        mock_get.return_value = mock_response

        release_date = self.client.query_release_date("express", "4.18.0", "npm")

        assert release_date is not None
        assert release_date.year == 2022
        assert release_date.month == 4
        assert release_date.day == 25

    @patch("requests.get")
    def test_query_npm_release_date_not_found(self, mock_get):
        """Test querying npm release date for non-existent version."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "time": {}  # No time info for this version
        }
        mock_get.return_value = mock_response

        release_date = self.client.query_release_date("express", "999.0.0", "npm")

        assert release_date is None

    @patch("requests.get")
    def test_query_npm_release_date_caching(self, mock_get):
        """Test that npm release date queries are cached."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "time": {
                "18.2.0": "2022-06-14T15:00:00.000Z"
            }
        }
        mock_get.return_value = mock_response

        # First call
        date1 = self.client.query_release_date("react", "18.2.0", "npm")
        assert date1 is not None
        assert mock_get.call_count == 1

        # Second call - should use cache
        date2 = self.client.query_release_date("react", "18.2.0", "npm")
        assert date2 is not None
        assert date1 == date2
        assert mock_get.call_count == 1

    @patch("requests.get")
    def test_query_rubygems_release_date(self, mock_get):
        """Test querying release date from RubyGems."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "number": "7.0.8",
                "created_at": "2023-09-09T12:00:00.000Z"
            }
        ]
        mock_get.return_value = mock_response

        release_date = self.client.query_release_date("rails", "7.0.8", "RubyGems")

        assert release_date is not None
        assert release_date.year == 2023
        assert release_date.month == 9
        assert release_date.day == 9

    @patch("requests.get")
    def test_query_rubygems_release_date_not_found(self, mock_get):
        """Test querying RubyGems release date for non-existent version."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"number": "7.0.7", "created_at": "2023-08-01T12:00:00.000Z"}
        ]
        mock_get.return_value = mock_response

        release_date = self.client.query_release_date("rails", "999.0.0", "RubyGems")

        assert release_date is None

    @patch("requests.get")
    def test_query_rubygems_release_date_caching(self, mock_get):
        """Test that RubyGems release date queries are cached."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "number": "3.12.0",
                "created_at": "2022-12-07T10:00:00.000Z"
            }
        ]
        mock_get.return_value = mock_response

        # First call
        date1 = self.client.query_release_date("rspec", "3.12.0", "RubyGems")
        assert date1 is not None
        assert mock_get.call_count == 1

        # Second call - should use cache
        date2 = self.client.query_release_date("rspec", "3.12.0", "RubyGems")
        assert date2 is not None
        assert date1 == date2
        assert mock_get.call_count == 1

    def test_query_release_date_unsupported_ecosystem(self):
        """Test querying release date for unsupported ecosystem."""
        release_date = self.client.query_release_date("package", "1.0.0", "Maven")

        assert release_date is None

    @patch("requests.get")
    def test_query_release_date_network_error(self, mock_get):
        """Test handling of network errors for release date queries."""
        mock_get.side_effect = requests.exceptions.RequestException("Network error")

        release_date = self.client.query_release_date("flask", "2.0.0", "PyPI")

        assert release_date is None

    @patch("requests.get")
    def test_query_release_date_invalid_date_format(self, mock_get):
        """Test handling of invalid date format in response."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "releases": {
                "1.0.0": [
                    {"upload_time_iso_8601": "invalid-date"}
                ]
            }
        }
        mock_get.return_value = mock_response

        release_date = self.client.query_release_date("package", "1.0.0", "PyPI")

        assert release_date is None

    @patch("requests.get")
    def test_query_release_date_cached_retrieval(self, mock_get):
        """Test retrieving cached release date from disk."""
        # Manually cache a result
        cache_key = "date_flask_2.0.0_PyPI"
        test_date = "2021-05-11T12:00:00+00:00"
        self.client._cache_result(cache_key, {"release_date": test_date})

        # Query should use cache
        release_date = self.client.query_release_date("flask", "2.0.0", "PyPI")

        assert release_date is not None
        assert release_date.year == 2021
        assert mock_get.call_count == 0  # No API call

    @patch("requests.get")
    def test_query_release_date_cache_miss_then_hit(self, mock_get):
        """Test cache miss followed by cache hit."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "releases": {
                "1.5.0": [
                    {"upload_time_iso_8601": "2020-01-15T08:00:00Z"}
                ]
            }
        }
        mock_get.return_value = mock_response

        # First query - cache miss
        date1 = self.client.query_release_date("django", "1.5.0", "PyPI")
        assert date1 is not None
        assert mock_get.call_count == 1

        # Second query - cache hit
        date2 = self.client.query_release_date("django", "1.5.0", "PyPI")
        assert date2 == date1
        assert mock_get.call_count == 1

    # ========================================================================
    # 7. Version Comparison Tests (8 tests)
    # ========================================================================

    def test_is_version_outdated_simple_case(self):
        """Test version comparison for simple semantic versions."""
        assert self.client.is_version_outdated("1.0.0", "2.0.0") is True
        assert self.client.is_version_outdated("2.0.0", "1.0.0") is False
        assert self.client.is_version_outdated("1.0.0", "1.0.0") is False

    def test_is_version_outdated_patch_versions(self):
        """Test version comparison for patch versions."""
        assert self.client.is_version_outdated("1.0.0", "1.0.1") is True
        assert self.client.is_version_outdated("1.0.1", "1.0.0") is False

    def test_is_version_outdated_minor_versions(self):
        """Test version comparison for minor versions."""
        assert self.client.is_version_outdated("1.0.0", "1.1.0") is True
        assert self.client.is_version_outdated("1.1.0", "1.0.0") is False

    def test_is_version_outdated_major_versions(self):
        """Test version comparison for major versions."""
        assert self.client.is_version_outdated("1.9.9", "2.0.0") is True
        assert self.client.is_version_outdated("2.0.0", "1.9.9") is False

    def test_is_version_outdated_complex_versions(self):
        """Test version comparison for complex version strings."""
        assert self.client.is_version_outdated("1.0.0a1", "1.0.0") is True
        assert self.client.is_version_outdated("1.0.0rc1", "1.0.0") is True
        assert self.client.is_version_outdated("1.0.0", "1.0.1rc1") is True

    def test_is_version_outdated_pre_release_versions(self):
        """Test version comparison for pre-release versions."""
        assert self.client.is_version_outdated("1.0.0a1", "1.0.0b1") is True
        assert self.client.is_version_outdated("1.0.0b1", "1.0.0rc1") is True
        assert self.client.is_version_outdated("1.0.0rc1", "1.0.0") is True

    def test_is_version_outdated_invalid_versions(self):
        """Test version comparison with invalid version strings."""
        # Should fall back to string comparison
        result = self.client.is_version_outdated("invalid", "1.0.0")
        assert result is True  # String comparison: "invalid" != "1.0.0"

    def test_is_version_outdated_equal_invalid_versions(self):
        """Test version comparison with equal invalid version strings."""
        result = self.client.is_version_outdated("invalid", "invalid")
        assert result is False  # String comparison: "invalid" == "invalid"

    # ========================================================================
    # 8. Caching Tests (8 tests)
    # ========================================================================

    def test_cache_directory_creation(self):
        """Test that cache directory is created on initialization."""
        cache_dir = tempfile.mkdtemp()
        cache_path = Path(cache_dir) / "test_cache"

        # Directory should not exist yet
        assert not cache_path.exists()

        # Initialize client
        client = PackageRegistryClient(cache_dir=str(cache_path))

        # Directory should now exist
        assert cache_path.exists()

    def test_cache_result_writes_to_disk(self):
        """Test that caching writes result to disk."""
        cache_key = "test_package"
        data = {"version": "1.0.0"}

        # Cache the result
        self.client._cache_result(cache_key, data)

        # Verify file was created
        cache_files = list(Path(self.cache_dir).glob("*.json"))
        assert len(cache_files) == 1

        # Verify content
        with open(cache_files[0], "r") as f:
            cached_data = json.load(f)
            assert cached_data == data

    def test_cache_retrieval_from_disk(self):
        """Test retrieving cached result from disk."""
        cache_key = "test_retrieval"
        original_data = {"version": "2.0.0"}

        # Cache the result
        self.client._cache_result(cache_key, original_data)

        # Retrieve from cache
        retrieved_data = self.client._get_cached_result(cache_key)

        assert retrieved_data == original_data

    def test_cache_miss_returns_none(self):
        """Test that cache miss returns None."""
        result = self.client._get_cached_result("nonexistent_key")

        assert result is None

    @pytest.mark.slow
    def test_cache_expiration(self):
        """Test that expired cache entries return None."""
        import time

        # Create client with short TTL
        client = PackageRegistryClient(cache_dir=self.cache_dir, cache_ttl=1)

        cache_key = "expire_test"
        data = {"version": "1.0.0"}

        # Cache the result
        client._cache_result(cache_key, data)

        # Immediately retrieve - should work
        result1 = client._get_cached_result(cache_key)
        assert result1 == data

        # Wait for cache to expire
        time.sleep(2)

        # Should return None (expired)
        result2 = client._get_cached_result(cache_key)
        assert result2 is None

    def test_cache_handles_corrupt_files(self):
        """Test handling of corrupt cache files."""
        cache_key = "corrupt_test"
        cache_path = self.client._get_cache_path(cache_key)

        # Write corrupt JSON to cache file
        with open(cache_path, "w") as f:
            f.write("{invalid json")

        # Should return None, not raise
        result = self.client._get_cached_result(cache_key)

        assert result is None

    def test_cache_handles_permission_errors(self):
        """Test graceful handling of permission errors during caching."""
        import os

        cache_key = "permission_test"
        data = {"version": "1.0.0"}

        # Make cache directory read-only (if on Unix-like system)
        try:
            os.chmod(self.cache_dir, 0o444)

            # Should not raise, just log warning
            self.client._cache_result(cache_key, data)

            # Restore permissions
            os.chmod(self.cache_dir, 0o755)
        except (OSError, PermissionError):
            # Skip test on systems where chmod doesn't work as expected
            pytest.skip("Cannot modify directory permissions on this system")

    def test_cache_key_generation(self):
        """Test that cache keys are generated consistently."""
        key1 = self.client._get_cache_path("test_key")
        key2 = self.client._get_cache_path("test_key")

        assert key1 == key2
        assert key1.suffix == ".json"

    # ========================================================================
    # 9. Integration Tests with Real APIs (5 tests) - marked as slow
    # ========================================================================

    @pytest.mark.slow
    @pytest.mark.integration
    def test_real_pypi_query_flask(self):
        """Test real PyPI API query for Flask."""
        client = PackageRegistryClient(cache_dir=tempfile.mkdtemp())

        version = client.query_latest_version("flask", "PyPI")

        # Flask should always have a version
        assert version is not None
        assert len(version) > 0
        # Should be semantic version format
        assert "." in version

    @pytest.mark.slow
    @pytest.mark.integration
    def test_real_npm_query_express(self):
        """Test real npm registry query for Express."""
        client = PackageRegistryClient(cache_dir=tempfile.mkdtemp())

        version = client.query_latest_version("express", "npm")

        # Express should always have a version
        assert version is not None
        assert len(version) > 0
        assert "." in version

    @pytest.mark.slow
    @pytest.mark.integration
    def test_real_rubygems_query_rails(self):
        """Test real RubyGems API query for Rails."""
        client = PackageRegistryClient(cache_dir=tempfile.mkdtemp())

        version = client.query_latest_version("rails", "RubyGems")

        # Rails should always have a version
        assert version is not None
        assert len(version) > 0
        assert "." in version

    @pytest.mark.slow
    @pytest.mark.integration
    def test_real_pypi_release_date_query(self):
        """Test real PyPI release date query."""
        client = PackageRegistryClient(cache_dir=tempfile.mkdtemp())

        # Query a known stable version
        release_date = client.query_release_date("requests", "2.28.0", "PyPI")

        assert release_date is not None
        assert isinstance(release_date, datetime)
        # Should be a reasonable date (after 2010, before 2030)
        assert 2010 < release_date.year < 2030

    @pytest.mark.slow
    @pytest.mark.integration
    def test_real_npm_release_date_query(self):
        """Test real npm release date query."""
        client = PackageRegistryClient(cache_dir=tempfile.mkdtemp())

        # Query a known stable version
        release_date = client.query_release_date("lodash", "4.17.21", "npm")

        assert release_date is not None
        assert isinstance(release_date, datetime)
        assert 2010 < release_date.year < 2030
