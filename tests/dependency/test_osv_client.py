"""
Tests for OSVClient.

This module tests the OSV API client with comprehensive coverage of:
- Cache hit/miss scenarios
- Cache expiration and corruption handling
- HTTP retry logic and error handling
- Batch query operations
- Vulnerability parsing from various OSV response formats
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import pytest
import requests

from code_analysis.dependency.models import (
    Dependency,
    PackageEcosystem,
    Vulnerability,
    VulnerabilitySeverity,
)
from code_analysis.dependency.osv_client import OSVClient


class TestOSVClient:
    """Test suite for OSVClient."""

    def setup_method(self):
        """Set up test fixtures."""
        self.client = None  # Will be created in tests with tmp_path

    # ========== Cache Tests ==========

    def test_cache_hit_returns_cached_result(self, tmp_path):
        """Test that cached results are returned without making API calls."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=3600)

        # Create a cache entry
        vuln = Vulnerability(
            id="GHSA-test-1234",
            severity=VulnerabilitySeverity.HIGH,
            summary="Test vulnerability",
            fix_versions=["1.0.0"],
        )
        client._cache_result("flask", "0.5", "PyPI", [vuln])

        # Query should hit cache
        with patch("requests.post") as mock_post:
            result = client.query_vulnerability("flask", "0.5", "PyPI")

            # Should not call API
            mock_post.assert_not_called()

            # Should return cached result
            assert len(result) == 1
            assert result[0].id == "GHSA-test-1234"
            assert result[0].severity == VulnerabilitySeverity.HIGH

    def test_cache_miss_makes_api_call(self, tmp_path):
        """Test that cache miss triggers API call."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=3600)

        # Mock successful API response
        mock_response = Mock()
        mock_response.json.return_value = {"vulns": []}
        mock_response.raise_for_status = Mock()

        with patch("requests.post", return_value=mock_response):
            result = client.query_vulnerability("flask", "0.5", "PyPI")

            assert result == []

    def test_cache_expiration_deletes_old_cache(self, tmp_path):
        """Test that expired cache entries are deleted."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=1)  # 1 second TTL

        # Create a cache entry
        vuln = Vulnerability(
            id="GHSA-old-1234",
            severity=VulnerabilitySeverity.MEDIUM,
            summary="Old vulnerability",
        )
        client._cache_result("flask", "0.5", "PyPI", [vuln])

        # Verify cache file exists
        cache_key = client._get_cache_key("flask", "0.5", "PyPI")
        cache_file = tmp_path / f"{cache_key}.json"
        assert cache_file.exists()

        # Wait for cache to expire
        time.sleep(1.1)

        # Mock API response - will create new cache file
        mock_response = Mock()
        mock_response.json.return_value = {"vulns": []}
        mock_response.raise_for_status = Mock()

        with patch("requests.post", return_value=mock_response):
            result = client.query_vulnerability("flask", "0.5", "PyPI")

            # Should make API call (cache expired)
            assert result == []

            # Cache file should have been deleted due to expiration, then recreated with new result
            # The important thing is that API was called (not from cache)
            assert cache_file.exists()  # New cache created from API response

    def test_cache_corruption_handling(self, tmp_path):
        """Test that corrupted cache files are handled gracefully."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=3600)

        # Create corrupted cache file
        cache_key = client._get_cache_key("flask", "0.5", "PyPI")
        cache_file = tmp_path / f"{cache_key}.json"
        cache_file.write_text("invalid json{{{")

        # Verify corrupted file exists
        assert cache_file.exists()

        # Mock API response
        mock_response = Mock()
        mock_response.json.return_value = {"vulns": []}
        mock_response.raise_for_status = Mock()

        with patch("requests.post", return_value=mock_response):
            result = client.query_vulnerability("flask", "0.5", "PyPI")

            # Should make API call (cache corrupted)
            assert result == []

            # Corrupted cache should be deleted and replaced with new cache
            assert cache_file.exists()  # New cache created from API response

    def test_clear_cache_removes_all_files(self, tmp_path):
        """Test that clear_cache removes all cached files."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=3600)

        # Create multiple cache entries
        vuln1 = Vulnerability(id="GHSA-1", severity=VulnerabilitySeverity.LOW, summary="Test 1")
        vuln2 = Vulnerability(id="GHSA-2", severity=VulnerabilitySeverity.MEDIUM, summary="Test 2")

        client._cache_result("flask", "0.5", "PyPI", [vuln1])
        client._cache_result("django", "2.0", "PyPI", [vuln2])

        # Verify cache files exist
        assert len(list(tmp_path.glob("*.json"))) == 2

        # Clear cache
        client.clear_cache()

        # Verify all cache files deleted
        assert len(list(tmp_path.glob("*.json"))) == 0

    def test_clear_cache_handles_oserror(self, tmp_path):
        """Test that clear_cache handles file deletion errors gracefully."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=3600)

        # Create cache entry
        vuln = Vulnerability(id="GHSA-1", severity=VulnerabilitySeverity.LOW, summary="Test")
        client._cache_result("flask", "0.5", "PyPI", [vuln])

        # Mock unlink to raise OSError
        with patch.object(Path, "unlink", side_effect=OSError("Permission denied")):
            # Should not raise exception
            client.clear_cache()

    # ========== HTTP Request Tests ==========

    def test_make_request_timeout_retry(self, tmp_path):
        """Test that request timeouts trigger exponential backoff retry."""
        client = OSVClient(cache_dir=str(tmp_path), max_retries=3, timeout=1)

        # Mock timeout on first two attempts, success on third
        mock_responses = [
            requests.exceptions.Timeout("Timeout 1"),
            requests.exceptions.Timeout("Timeout 2"),
            Mock(json=lambda: {"vulns": []}, raise_for_status=Mock()),
        ]

        call_count = 0
        def side_effect(*args, **kwargs):
            nonlocal call_count
            response = mock_responses[call_count]
            call_count += 1
            if isinstance(response, Exception):
                raise response
            return response

        with patch("requests.post", side_effect=side_effect):
            with patch("time.sleep") as mock_sleep:
                result = client._make_request("http://test.com", {})

                # Should retry with exponential backoff (1s, 2s)
                assert mock_sleep.call_count == 2
                mock_sleep.assert_any_call(1)  # 2^0
                mock_sleep.assert_any_call(2)  # 2^1

                assert result == {"vulns": []}

    def test_make_request_http_429_retry(self, tmp_path):
        """Test that HTTP 429 (rate limit) triggers retry."""
        client = OSVClient(cache_dir=str(tmp_path), max_retries=2, timeout=10)

        # Mock 429 error then success
        mock_error_response = Mock()
        mock_error_response.status_code = 429
        error = requests.exceptions.HTTPError()
        error.response = mock_error_response

        mock_success_response = Mock()
        mock_success_response.json.return_value = {"vulns": []}
        mock_success_response.raise_for_status = Mock()

        call_count = 0
        def side_effect(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise error
            return mock_success_response

        with patch("requests.post", side_effect=side_effect):
            with patch("time.sleep") as mock_sleep:
                result = client._make_request("http://test.com", {})

                # Should retry once
                assert mock_sleep.call_count == 1
                mock_sleep.assert_called_with(1)  # 2^0

                assert result == {"vulns": []}

    def test_make_request_http_500_502_503_504_retry(self, tmp_path):
        """Test that transient HTTP errors (500, 502, 503, 504) trigger retry."""
        client = OSVClient(cache_dir=str(tmp_path), max_retries=2, timeout=10)

        for status_code in [500, 502, 503, 504]:
            mock_error_response = Mock()
            mock_error_response.status_code = status_code
            error = requests.exceptions.HTTPError()
            error.response = mock_error_response

            mock_success_response = Mock()
            mock_success_response.json.return_value = {"vulns": []}
            mock_success_response.raise_for_status = Mock()

            call_count = 0
            def side_effect(*args, **kwargs):
                nonlocal call_count
                call_count += 1
                if call_count == 1:
                    raise error
                return mock_success_response

            with patch("requests.post", side_effect=side_effect):
                with patch("time.sleep"):
                    result = client._make_request("http://test.com", {})
                    assert result == {"vulns": []}

    def test_make_request_http_400_no_retry(self, tmp_path):
        """Test that HTTP 400 (client error) does not trigger retry."""
        client = OSVClient(cache_dir=str(tmp_path), max_retries=3, timeout=10)

        mock_error_response = Mock()
        mock_error_response.status_code = 400
        error = requests.exceptions.HTTPError()
        error.response = mock_error_response

        with patch("requests.post", side_effect=error):
            with pytest.raises(requests.exceptions.HTTPError):
                client._make_request("http://test.com", {})

    def test_make_request_max_retries_exceeded(self, tmp_path):
        """Test that max retries exceeded raises exception."""
        client = OSVClient(cache_dir=str(tmp_path), max_retries=2, timeout=1)

        with patch("requests.post", side_effect=requests.exceptions.Timeout("Timeout")):
            with patch("time.sleep"):
                with pytest.raises(requests.exceptions.Timeout):
                    client._make_request("http://test.com", {})

    # ========== Batch Query Tests ==========

    def test_batch_query_with_partial_results(self, tmp_path):
        """Test batch query with some cached and some API results."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=3600)

        # Cache one result
        cached_vuln = Vulnerability(
            id="GHSA-cached",
            severity=VulnerabilitySeverity.HIGH,
            summary="Cached vulnerability",
        )
        client._cache_result("flask", "0.5", "PyPI", [cached_vuln])

        # Mock batch API response for uncached dependency
        mock_response = Mock()
        mock_response.json.return_value = {
            "results": [
                {
                    "vulns": [
                        {
                            "id": "GHSA-api-1234",
                            "summary": "API vulnerability",
                            "database_specific": {"severity": "medium"},
                        }
                    ]
                }
            ]
        }
        mock_response.raise_for_status = Mock()

        deps = [
            Dependency("flask", "0.5", PackageEcosystem.PYPI, "requirements.txt"),
            Dependency("django", "2.0", PackageEcosystem.PYPI, "requirements.txt"),
        ]

        with patch("requests.post", return_value=mock_response):
            results = client.query_vulnerabilities_batch(deps)

            # Should have results for both
            assert "flask@0.5" in results
            assert "django@2.0" in results

            # Flask should be from cache
            assert len(results["flask@0.5"]) == 1
            assert results["flask@0.5"][0].id == "GHSA-cached"

            # Django should be from API
            assert len(results["django@2.0"]) == 1
            assert results["django@2.0"][0].id == "GHSA-api-1234"

    def test_batch_query_all_cached(self, tmp_path):
        """Test batch query when all results are cached."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=3600)

        # Cache all results
        vuln1 = Vulnerability(id="GHSA-1", severity=VulnerabilitySeverity.LOW, summary="Test 1")
        vuln2 = Vulnerability(id="GHSA-2", severity=VulnerabilitySeverity.MEDIUM, summary="Test 2")

        client._cache_result("flask", "0.5", "PyPI", [vuln1])
        client._cache_result("django", "2.0", "PyPI", [vuln2])

        deps = [
            Dependency("flask", "0.5", PackageEcosystem.PYPI, "requirements.txt"),
            Dependency("django", "2.0", PackageEcosystem.PYPI, "requirements.txt"),
        ]

        with patch("requests.post") as mock_post:
            results = client.query_vulnerabilities_batch(deps)

            # Should not call API
            mock_post.assert_not_called()

            # Should return cached results
            assert len(results) == 2
            assert results["flask@0.5"][0].id == "GHSA-1"
            assert results["django@2.0"][0].id == "GHSA-2"

    def test_batch_query_api_error_returns_partial_results(self, tmp_path):
        """Test that batch query API errors return partial results from cache."""
        client = OSVClient(cache_dir=str(tmp_path), cache_ttl=3600)

        # Cache one result
        cached_vuln = Vulnerability(
            id="GHSA-cached",
            severity=VulnerabilitySeverity.HIGH,
            summary="Cached vulnerability",
        )
        client._cache_result("flask", "0.5", "PyPI", [cached_vuln])

        deps = [
            Dependency("flask", "0.5", PackageEcosystem.PYPI, "requirements.txt"),
            Dependency("django", "2.0", PackageEcosystem.PYPI, "requirements.txt"),
        ]

        # Mock API error
        with patch("requests.post", side_effect=requests.exceptions.RequestException("API error")):
            with patch("time.sleep"):
                results = client.query_vulnerabilities_batch(deps)

                # Should return cached result, but not uncached ones
                assert "flask@0.5" in results
                assert results["flask@0.5"][0].id == "GHSA-cached"
                # Django query failed, so it's not in results
                assert "django@2.0" not in results

    # ========== Severity Parsing Tests ==========

    def test_parse_severity_cvss_v3_score(self, tmp_path):
        """Test parsing severity from CVSS v3 score."""
        client = OSVClient(cache_dir=str(tmp_path))

        test_cases = [
            ({"severity": [{"type": "CVSS_V3", "score": "9.5"}]}, VulnerabilitySeverity.CRITICAL),
            ({"severity": [{"type": "CVSS_V3", "score": "7.8"}]}, VulnerabilitySeverity.HIGH),
            ({"severity": [{"type": "CVSS_V3", "score": "5.2"}]}, VulnerabilitySeverity.MEDIUM),
            ({"severity": [{"type": "CVSS_V3", "score": "2.1"}]}, VulnerabilitySeverity.LOW),
        ]

        for vuln_data, expected_severity in test_cases:
            result = client._parse_severity(vuln_data)
            assert result == expected_severity

    def test_parse_severity_database_specific(self, tmp_path):
        """Test parsing severity from database_specific field."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "database_specific": {"severity": "high"}
        }

        result = client._parse_severity(vuln_data)
        assert result == VulnerabilitySeverity.HIGH

    def test_parse_severity_ecosystem_specific(self, tmp_path):
        """Test parsing severity from ecosystem_specific field."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "ecosystem_specific": {"severity": "medium"}
        }

        result = client._parse_severity(vuln_data)
        assert result == VulnerabilitySeverity.MEDIUM

    def test_parse_severity_unknown_fallback(self, tmp_path):
        """Test that unknown severity returns UNKNOWN."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {}

        result = client._parse_severity(vuln_data)
        assert result == VulnerabilitySeverity.UNKNOWN

    def test_parse_severity_cvss_vector_string(self, tmp_path):
        """Test parsing CVSS vector string (not fully implemented, returns UNKNOWN)."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "severity": [{"type": "CVSS_V3", "score": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"}]
        }

        # Currently not parsed, falls through to database_specific
        result = client._parse_severity(vuln_data)
        assert result == VulnerabilitySeverity.UNKNOWN

    def test_parse_severity_invalid_cvss_score(self, tmp_path):
        """Test parsing invalid CVSS score returns UNKNOWN."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "severity": [{"type": "CVSS_V3", "score": "invalid"}]
        }

        result = client._parse_severity(vuln_data)
        assert result == VulnerabilitySeverity.UNKNOWN

    def test_parse_severity_invalid_database_severity(self, tmp_path):
        """Test parsing invalid severity string in database_specific."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "database_specific": {"severity": "not-a-valid-severity"}
        }

        result = client._parse_severity(vuln_data)
        assert result == VulnerabilitySeverity.UNKNOWN

    def test_parse_severity_invalid_ecosystem_severity(self, tmp_path):
        """Test parsing invalid severity string in ecosystem_specific."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "ecosystem_specific": {"severity": "invalid-severity"}
        }

        result = client._parse_severity(vuln_data)
        assert result == VulnerabilitySeverity.UNKNOWN

    def test_score_to_severity_boundary_values(self, tmp_path):
        """Test CVSS score to severity conversion at boundary values."""
        client = OSVClient(cache_dir=str(tmp_path))

        # Test exact boundaries
        assert client._score_to_severity(9.0) == VulnerabilitySeverity.CRITICAL
        assert client._score_to_severity(10.0) == VulnerabilitySeverity.CRITICAL
        assert client._score_to_severity(8.9) == VulnerabilitySeverity.HIGH
        assert client._score_to_severity(7.0) == VulnerabilitySeverity.HIGH
        assert client._score_to_severity(6.9) == VulnerabilitySeverity.MEDIUM
        assert client._score_to_severity(4.0) == VulnerabilitySeverity.MEDIUM
        assert client._score_to_severity(3.9) == VulnerabilitySeverity.LOW
        assert client._score_to_severity(0.1) == VulnerabilitySeverity.LOW
        assert client._score_to_severity(0.0) == VulnerabilitySeverity.UNKNOWN

    # ========== Fix Versions Extraction Tests ==========

    def test_extract_fix_versions_complex_ranges(self, tmp_path):
        """Test extracting fix versions from complex affected ranges."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "affected": [
                {
                    "ranges": [
                        {
                            "events": [
                                {"introduced": "0"},
                                {"fixed": "1.0.0"},
                                {"fixed": "1.0.1"},
                            ]
                        },
                        {
                            "events": [
                                {"introduced": "2.0.0"},
                                {"fixed": "2.1.0"},
                            ]
                        }
                    ]
                }
            ]
        }

        result = client._extract_fix_versions(vuln_data)
        assert "1.0.0" in result
        assert "1.0.1" in result
        assert "2.1.0" in result
        assert len(result) == 3

    def test_extract_fix_versions_no_fixes(self, tmp_path):
        """Test extracting fix versions when none are available."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "affected": [
                {
                    "ranges": [
                        {
                            "events": [
                                {"introduced": "0"},
                            ]
                        }
                    ]
                }
            ]
        }

        result = client._extract_fix_versions(vuln_data)
        assert result == []

    # ========== CVSS Score Extraction Tests ==========

    def test_extract_cvss_score_from_severity_field(self, tmp_path):
        """Test extracting CVSS score from severity field."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "severity": [{"type": "CVSS_V3", "score": "8.5"}]
        }

        result = client._extract_cvss_score(vuln_data)
        assert result == 8.5

    def test_extract_cvss_score_with_vector_string(self, tmp_path):
        """Test that CVSS vector strings are not parsed (returns None)."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "severity": [{"type": "CVSS_V3", "score": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"}]
        }

        result = client._extract_cvss_score(vuln_data)
        assert result is None

    def test_extract_cvss_score_invalid_value(self, tmp_path):
        """Test that invalid CVSS scores return None."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "severity": [{"type": "CVSS_V3", "score": "not-a-number"}]
        }

        result = client._extract_cvss_score(vuln_data)
        assert result is None

    def test_extract_cvss_score_no_severity_field(self, tmp_path):
        """Test that missing severity field returns None."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {}

        result = client._extract_cvss_score(vuln_data)
        assert result is None

    # ========== CWE Extraction Tests ==========

    def test_extract_cwe_from_database_specific(self, tmp_path):
        """Test extracting CWE from database_specific field."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "database_specific": {
                "cwe_ids": ["CWE-79", "CWE-89"]
            }
        }

        result = client._extract_cwe(vuln_data)
        assert result == ["CWE-79", "CWE-89"]

    def test_extract_cwe_from_references(self, tmp_path):
        """Test extracting CWE from references URLs."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "references": [
                {"url": "https://cwe.mitre.org/data/definitions/CWE-79.html"},
                {"url": "https://nvd.nist.gov/vuln/detail/CVE-2024-1234"},
                {"url": "https://example.com/advisories/cwe-89"},
            ]
        }

        result = client._extract_cwe(vuln_data)
        assert "CWE-79" in result
        assert "CWE-89" in result
        assert len(result) == 2

    def test_extract_cwe_no_cwe_found(self, tmp_path):
        """Test extracting CWE when none are present."""
        client = OSVClient(cache_dir=str(tmp_path))

        vuln_data = {
            "references": [
                {"url": "https://github.com/advisories/GHSA-xxxx-xxxx-xxxx"}
            ]
        }

        result = client._extract_cwe(vuln_data)
        assert result == []

    # ========== Timestamp Parsing Tests ==========

    def test_parse_timestamp_valid_iso8601(self, tmp_path):
        """Test parsing valid ISO 8601 timestamp."""
        client = OSVClient(cache_dir=str(tmp_path))

        timestamp_str = "2024-01-15T10:30:45.123456Z"
        result = client._parse_timestamp(timestamp_str)

        assert result is not None
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15

    def test_parse_timestamp_malformed(self, tmp_path):
        """Test parsing malformed timestamp returns None."""
        client = OSVClient(cache_dir=str(tmp_path))

        test_cases = [
            "invalid-date",
            "2024-13-45",  # Invalid month/day
            "not-a-timestamp",
            "",
        ]

        for timestamp_str in test_cases:
            result = client._parse_timestamp(timestamp_str)
            assert result is None

    def test_parse_timestamp_none(self, tmp_path):
        """Test parsing None timestamp returns None."""
        client = OSVClient(cache_dir=str(tmp_path))

        result = client._parse_timestamp(None)
        assert result is None

    # ========== Vulnerability Parsing Tests ==========

    def test_parse_vulnerabilities_with_invalid_entry(self, tmp_path):
        """Test that invalid vulnerability entries are handled gracefully."""
        client = OSVClient(cache_dir=str(tmp_path))

        response_data = {
            "vulns": [
                {
                    "id": "GHSA-valid-1234",
                    "summary": "Valid vulnerability",
                    "database_specific": {"severity": "high"},
                },
                {
                    # Entry with None ID - should still be parsed with defaults
                    "id": None,
                    "summary": "",
                },
                {
                    "id": "GHSA-valid-5678",
                    "summary": "Another valid vulnerability",
                    "database_specific": {"severity": "medium"},
                },
            ]
        }

        result = client._parse_vulnerabilities(response_data)

        # All entries are parsed, even invalid ones (defaults applied)
        assert len(result) == 3
        assert result[0].id == "GHSA-valid-1234"
        assert result[0].severity == VulnerabilitySeverity.HIGH
        assert result[1].id is None  # Invalid ID preserved
        assert result[1].severity == VulnerabilitySeverity.UNKNOWN
        assert result[2].id == "GHSA-valid-5678"
        assert result[2].severity == VulnerabilitySeverity.MEDIUM

    # ========== Integration Tests ==========

    def test_query_vulnerability_network_error_returns_empty(self, tmp_path):
        """Test that network errors return empty list instead of crashing."""
        client = OSVClient(cache_dir=str(tmp_path), max_retries=1, timeout=1)

        with patch("requests.post", side_effect=requests.exceptions.ConnectionError("Network error")):
            with patch("time.sleep"):
                result = client.query_vulnerability("flask", "0.5", "PyPI")

                # Should return empty list, not raise
                assert result == []

    def test_query_vulnerability_full_response_parsing(self, tmp_path):
        """Test parsing a complete OSV API response."""
        client = OSVClient(cache_dir=str(tmp_path))

        mock_response = Mock()
        mock_response.json.return_value = {
            "vulns": [
                {
                    "id": "GHSA-xxxx-yyyy-zzzz",
                    "summary": "Cross-site scripting vulnerability in Flask",
                    "details": "Detailed description of the vulnerability",
                    "severity": [{"type": "CVSS_V3", "score": "7.5"}],
                    "affected": [
                        {
                            "ranges": [
                                {
                                    "events": [
                                        {"introduced": "0"},
                                        {"fixed": "1.0.0"},
                                    ]
                                }
                            ]
                        }
                    ],
                    "database_specific": {
                        "severity": "high",
                        "cwe_ids": ["CWE-79"],
                    },
                    "references": [
                        {"url": "https://github.com/pallets/flask/security/advisories/GHSA-xxxx-yyyy-zzzz"},
                        {"url": "https://nvd.nist.gov/vuln/detail/CVE-2024-1234"},
                    ],
                    "published": "2024-01-15T10:00:00Z",
                    "modified": "2024-01-16T12:00:00Z",
                }
            ]
        }
        mock_response.raise_for_status = Mock()

        with patch("requests.post", return_value=mock_response):
            result = client.query_vulnerability("flask", "0.5", "PyPI")

            assert len(result) == 1
            vuln = result[0]

            assert vuln.id == "GHSA-xxxx-yyyy-zzzz"
            assert vuln.summary == "Cross-site scripting vulnerability in Flask"
            assert vuln.details == "Detailed description of the vulnerability"
            assert vuln.severity == VulnerabilitySeverity.HIGH
            assert "1.0.0" in vuln.fix_versions
            assert "CWE-79" in vuln.cwe
            assert vuln.cvss_score == 7.5
            assert len(vuln.references) == 2
            assert vuln.published is not None
            assert vuln.modified is not None
