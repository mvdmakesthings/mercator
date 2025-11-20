"""
Tests for DependencyHealthExtractor - NPM/JavaScript dependencies.

This module tests NPM/JavaScript dependency parsing and health analysis:
- package.json parsing
- package-lock.json parsing
- devDependencies handling
- Integration with extractor
"""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch

from code_analysis.dependency.models import PackageEcosystem
from code_analysis.dependency.manifest_parsers import PackageJsonParser
from code_analysis.metrics.extractors.dependency_health import DependencyHealthExtractor


class TestDependencyHealthNPM:
    """Test suite for NPM/JavaScript dependency analysis."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = DependencyHealthExtractor()

    # ========================================================================
    # NPM Manifest Parser Tests (4 tests)
    # ========================================================================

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

    def test_package_lock_json_nested_dependencies(self):
        """Test parsing package-lock.json with nested dependencies."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write('{\n')
            f.write('  "lockfileVersion": 2,\n')
            f.write('  "packages": {\n')
            f.write('    "": {},\n')
            f.write('    "node_modules/@babel/core": {\n')
            f.write('      "version": "7.24.0"\n')
            f.write('    },\n')
            f.write('    "node_modules/@babel/core/node_modules/semver": {\n')
            f.write('      "version": "6.3.0"\n')
            f.write('    },\n')
            f.write('    "node_modules/express": {\n')
            f.write('      "version": "4.18.0"\n')
            f.write('    },\n')
            f.write('    "node_modules/express/node_modules/body-parser": {\n')
            f.write('      "version": "1.20.0"\n')
            f.write('    }\n')
            f.write('  }\n')
            f.write('}\n')
            temp_path = f.name

        try:
            parser = PackageJsonParser()
            deps = parser.parse(temp_path)

            # Should extract 4 dependencies with correct names
            assert len(deps) == 4

            # Check names are correctly extracted (not including "node_modules" in name)
            dep_names = [d.name for d in deps]
            assert "@babel/core" in dep_names
            assert "semver" in dep_names  # NOT "@babel/core/semver"
            assert "express" in dep_names
            assert "body-parser" in dep_names  # NOT "express/body-parser"

            # Verify no malformed names with "node_modules" in them
            for dep in deps:
                assert "node_modules" not in dep.name, f"Malformed package name: {dep.name}"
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
