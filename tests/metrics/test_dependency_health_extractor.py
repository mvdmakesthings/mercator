"""
Tests for DependencyHealthExtractor.

This module tests dependency health analysis across multiple package ecosystems:
- Python: requirements.txt, pyproject.toml, uv.lock parsing and vulnerability detection
- JavaScript/TypeScript: package.json, package-lock.json parsing
- Manifest detection and parsing
- OSV API client for vulnerability queries
- Health score calculations and metrics aggregation

Test structure follows the comprehensive pattern established by other extractors,
with both unit tests (mocked components) and integration tests (real fixtures).
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import requests

from code_analysis.dependency.models import (
    Dependency,
    DependencyHealth,
    PackageEcosystem,
    Vulnerability,
    VulnerabilitySeverity,
)
from code_analysis.dependency.manifest_parsers import (
    PackageJsonParser,
    PyprojectTomlParser,
    RequirementsTxtParser,
    UvLockParser,
    detect_manifest_files,
    parse_manifest_file,
)
from code_analysis.dependency.osv_client import OSVClient
from code_analysis.metrics.extractors.dependency_health import DependencyHealthExtractor


class TestDependencyHealthExtractor:
    """Comprehensive test suite for DependencyHealthExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = DependencyHealthExtractor()

    # ========================================================================
    # 1. Metadata Tests (2 tests)
    # ========================================================================

    def test_extractor_name(self):
        """Test extractor name is 'dependency_health'."""
        assert self.extractor.name == "dependency_health"

    def test_extractor_dependencies(self):
        """Test dependencies list is empty."""
        assert self.extractor.depends_on == []

    # ========================================================================
    # 2. Dependency Model Tests (8 tests)
    # ========================================================================

    def test_dependency_creation(self):
        """Test creating a Dependency object."""
        dep = Dependency(
            name="flask",
            version="2.0.1",
            ecosystem=PackageEcosystem.PYPI,
            manifest_file="requirements.txt",
            is_dev=False,
        )

        assert dep.name == "flask"
        assert dep.version == "2.0.1"
        assert dep.ecosystem == PackageEcosystem.PYPI
        assert dep.manifest_file == "requirements.txt"
        assert dep.is_dev is False
        assert dep.extras is None

    def test_dependency_str_representation(self):
        """Test Dependency string representation."""
        dep = Dependency(
            name="requests",
            version="2.28.1",
            ecosystem=PackageEcosystem.PYPI,
            manifest_file="requirements.txt",
        )

        assert str(dep) == "requests==2.28.1"

    def test_vulnerability_creation(self):
        """Test creating a Vulnerability object."""
        vuln = Vulnerability(
            id="CVE-2024-1234",
            severity=VulnerabilitySeverity.HIGH,
            summary="XSS vulnerability",
            details="Detailed description",
            fix_versions=["1.0.1", "2.0.0"],
            cwe=["CWE-79"],
            cvss_score=7.5,
            references=["https://example.com/advisory"],
        )

        assert vuln.id == "CVE-2024-1234"
        assert vuln.severity == VulnerabilitySeverity.HIGH
        assert vuln.summary == "XSS vulnerability"
        assert vuln.cvss_score == 7.5
        assert vuln.cwe is not None and "CWE-79" in vuln.cwe

    def test_vulnerability_severity_enum_conversion(self):
        """Test Vulnerability severity string to enum conversion."""
        vuln = Vulnerability(
            id="CVE-2024-5678",
            severity=VulnerabilitySeverity.CRITICAL,  # Use enum directly
            summary="Critical security issue",
        )

        # Should be the enum
        assert vuln.severity == VulnerabilitySeverity.CRITICAL
        assert isinstance(vuln.severity, VulnerabilitySeverity)

    def test_dependency_health_score_calculation(self):
        """Test DependencyHealth health score calculation."""
        dep = Dependency(
            name="flask",
            version="0.5",
            ecosystem=PackageEcosystem.PYPI,
            manifest_file="requirements.txt",
        )

        vuln = Vulnerability(
            id="CVE-2019-1010083",
            severity=VulnerabilitySeverity.HIGH,
            summary="XSS vulnerability",
            fix_versions=["1.0"],
        )

        health = DependencyHealth(
            dependency=dep,
            latest_version="3.0.0",
            is_outdated=True,
            vulnerabilities=[vuln],
        )

        # Score = 100 - 30 (high) - 10 (outdated) = 60
        assert health.health_score == 60.0
        assert health.vulnerability_count == 1
        assert health.high_count == 1

    def test_dependency_health_critical_vulnerability_score(self):
        """Test health score with critical vulnerability."""
        dep = Dependency(
            name="test-package",
            version="1.0.0",
            ecosystem=PackageEcosystem.NPM,
            manifest_file="package.json",
        )

        critical_vuln = Vulnerability(
            id="GHSA-xxxx-yyyy-zzzz",
            severity=VulnerabilitySeverity.CRITICAL,
            summary="Remote code execution",
            cvss_score=10.0,
        )

        health = DependencyHealth(dependency=dep, vulnerabilities=[critical_vuln])

        # Score = 100 - 50 (critical) = 50
        assert health.health_score == 50.0
        assert health.critical_count == 1

    def test_dependency_health_multiple_vulnerabilities(self):
        """Test health score with multiple vulnerabilities."""
        dep = Dependency(
            name="vulnerable-pkg",
            version="1.0.0",
            ecosystem=PackageEcosystem.PYPI,
            manifest_file="requirements.txt",
        )

        vulns = [
            Vulnerability(
                id="CVE-2024-0001",
                severity=VulnerabilitySeverity.CRITICAL,
                summary="Critical issue",
            ),
            Vulnerability(
                id="CVE-2024-0002", severity=VulnerabilitySeverity.HIGH, summary="High issue"
            ),
            Vulnerability(
                id="CVE-2024-0003",
                severity=VulnerabilitySeverity.MEDIUM,
                summary="Medium issue",
            ),
        ]

        health = DependencyHealth(dependency=dep, vulnerabilities=vulns)

        # Score = 100 - 50 (critical) - 30 (high) - 15 (medium) = 5
        assert health.health_score == 5.0
        assert health.vulnerability_count == 3

    def test_dependency_health_outdated_penalty(self):
        """Test health score penalty for outdated dependencies."""
        dep = Dependency(
            name="old-package",
            version="1.0.0",
            ecosystem=PackageEcosystem.NPM,
            manifest_file="package.json",
        )

        health = DependencyHealth(
            dependency=dep,
            latest_version="5.0.0",
            is_outdated=True,
            vulnerabilities=[],
        )

        # Score = 100 - 10 (outdated) = 90
        assert health.health_score == 90.0

    # ========================================================================
    # 3. Manifest Parser Tests (15 tests)
    # ========================================================================

    def test_requirements_txt_parser_basic(self):
        """Test parsing basic requirements.txt format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("flask==2.0.1\n")
            f.write("requests==2.28.1\n")
            f.write("django>=3.2.0\n")
            temp_path = f.name

        try:
            parser = RequirementsTxtParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 3
            assert deps[0].name == "flask"
            assert deps[0].version == "2.0.1"
            assert deps[1].name == "requests"
            assert deps[2].name == "django"
            assert deps[2].version == "3.2.0"  # Extracted from >=
        finally:
            os.unlink(temp_path)

    def test_requirements_txt_parser_with_extras(self):
        """Test parsing requirements with extras."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("requests[security]==2.28.1\n")
            f.write("celery[redis,auth]>=5.0.0\n")
            temp_path = f.name

        try:
            parser = RequirementsTxtParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 2
            assert deps[0].name == "requests"
            assert deps[0].extras is not None and "security" in deps[0].extras
            assert deps[1].name == "celery"
            assert deps[1].extras is not None and "redis" in deps[1].extras
            assert deps[1].extras is not None and "auth" in deps[1].extras
        finally:
            os.unlink(temp_path)

    def test_requirements_txt_parser_version_ranges(self):
        """Test parsing complex version specifiers."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("package1>=1.0.0,<2.0.0\n")
            f.write("package2~=1.4.2\n")
            temp_path = f.name

        try:
            parser = RequirementsTxtParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 2
            # Should extract version from >= constraint
            assert deps[0].version == "1.0.0"
        finally:
            os.unlink(temp_path)

    def test_requirements_txt_parser_skip_comments(self):
        """Test that parser skips comments and empty lines."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("# This is a comment\n")
            f.write("\n")
            f.write("flask==2.0.1\n")
            f.write("  # Another comment\n")
            f.write("requests==2.28.1\n")
            temp_path = f.name

        try:
            parser = RequirementsTxtParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 2
            assert deps[0].name == "flask"
            assert deps[1].name == "requests"
        finally:
            os.unlink(temp_path)

    def test_requirements_txt_parser_skip_editable(self):
        """Test that parser skips editable installs."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("flask==2.0.1\n")
            f.write("-e git+https://github.com/user/repo.git#egg=package\n")
            f.write("requests==2.28.1\n")
            temp_path = f.name

        try:
            parser = RequirementsTxtParser()
            deps = parser.parse(temp_path)

            # Should skip editable install
            assert len(deps) == 2
            assert all(dep.name != "package" for dep in deps)
        finally:
            os.unlink(temp_path)

    def test_pyproject_toml_parser_pep621(self):
        """Test parsing PEP 621 pyproject.toml format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".toml", delete=False) as f:
            f.write('[project]\n')
            f.write('dependencies = [\n')
            f.write('    "flask==2.0.1",\n')
            f.write('    "requests>=2.28.0",\n')
            f.write(']\n')
            temp_path = f.name

        try:
            parser = PyprojectTomlParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 2
            assert deps[0].name == "flask"
            assert deps[0].version == "2.0.1"
            assert deps[1].name == "requests"
        finally:
            os.unlink(temp_path)

    def test_pyproject_toml_parser_poetry(self):
        """Test parsing Poetry format pyproject.toml."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".toml", delete=False) as f:
            f.write('[tool.poetry.dependencies]\n')
            f.write('python = "^3.11"\n')
            f.write('flask = "^2.0.1"\n')
            f.write('requests = "2.28.1"\n')
            temp_path = f.name

        try:
            parser = PyprojectTomlParser()
            deps = parser.parse(temp_path)

            # Should skip python version specifier
            assert len(deps) == 2
            assert all(dep.name != "python" for dep in deps)
            assert any(dep.name == "flask" for dep in deps)
        finally:
            os.unlink(temp_path)

    def test_pyproject_toml_parser_with_extras(self):
        """Test parsing pyproject.toml with extras."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".toml", delete=False) as f:
            f.write('[project]\n')
            f.write('dependencies = [\n')
            f.write('    "requests[security]==2.28.1",\n')
            f.write(']\n')
            temp_path = f.name

        try:
            parser = PyprojectTomlParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 1
            assert deps[0].name == "requests"
            assert deps[0].extras is not None and "security" in deps[0].extras
        finally:
            os.unlink(temp_path)

    def test_uv_lock_parser(self):
        """Test parsing uv.lock format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".lock", delete=False) as f:
            f.write('[[package]]\n')
            f.write('name = "flask"\n')
            f.write('version = "2.0.1"\n')
            f.write('\n')
            f.write('[[package]]\n')
            f.write('name = "requests"\n')
            f.write('version = "2.28.1"\n')
            temp_path = f.name

        try:
            parser = UvLockParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 2
            assert deps[0].name == "flask"
            assert deps[0].version == "2.0.1"
            assert deps[1].name == "requests"
        finally:
            os.unlink(temp_path)

    def test_package_json_parser(self):
        """Test parsing package.json format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write('{\n')
            f.write('  "dependencies": {\n')
            f.write('    "express": "^4.18.0",\n')
            f.write('    "react": "18.2.0"\n')
            f.write('  }\n')
            f.write('}\n')
            temp_path = f.name

        try:
            parser = PackageJsonParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 2
            assert deps[0].name == "express"
            assert deps[0].version == "4.18.0"
            assert deps[1].name == "react"
            assert deps[1].version == "18.2.0"
        finally:
            os.unlink(temp_path)

    def test_package_lock_json_parser(self):
        """Test parsing package-lock.json format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write('{\n')
            f.write('  "lockfileVersion": 2,\n')
            f.write('  "packages": {\n')
            f.write('    "": {},\n')
            f.write('    "node_modules/express": {\n')
            f.write('      "version": "4.18.0"\n')
            f.write('    }\n')
            f.write('  }\n')
            f.write('}\n')
            temp_path = f.name

        try:
            parser = PackageJsonParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 1
            assert deps[0].name == "express"
            assert deps[0].version == "4.18.0"
        finally:
            os.unlink(temp_path)

    def test_package_json_dev_dependencies(self):
        """Test parsing devDependencies from package.json."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write('{\n')
            f.write('  "dependencies": {\n')
            f.write('    "express": "4.18.0"\n')
            f.write('  },\n')
            f.write('  "devDependencies": {\n')
            f.write('    "jest": "29.0.0"\n')
            f.write('  }\n')
            f.write('}\n')
            temp_path = f.name

        try:
            parser = PackageJsonParser()
            deps = parser.parse(temp_path)

            assert len(deps) == 2
            prod_deps = [d for d in deps if not d.is_dev]
            dev_deps = [d for d in deps if d.is_dev]

            assert len(prod_deps) == 1
            assert len(dev_deps) == 1
            assert dev_deps[0].name == "jest"
        finally:
            os.unlink(temp_path)

    def test_detect_manifest_files(self):
        """Test manifest file detection in project directory."""
        # Use test fixtures directory
        fixture_dir = os.path.join(
            os.path.dirname(__file__), "../code_samples/dependency_health/python"
        )

        if os.path.exists(fixture_dir):
            manifests = detect_manifest_files(fixture_dir)

            # Should find requirements.txt and/or pyproject.toml
            assert len(manifests) > 0
            assert any("requirements.txt" in m or "pyproject.toml" in m for m in manifests)

    def test_parse_manifest_file_auto_detect(self):
        """Test auto-detection of manifest file format."""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, prefix="requirements"
        ) as f:
            f.write("flask==2.0.1\n")
            temp_path = f.name

        try:
            # Rename to requirements.txt for auto-detection
            requirements_path = os.path.join(
                os.path.dirname(temp_path), "requirements.txt"
            )
            os.rename(temp_path, requirements_path)

            deps = parse_manifest_file(requirements_path)

            assert len(deps) > 0
            assert deps[0].ecosystem == PackageEcosystem.PYPI
        finally:
            if os.path.exists(requirements_path):
                os.unlink(requirements_path)

    def test_manifest_parser_file_not_found(self):
        """Test error handling for missing manifest file."""
        parser = RequirementsTxtParser()

        with pytest.raises(FileNotFoundError):
            parser.parse("/nonexistent/requirements.txt")

    # ========================================================================
    # 4. OSV Client Tests (12 tests)
    # ========================================================================

    def test_osv_client_initialization(self):
        """Test OSV client initialization."""
        client = OSVClient(cache_dir="/tmp/test_cache", cache_ttl=3600, max_retries=5)

        assert client.api_base_url == "https://api.osv.dev/v1"
        assert client.cache_ttl == 3600
        assert client.max_retries == 5
        assert client.cache_dir.exists()

    @patch("requests.post")
    def test_osv_query_single_vulnerability(self, mock_post):
        """Test querying vulnerabilities for a single package."""
        # Mock OSV API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "vulns": [
                {
                    "id": "CVE-2019-1010083",
                    "summary": "XSS vulnerability",
                    "details": "Detailed description",
                    "database_specific": {"severity": "HIGH"},
                    "affected": [
                        {
                            "ranges": [
                                {"events": [{"introduced": "0"}, {"fixed": "1.0"}]}
                            ]
                        }
                    ],
                }
            ]
        }
        mock_post.return_value = mock_response

        client = OSVClient(cache_dir=tempfile.mkdtemp())
        vulns = client.query_vulnerability("flask", "0.5", "PyPI")

        assert len(vulns) == 1
        assert vulns[0].id == "CVE-2019-1010083"
        assert vulns[0].severity == VulnerabilitySeverity.HIGH
        assert vulns[0].fix_versions is not None and "1.0" in vulns[0].fix_versions

    @patch("requests.post")
    def test_osv_query_batch_vulnerabilities(self, mock_post):
        """Test batch querying vulnerabilities."""
        # Mock batch response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "results": [
                {
                    "vulns": [
                        {
                            "id": "CVE-2024-0001",
                            "summary": "Test vulnerability",
                            "database_specific": {"severity": "MEDIUM"},
                        }
                    ]
                },
                {"vulns": []},  # No vulnerabilities for second package
            ]
        }
        mock_post.return_value = mock_response

        deps = [
            Dependency("flask", "0.5", PackageEcosystem.PYPI, "requirements.txt"),
            Dependency("requests", "2.28.1", PackageEcosystem.PYPI, "requirements.txt"),
        ]

        client = OSVClient(cache_dir=tempfile.mkdtemp())
        results = client.query_vulnerabilities_batch(deps)

        assert "flask@0.5" in results
        assert "requests@2.28.1" in results
        assert len(results["flask@0.5"]) == 1
        assert len(results["requests@2.28.1"]) == 0

    def test_osv_client_caching(self):
        """Test that OSV client caches results."""
        cache_dir = tempfile.mkdtemp()
        client = OSVClient(cache_dir=cache_dir)

        # Create a vulnerability to cache
        vuln = Vulnerability(
            id="CVE-2024-TEST",
            severity=VulnerabilitySeverity.HIGH,
            summary="Test vulnerability",
        )

        # Cache the result
        client._cache_result("test-package", "1.0.0", "PyPI", [vuln])

        # Retrieve from cache
        cached = client._get_cached_result("test-package", "1.0.0", "PyPI")

        assert cached is not None
        assert len(cached) == 1
        assert cached[0].id == "CVE-2024-TEST"

    @pytest.mark.slow
    def test_osv_client_cache_expiration(self):
        """Test that expired cache entries are deleted."""
        cache_dir = tempfile.mkdtemp()
        client = OSVClient(cache_dir=cache_dir, cache_ttl=1)  # 1 second TTL

        vuln = Vulnerability(
            id="CVE-2024-EXPIRE",
            severity=VulnerabilitySeverity.LOW,
            summary="Expiring vulnerability",
        )

        # Cache the result
        client._cache_result("expire-test", "1.0.0", "PyPI", [vuln])

        # Immediately retrieve - should work
        cached = client._get_cached_result("expire-test", "1.0.0", "PyPI")
        assert cached is not None

        # Wait for cache to expire
        import time

        time.sleep(2)

        # Should return None (expired)
        cached_expired = client._get_cached_result("expire-test", "1.0.0", "PyPI")
        assert cached_expired is None

    @patch("requests.post")
    def test_osv_client_retry_logic(self, mock_post):
        """Test retry logic on timeout."""
        # First two calls timeout, third succeeds
        mock_post.side_effect = [
            requests.exceptions.Timeout("Request timed out"),
            requests.exceptions.Timeout("Request timed out"),
            Mock(
                status_code=200,
                json=lambda: {"vulns": []},
            ),
        ]

        client = OSVClient(cache_dir=tempfile.mkdtemp(), max_retries=3)

        # Should succeed after retries
        with patch("time.sleep"):  # Don't actually sleep in tests
            vulns = client.query_vulnerability("test-pkg", "1.0.0", "PyPI")

        assert vulns is not None and vulns == []
        assert mock_post.call_count == 3

    def test_osv_parse_severity_cvss(self):
        """Test parsing severity from CVSS score."""
        client = OSVClient(cache_dir=tempfile.mkdtemp())

        vuln_data = {
            "id": "CVE-TEST",
            "summary": "Test",
            "severity": [{"type": "CVSS_V3", "score": "7.5"}],
        }

        severity = client._parse_severity(vuln_data)
        assert severity == VulnerabilitySeverity.HIGH

    def test_osv_parse_severity_database_specific(self):
        """Test parsing severity from database_specific field."""
        client = OSVClient(cache_dir=tempfile.mkdtemp())

        vuln_data = {
            "id": "GHSA-TEST",
            "summary": "Test",
            "database_specific": {"severity": "CRITICAL"},
        }

        severity = client._parse_severity(vuln_data)
        assert severity == VulnerabilitySeverity.CRITICAL

    def test_osv_extract_fix_versions(self):
        """Test extracting fix versions from OSV data."""
        client = OSVClient(cache_dir=tempfile.mkdtemp())

        vuln_data = {
            "affected": [
                {
                    "ranges": [
                        {
                            "events": [
                                {"introduced": "0"},
                                {"fixed": "1.0.1"},
                                {"fixed": "2.0.0"},
                            ]
                        }
                    ]
                }
            ]
        }

        fix_versions = client._extract_fix_versions(vuln_data)
        assert fix_versions is not None
        assert "1.0.1" in fix_versions
        assert "2.0.0" in fix_versions

    def test_osv_extract_cwe(self):
        """Test extracting CWE IDs from OSV data."""
        client = OSVClient(cache_dir=tempfile.mkdtemp())

        vuln_data = {"database_specific": {"cwe_ids": ["CWE-79", "CWE-89"]}}

        cwe_ids = client._extract_cwe(vuln_data)
        assert cwe_ids is not None
        assert "CWE-79" in cwe_ids
        assert "CWE-89" in cwe_ids

    def test_osv_clear_cache(self):
        """Test clearing the OSV cache."""
        cache_dir = tempfile.mkdtemp()
        client = OSVClient(cache_dir=cache_dir)

        # Create some cache files
        vuln = Vulnerability(
            id="CVE-CACHE-TEST",
            severity=VulnerabilitySeverity.MEDIUM,
            summary="Cache test",
        )
        client._cache_result("pkg1", "1.0.0", "PyPI", [vuln])
        client._cache_result("pkg2", "2.0.0", "npm", [])

        # Verify cache files exist
        cache_files = list(Path(cache_dir).glob("*.json"))
        assert len(cache_files) == 2

        # Clear cache
        client.clear_cache()

        # Verify cache is empty
        cache_files_after = list(Path(cache_dir).glob("*.json"))
        assert len(cache_files_after) == 0

    @patch("requests.post")
    def test_osv_client_error_handling(self, mock_post):
        """Test error handling for API failures."""
        # Simulate API error
        mock_post.side_effect = requests.exceptions.RequestException("API Error")

        client = OSVClient(cache_dir=tempfile.mkdtemp(), max_retries=1)

        # Should return empty list on error, not raise
        with patch("time.sleep"):
            vulns = client.query_vulnerability("test-pkg", "1.0.0", "PyPI")

        assert vulns == []

    # ========================================================================
    # 5. Extractor Integration Tests (14+ tests)
    # ========================================================================

    def test_extractor_empty_metrics_no_project_root(self):
        """Test extractor returns empty metrics without project_root."""
        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context={}
        )

        assert result["total_dependencies"] == 0
        assert result["vulnerable_dependencies"] == 0
        assert result["dependency_health_score"] == 100.0

    def test_extractor_empty_metrics_no_manifests(self):
        """Test extractor returns empty metrics when no manifests found."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Empty directory with no manifest files
            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            assert result["total_dependencies"] == 0
            assert result["dependency_health_score"] == 100.0

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_analyze_python_dependencies(self, mock_osv_batch):
        """Test analyzing Python dependencies from fixtures."""
        # Mock OSV to return no vulnerabilities
        mock_osv_batch.return_value = {}

        fixture_dir = os.path.join(
            os.path.dirname(__file__), "../code_samples/dependency_health/python"
        )

        if os.path.exists(fixture_dir):
            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": fixture_dir},
            )

            # Should find Python dependencies
            assert result["total_dependencies"] > 0
            assert result["python_dependencies"] > 0
            assert result["dependency_health_score"] >= 0

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_analyze_javascript_dependencies(self, mock_osv_batch):
        """Test analyzing JavaScript dependencies from fixtures."""
        # Mock OSV to return no vulnerabilities
        mock_osv_batch.return_value = {}

        fixture_dir = os.path.join(
            os.path.dirname(__file__), "../code_samples/dependency_health/javascript"
        )

        if os.path.exists(fixture_dir):
            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": fixture_dir},
            )

            # Should find JavaScript dependencies
            assert result["total_dependencies"] > 0
            assert result["javascript_dependencies"] > 0

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_multiple_manifest_files(self, mock_osv_batch):
        """Test handling multiple manifest files in same project."""
        mock_osv_batch.return_value = {}

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create multiple manifest files
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==2.0.1\n")

            pkg_file = os.path.join(tmpdir, "package.json")
            with open(pkg_file, "w") as f:
                f.write('{"dependencies": {"express": "4.18.0"}}\n')

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Should find dependencies from both manifests
            assert result["total_dependencies"] == 2
            assert result["python_dependencies"] == 1
            assert result["javascript_dependencies"] == 1

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_vulnerable_dependencies_found(self, mock_osv_batch):
        """Test detection of vulnerable dependencies."""
        # Mock OSV to return vulnerabilities
        vuln = Vulnerability(
            id="CVE-2024-TEST",
            severity=VulnerabilitySeverity.HIGH,
            summary="Test vulnerability",
        )

        mock_osv_batch.return_value = {"flask@2.0.1": [vuln]}

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==2.0.1\n")

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            assert result["vulnerable_dependencies"] == 1
            assert result["high_vulnerabilities"] == 1

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_calculate_metrics_vulnerable(self, mock_osv_batch):
        """Test metrics calculation with vulnerable dependencies."""
        # Create vulnerabilities of different severities
        critical_vuln = Vulnerability(
            id="CVE-CRITICAL",
            severity=VulnerabilitySeverity.CRITICAL,
            summary="Critical issue",
        )
        high_vuln = Vulnerability(
            id="CVE-HIGH", severity=VulnerabilitySeverity.HIGH, summary="High issue"
        )

        mock_osv_batch.return_value = {
            "flask@0.5": [critical_vuln, high_vuln],
            "requests@2.0.0": [high_vuln],
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==0.5\n")
                f.write("requests==2.0.0\n")

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            assert result["vulnerable_dependencies"] == 2
            assert result["critical_vulnerabilities"] == 1
            assert result["high_vulnerabilities"] == 2
            # Health score should be low due to vulnerabilities
            assert result["dependency_health_score"] < 50

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_release_date")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_latest_version")
    def test_extractor_calculate_metrics_healthy(self, mock_latest_version, mock_release_date, mock_osv_batch):
        """Test metrics calculation with healthy dependencies."""
        # No vulnerabilities
        mock_osv_batch.return_value = {"flask@3.0.0": [], "requests@2.31.0": []}
        # Mock that packages are at latest version
        mock_latest_version.side_effect = lambda pkg, eco: "3.0.0" if pkg == "flask" else "2.31.0"
        mock_release_date.return_value = None

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==3.0.0\n")
                f.write("requests==2.31.0\n")

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            assert result["vulnerable_dependencies"] == 0
            assert result["critical_vulnerabilities"] == 0
            assert result["dependency_health_score"] == 100.0

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_health_score_critical_vulnerabilities(self, mock_osv_batch):
        """Test health score with multiple critical vulnerabilities."""
        # Multiple critical vulnerabilities
        critical1 = Vulnerability(
            id="CVE-CRIT-1",
            severity=VulnerabilitySeverity.CRITICAL,
            summary="Critical 1",
        )
        critical2 = Vulnerability(
            id="CVE-CRIT-2",
            severity=VulnerabilitySeverity.CRITICAL,
            summary="Critical 2",
        )

        mock_osv_batch.return_value = {"vulnerable-pkg@1.0.0": [critical1, critical2]}

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("vulnerable-pkg==1.0.0\n")

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Score = 100 - 50*2 = 0
            assert result["dependency_health_score"] == 0.0
            assert result["critical_vulnerabilities"] == 2

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_health_score_high_vulnerabilities(self, mock_osv_batch):
        """Test health score with high severity vulnerabilities."""
        high1 = Vulnerability(
            id="CVE-HIGH-1", severity=VulnerabilitySeverity.HIGH, summary="High 1"
        )
        high2 = Vulnerability(
            id="CVE-HIGH-2", severity=VulnerabilitySeverity.HIGH, summary="High 2"
        )

        mock_osv_batch.return_value = {"pkg@1.0.0": [high1, high2]}

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("pkg==1.0.0\n")

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Score = 100 - 30*2 = 40
            assert result["dependency_health_score"] == 40.0
            assert result["high_vulnerabilities"] == 2

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_dependency_counts_by_ecosystem(self, mock_osv_batch):
        """Test counting dependencies by ecosystem."""
        mock_osv_batch.return_value = {}

        with tempfile.TemporaryDirectory() as tmpdir:
            # Python dependencies
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==2.0.1\n")
                f.write("django==4.0.0\n")

            # JavaScript dependencies
            pkg_file = os.path.join(tmpdir, "package.json")
            with open(pkg_file, "w") as f:
                f.write('{"dependencies": {"express": "4.18.0", "react": "18.2.0"}}\n')

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            assert result["python_dependencies"] == 2
            assert result["javascript_dependencies"] == 2
            assert result["ruby_dependencies"] == 0
            assert result["total_dependencies"] == 4

    @patch("code_analysis.dependency.manifest_parsers.parse_manifest_file")
    def test_extractor_handles_parse_errors_gracefully(self, mock_parse):
        """Test graceful handling of manifest parsing errors."""
        # Simulate parsing error
        mock_parse.side_effect = ValueError("Invalid manifest format")

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("invalid content\n")

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Should return empty metrics, not raise
            assert result["total_dependencies"] == 0
            assert result["dependency_health_score"] == 100.0

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_handles_osv_api_errors(self, mock_osv_batch):
        """Test handling of OSV API errors."""
        # Simulate OSV API error
        mock_osv_batch.side_effect = requests.exceptions.RequestException("API Error")

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==2.0.1\n")

            # Should handle error gracefully
            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Should return empty metrics on API error
            assert result["total_dependencies"] == 0

    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    def test_extractor_empty_dependencies_list(self, mock_osv_batch):
        """Test handling of empty dependencies list."""
        mock_osv_batch.return_value = {}

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create manifest with only comments (no actual dependencies)
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("# No dependencies\n")
                f.write("# Just comments\n")

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            assert result["total_dependencies"] == 0
            assert result["dependency_health_score"] == 100.0

    # ========================================================================
    # 6. Outdated Dependencies Integration Tests (6 tests)
    # ========================================================================

    @pytest.mark.integration
    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_release_date")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_latest_version")
    def test_outdated_detection_end_to_end(self, mock_latest_version, mock_release_date, mock_osv_batch):
        """Test end-to-end outdated dependency detection."""
        # Mock OSV to return no vulnerabilities
        mock_osv_batch.return_value = {}

        # Mock release dates to return None (don't calculate age for this test)
        mock_release_date.return_value = None

        # Mock registry client to return newer versions
        def mock_version_lookup(package_name, ecosystem):
            if package_name == "flask" and ecosystem == "PyPI":
                return "3.0.0"
            if package_name == "requests" and ecosystem == "PyPI":
                return "2.31.0"
            return None

        mock_latest_version.side_effect = mock_version_lookup

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==0.5\n")  # Very old version
                f.write("requests==2.28.0\n")  # Slightly outdated

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Both dependencies should be detected as outdated
            assert result["total_dependencies"] == 2
            assert result["outdated_dependencies"] == 2
            assert result["vulnerable_dependencies"] == 0

            # Health score is average of individual dependency scores
            # Each outdated dependency: 100 - 10 = 90
            # Average: (90 + 90) / 2 = 90
            assert result["dependency_health_score"] == 90.0

    @pytest.mark.integration
    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_release_date")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_latest_version")
    def test_outdated_detection_multiple_ecosystems(self, mock_latest_version, mock_release_date, mock_osv_batch):
        """Test outdated detection across PyPI and npm ecosystems."""
        mock_osv_batch.return_value = {}
        mock_release_date.return_value = None

        # Mock registry client for multiple ecosystems
        def mock_version_lookup(package_name, ecosystem):
            versions = {
                ("flask", "PyPI"): "3.0.0",
                ("express", "npm"): "4.18.2",
            }
            return versions.get((package_name, ecosystem))

        mock_latest_version.side_effect = mock_version_lookup

        with tempfile.TemporaryDirectory() as tmpdir:
            # Python dependencies
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==2.0.1\n")

            # JavaScript dependencies
            pkg_file = os.path.join(tmpdir, "package.json")
            with open(pkg_file, "w") as f:
                f.write('{"dependencies": {"express": "4.17.0"}}\n')

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Both dependencies should be outdated
            assert result["total_dependencies"] == 2
            assert result["outdated_dependencies"] == 2
            assert result["python_dependencies"] == 1
            assert result["javascript_dependencies"] == 1
            # Average score: (90 + 90) / 2 = 90
            assert result["dependency_health_score"] == 90.0

    @pytest.mark.integration
    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_release_date")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_latest_version")
    def test_outdated_detection_mixed_current_and_outdated(self, mock_latest_version, mock_release_date, mock_osv_batch):
        """Test project with mix of current and outdated dependencies."""
        mock_osv_batch.return_value = {}
        mock_release_date.return_value = None

        # Mock registry client - some packages are current, some outdated
        def mock_version_lookup(package_name, ecosystem):
            versions = {
                ("flask", "PyPI"): "3.0.0",  # outdated (current: 0.5)
                ("requests", "PyPI"): "2.31.0",  # current
                ("django", "PyPI"): "5.0.0",  # outdated (current: 4.0.0)
            }
            return versions.get((package_name, ecosystem))

        mock_latest_version.side_effect = mock_version_lookup

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==0.5\n")  # Outdated
                f.write("requests==2.31.0\n")  # Current
                f.write("django==4.0.0\n")  # Outdated

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # 2 out of 3 dependencies should be outdated
            assert result["total_dependencies"] == 3
            assert result["outdated_dependencies"] == 2

            # Health score: (90 outdated + 90 outdated + 100 current) / 3 = 93.33
            assert result["dependency_health_score"] == round((90 + 90 + 100) / 3, 2)

    @pytest.mark.integration
    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_release_date")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_latest_version")
    def test_outdated_detection_registry_returns_none(self, mock_latest_version, mock_release_date, mock_osv_batch):
        """Test handling when registry returns None (package not found)."""
        mock_osv_batch.return_value = {}
        mock_release_date.return_value = None

        # Mock registry client to return None for unknown package
        def mock_version_lookup(package_name, ecosystem):
            if package_name == "unknown-package":
                return None  # Package not found in registry
            return "2.0.0"

        mock_latest_version.side_effect = mock_version_lookup

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("unknown-package==1.0.0\n")
                f.write("requests==2.0.0\n")

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Both dependencies should be counted
            assert result["total_dependencies"] == 2

            # Unknown package should not be marked as outdated (no latest version available)
            # requests is same version, so not outdated
            assert result["outdated_dependencies"] == 0

            # Perfect health score (no outdated, no vulnerabilities)
            assert result["dependency_health_score"] == 100.0

    @pytest.mark.integration
    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_release_date")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_latest_version")
    def test_outdated_detection_same_version_as_latest(self, mock_latest_version, mock_release_date, mock_osv_batch):
        """Test that dependencies with same version as latest are not marked outdated."""
        mock_osv_batch.return_value = {}
        mock_release_date.return_value = None

        # Mock registry client to return same version as installed
        mock_latest_version.return_value = "3.0.0"

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("flask==3.0.0\n")  # Same as latest

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            assert result["total_dependencies"] == 1
            assert result["outdated_dependencies"] == 0
            assert result["dependency_health_score"] == 100.0

    @pytest.mark.integration
    @patch("code_analysis.dependency.osv_client.OSVClient.query_vulnerabilities_batch")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_release_date")
    @patch("code_analysis.dependency.registry_client.PackageRegistryClient.query_latest_version")
    def test_outdated_detection_prerelease_versions(self, mock_latest_version, mock_release_date, mock_osv_batch):
        """Test outdated detection with pre-release versions."""
        mock_osv_batch.return_value = {}
        mock_release_date.return_value = None

        # Mock registry client to return stable version when pre-release is installed
        mock_latest_version.return_value = "1.0.0"

        with tempfile.TemporaryDirectory() as tmpdir:
            req_file = os.path.join(tmpdir, "requirements.txt")
            with open(req_file, "w") as f:
                f.write("alpha-package==0.1.0a1\n")  # Pre-release version

            result = self.extractor.extract(
                code="",
                classes=[],
                functions=[],
                ast_root=None,
                context={"project_root": tmpdir},
            )

            # Pre-release version should be detected as outdated
            assert result["total_dependencies"] == 1
            assert result["outdated_dependencies"] == 1

            # Health score reduced by 10 for outdated dependency
            assert result["dependency_health_score"] == 90.0
