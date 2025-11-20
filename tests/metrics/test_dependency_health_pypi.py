"""
Tests for DependencyHealthExtractor - PyPI/Python dependencies.

This module tests PyPI/Python dependency parsing and health analysis:
- requirements.txt parsing
- pyproject.toml parsing (PEP 621 and Poetry formats)
- uv.lock parsing
- Extras and version constraints handling
- Outdated dependency detection
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from code_analysis.dependency.models import PackageEcosystem
from code_analysis.dependency.manifest_parsers import (
    PyprojectTomlParser,
    RequirementsTxtParser,
    UvLockParser,
)
from code_analysis.metrics.extractors.dependency_health import DependencyHealthExtractor


class TestDependencyHealthPyPI:
    """Test suite for PyPI/Python dependency analysis."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = DependencyHealthExtractor()

    # ========================================================================
    # Python Manifest Parser Tests (9 tests)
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

    # ========================================================================
    # Extractor Integration Tests (3 tests)
    # ========================================================================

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
    # Outdated Dependencies Integration Tests (6 tests)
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
