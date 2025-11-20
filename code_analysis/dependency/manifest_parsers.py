"""
Dependency manifest file parsers.

This module provides parsers for extracting dependencies from various
package manifest formats across multiple ecosystems.

Supported Formats:
    Python:
        - requirements.txt (pip format with version specifiers)
        - pyproject.toml (PEP 621, Poetry, PDM, uv)
        - uv.lock (uv lockfile format)

    JavaScript/TypeScript:
        - package.json (npm, yarn, pnpm)
        - package-lock.json (npm lockfile)

    Ruby:
        - Gemfile (Bundler format)
        - Gemfile.lock (Bundler lockfile)

Usage:
    >>> parser = RequirementsTxtParser()
    >>> dependencies = parser.parse("/path/to/requirements.txt")
    >>> for dep in dependencies:
    ...     print(f"{dep.name}=={dep.version}")
"""

import json
import logging
import re
from pathlib import Path
from typing import Any, List, Optional

from code_analysis.dependency.models import Dependency, PackageEcosystem

logger = logging.getLogger(__name__)


class ManifestParser:
    """
    Base class for manifest file parsers.

    All parsers should inherit from this class and implement the parse() method.
    """

    ecosystem: PackageEcosystem = PackageEcosystem.UNKNOWN

    def parse(self, _manifest_path: str) -> List[Dependency]:
        """
        Parse a manifest file and extract dependencies.

        Args:
            _manifest_path: Path to the manifest file

        Returns:
            List of Dependency objects

        Raises:
            FileNotFoundError: If manifest file doesn't exist
            ValueError: If manifest file is malformed
        """
        raise NotImplementedError("Subclasses must implement parse()")

    def _read_file(self, path: str) -> str:
        """
        Read file contents with error handling.

        Args:
            path: File path to read

        Returns:
            File contents as string

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        file_path = Path(path)
        if not file_path.exists():
            raise FileNotFoundError(f"Manifest file not found: {path}")

        try:
            return file_path.read_text(encoding="utf-8")
        except (OSError, ValueError, UnicodeDecodeError) as e:
            logger.error(f"Failed to read manifest file {path}: {e}", exc_info=True)
            raise ValueError(f"Failed to read manifest file: {e}") from e


class RequirementsTxtParser(ManifestParser):
    """
    Parser for requirements.txt (pip format).

    Parses PEP 508 dependency specifications with version constraints.

    Supported syntax:
        - package==1.2.3 (exact version)
        - package>=1.2.0,<2.0.0 (version range)
        - package[extra1,extra2]>=1.0 (with extras)
        - # comments
        - -e git+https://... (editable installs - skipped)

    Example:
        >>> parser = RequirementsTxtParser()
        >>> deps = parser.parse("requirements.txt")
        >>> print(deps[0].name, deps[0].version)
        flask 2.0.1
    """

    ecosystem = PackageEcosystem.PYPI

    def parse(self, manifest_path: str) -> List[Dependency]:
        """Parse requirements.txt file."""
        content = self._read_file(manifest_path)
        dependencies = []

        for line_num, line in enumerate(content.splitlines(), start=1):
            # Skip empty lines and comments
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            # Skip editable installs, URLs, and other special formats
            if line.startswith(("-e", "git+", "hg+", "svn+", "bzr+", "http:", "https:", "file:")):
                logger.debug(f"Skipping non-package line {line_num}: {line}")
                continue

            try:
                # Use packaging library to parse PEP 508 requirement
                from packaging.requirements import Requirement

                req = Requirement(line)

                # Extract version from specifier set
                # Try to get exact version (==) or first constraint version
                version = self._extract_version_from_specifier(req.specifier)

                if version:
                    dependencies.append(
                        Dependency(
                            name=req.name,
                            version=version,
                            ecosystem=self.ecosystem,
                            manifest_file=manifest_path,
                            is_dev=False,
                            extras=list(req.extras) if req.extras else None,
                        )
                    )
                else:
                    logger.warning(
                        f"Could not extract version from requirement: {line}"
                    )

            except (ValueError, TypeError, AttributeError) as e:
                logger.warning(
                    f"Failed to parse line {line_num} in {manifest_path}: {line} - {e}"
                )
                continue

        return dependencies

    def _extract_version_from_specifier(self, specifier) -> Optional[str]:
        """
        Extract a concrete version from a SpecifierSet.

        Prioritizes == constraints, then falls back to >= constraints.

        Args:
            specifier: packaging.specifiers.SpecifierSet object

        Returns:
            Version string or None if no version can be extracted
        """
        if not specifier:
            return None

        # Try to find exact version (==)
        for spec in specifier:
            if spec.operator == "==":
                return str(spec.version)

        # Fall back to >= version
        for spec in specifier:
            if spec.operator == ">=":
                return str(spec.version)

        # Last resort: take first version from any constraint
        for spec in specifier:
            if hasattr(spec, "version"):
                return str(spec.version)

        return None


class PyprojectTomlParser(ManifestParser):
    """
    Parser for pyproject.toml (PEP 621, Poetry, PDM, uv).

    Supports multiple formats:
    - PEP 621: [project.dependencies]
    - Poetry: [tool.poetry.dependencies]
    - PDM: [tool.pdm.dependencies]

    Example:
        >>> parser = PyprojectTomlParser()
        >>> deps = parser.parse("pyproject.toml")
        >>> print(deps[0].name, deps[0].version)
        requests 2.28.1
    """

    ecosystem = PackageEcosystem.PYPI

    def parse(self, manifest_path: str) -> List[Dependency]:
        """Parse pyproject.toml file."""
        content = self._read_file(manifest_path)
        dependencies = []

        try:
            # Use tomllib (Python 3.11+) or toml library
            try:
                import tomllib
            except ImportError:
                import toml as tomllib  # type: ignore

            # Parse TOML content
            if hasattr(tomllib, "loads"):
                data = tomllib.loads(content)
            else:
                # toml library uses load() instead of loads()
                import io
                data = tomllib.load(io.StringIO(content))  # type: ignore

            # Try PEP 621 format first
            pep621_deps = data.get("project", {}).get("dependencies", [])
            for dep_str in pep621_deps:
                dep = self._parse_pep508_string(dep_str, manifest_path)
                if dep:
                    dependencies.append(dep)

            # Try Poetry format
            poetry_deps = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
            for name, spec in poetry_deps.items():
                if name == "python":  # Skip Python version specifier
                    continue
                dep = self._parse_poetry_dependency(name, spec, manifest_path)
                if dep:
                    dependencies.append(dep)

            # Try PDM format (similar to PEP 621)
            pdm_deps = data.get("tool", {}).get("pdm", {}).get("dependencies", [])
            for dep_str in pdm_deps:
                dep = self._parse_pep508_string(dep_str, manifest_path)
                if dep:
                    dependencies.append(dep)

        except (ValueError, TypeError, AttributeError, ImportError) as e:
            logger.error(
                f"Failed to parse pyproject.toml at {manifest_path}: {e}",
                exc_info=True,
            )
            raise ValueError(f"Invalid pyproject.toml format: {e}") from e

        return dependencies

    def _parse_pep508_string(
        self, dep_str: str, manifest_path: str
    ) -> Optional[Dependency]:
        """Parse PEP 508 dependency string."""
        try:
            from packaging.requirements import Requirement

            req = Requirement(dep_str)
            version = RequirementsTxtParser()._extract_version_from_specifier(
                req.specifier
            )

            if version:
                return Dependency(
                    name=req.name,
                    version=version,
                    ecosystem=self.ecosystem,
                    manifest_file=manifest_path,
                    is_dev=False,
                    extras=list(req.extras) if req.extras else None,
                )
            return None
        except (ValueError, ImportError) as e:
            logger.warning(f"Failed to parse PEP 508 string '{dep_str}': {e}")
            return None

    def _parse_poetry_dependency(
        self, name: str, spec: Any, manifest_path: str
    ) -> Optional[Dependency]:
        """Parse Poetry-format dependency specification."""
        try:
            # Poetry spec can be a string or dict
            if isinstance(spec, str):
                # Simple version string like "^1.0.0" or ">=1.0,<2.0"
                version = self._normalize_poetry_version(spec)
            elif isinstance(spec, dict):
                # Dict with version key
                version = self._normalize_poetry_version(spec.get("version", "*"))
            else:
                logger.warning(f"Unsupported Poetry spec format for {name}: {spec}")
                return None

            if version and version != "*":
                return Dependency(
                    name=name,
                    version=version,
                    ecosystem=self.ecosystem,
                    manifest_file=manifest_path,
                    is_dev=False,
                )
            return None
        except (ValueError, TypeError) as e:
            logger.warning(f"Failed to parse Poetry dependency {name}: {e}")
            return None

    def _normalize_poetry_version(self, version_str: str) -> Optional[str]:
        """
        Normalize Poetry version string to concrete version.

        Poetry uses caret (^) and tilde (~) for version ranges:
        - ^1.2.3 means >=1.2.3,<2.0.0
        - ~1.2.3 means >=1.2.3,<1.3.0

        Args:
            version_str: Poetry version specifier

        Returns:
            Normalized version string (extracts base version)
        """
        if not version_str or version_str == "*":
            return None

        # Remove Poetry-specific operators and extract version
        version_str = version_str.strip()

        # Handle caret (^) and tilde (~) constraints
        if version_str.startswith(("^", "~", ">=", "==", "<", ">")):
            # Extract version number
            match = re.search(r"[\d.]+", version_str)
            if match:
                return match.group(0)

        # If it's already a plain version number, return it
        if re.match(r"^\d+\.\d+", version_str):
            return version_str

        return None


class UvLockParser(ManifestParser):
    """
    Parser for uv.lock (uv lockfile format).

    Parses uv's TOML-based lockfile to extract exact dependency versions.

    Example:
        >>> parser = UvLockParser()
        >>> deps = parser.parse("uv.lock")
        >>> print(deps[0].name, deps[0].version)
        django 4.2.7
    """

    ecosystem = PackageEcosystem.PYPI

    def parse(self, manifest_path: str) -> List[Dependency]:
        """Parse uv.lock file."""
        content = self._read_file(manifest_path)
        dependencies = []

        try:
            # Use tomllib (Python 3.11+) or toml library
            try:
                import tomllib
            except ImportError:
                import toml as tomllib  # type: ignore

            # Parse TOML content
            if hasattr(tomllib, "loads"):
                data = tomllib.loads(content)
            else:
                import io
                data = tomllib.load(io.StringIO(content))  # type: ignore

            # Extract packages from lockfile
            packages = data.get("package", [])

            for pkg in packages:
                name = pkg.get("name")
                version = pkg.get("version")

                if name and version:
                    dependencies.append(
                        Dependency(
                            name=name,
                            version=version,
                            ecosystem=self.ecosystem,
                            manifest_file=manifest_path,
                            is_dev=False,
                        )
                    )

        except (ValueError, TypeError, AttributeError, ImportError) as e:
            logger.error(
                f"Failed to parse uv.lock at {manifest_path}: {e}", exc_info=True
            )
            raise ValueError(f"Invalid uv.lock format: {e}") from e

        return dependencies


class PackageJsonParser(ManifestParser):
    """
    Parser for package.json and package-lock.json (npm format).

    Parses npm package manifests to extract dependency information.

    Example:
        >>> parser = PackageJsonParser()
        >>> deps = parser.parse("package.json")
        >>> print(deps[0].name, deps[0].version)
        express 4.18.0
    """

    ecosystem = PackageEcosystem.NPM

    def parse(self, manifest_path: str) -> List[Dependency]:
        """Parse package.json or package-lock.json file."""
        content = self._read_file(manifest_path)
        dependencies = []

        try:
            data = json.loads(content)

            # Determine if this is package.json or package-lock.json
            if "lockfileVersion" in data:
                # package-lock.json format
                dependencies = self._parse_lockfile(data, manifest_path)
            else:
                # package.json format
                dependencies = self._parse_package_json(data, manifest_path)

        except (json.JSONDecodeError, ValueError) as e:
            logger.error(
                f"Failed to parse package.json at {manifest_path}: {e}", exc_info=True
            )
            raise ValueError(f"Invalid JSON format: {e}") from e

        return dependencies

    def _parse_package_json(self, data: dict, manifest_path: str) -> List[Dependency]:
        """Parse package.json format."""
        dependencies = []

        # Production dependencies
        for name, version_spec in data.get("dependencies", {}).items():
            version = self._extract_npm_version(version_spec)
            if version:
                dependencies.append(
                    Dependency(
                        name=name,
                        version=version,
                        ecosystem=self.ecosystem,
                        manifest_file=manifest_path,
                        is_dev=False,
                    )
                )

        # Development dependencies
        for name, version_spec in data.get("devDependencies", {}).items():
            version = self._extract_npm_version(version_spec)
            if version:
                dependencies.append(
                    Dependency(
                        name=name,
                        version=version,
                        ecosystem=self.ecosystem,
                        manifest_file=manifest_path,
                        is_dev=True,
                    )
                )

        return dependencies

    def _parse_lockfile(self, data: dict, manifest_path: str) -> List[Dependency]:
        """Parse package-lock.json format."""
        dependencies = []

        # package-lock.json v2+ uses "packages" key
        packages = data.get("packages", {})
        for path, pkg in packages.items():
            # Skip root package (empty path)
            if path == "":
                continue

            # Extract package name from path, handling nested node_modules
            # Examples:
            #   "node_modules/express" -> "express"
            #   "node_modules/@babel/core" -> "@babel/core"
            #   "node_modules/@babel/core/node_modules/semver" -> "semver"
            #
            # Strategy: Split by "node_modules/" and take the last element
            # This handles both top-level and nested dependencies correctly
            path_parts = path.split("node_modules/")
            name = path_parts[-1]  # Take the last component after splitting
            version = pkg.get("version")

            if version:
                is_dev = pkg.get("dev", False)
                dependencies.append(
                    Dependency(
                        name=name,
                        version=version,
                        ecosystem=self.ecosystem,
                        manifest_file=manifest_path,
                        is_dev=is_dev,
                    )
                )

        return dependencies

    def _extract_npm_version(self, version_spec: str) -> Optional[str]:
        """
        Extract concrete version from npm version specifier.

        npm uses semantic versioning with prefixes:
        - ^1.2.3 means >=1.2.3,<2.0.0
        - ~1.2.3 means >=1.2.3,<1.3.0
        - 1.2.3 is exact version

        Args:
            version_spec: npm version specifier

        Returns:
            Base version string
        """
        if not version_spec:
            return None

        # Remove npm-specific prefixes
        version_spec = version_spec.strip()

        # Handle special keywords
        if version_spec in ("latest", "*", ""):
            return None

        # Skip URLs and git references
        if any(version_spec.startswith(prefix) for prefix in ("http:", "https:", "git+", "file:")):
            return None

        # Extract version number
        match = re.search(r"(\d+\.\d+\.\d+)", version_spec)
        if match:
            return match.group(1)

        return None


def detect_manifest_files(project_root: str) -> List[str]:
    """
    Detect dependency manifest files in a project directory.

    Args:
        project_root: Path to project root directory

    Returns:
        List of manifest file paths found

    Example:
        >>> manifests = detect_manifest_files("/path/to/project")
        >>> print(manifests)
        ['requirements.txt', 'package.json']
    """
    root_path = Path(project_root)
    if not root_path.is_dir():
        logger.warning(f"Project root is not a directory: {project_root}")
        return []

    # Manifest file patterns to search for
    manifest_patterns = {
        "requirements.txt": RequirementsTxtParser,
        "pyproject.toml": PyprojectTomlParser,
        "uv.lock": UvLockParser,
        "package.json": PackageJsonParser,
        "package-lock.json": PackageJsonParser,
        # Ruby parsers will be added when gemfileparser2 is available
        # "Gemfile": GemfileParser,
        # "Gemfile.lock": GemfileLockParser,
    }

    found_manifests = []

    for filename in manifest_patterns.keys():
        manifest_path = root_path / filename
        if manifest_path.exists():
            found_manifests.append(str(manifest_path))
            logger.info(f"Found manifest file: {manifest_path}")

    return found_manifests


def parse_manifest_file(manifest_path: str) -> List[Dependency]:
    """
    Auto-detect and parse a dependency manifest file.

    Args:
        manifest_path: Path to manifest file

    Returns:
        List of dependencies

    Raises:
        ValueError: If manifest format is not supported

    Example:
        >>> deps = parse_manifest_file("requirements.txt")
        >>> for dep in deps:
        ...     print(f"{dep.name}=={dep.version}")
    """
    manifest_file = Path(manifest_path)
    filename = manifest_file.name

    # Select appropriate parser based on filename
    parser: ManifestParser
    if filename == "requirements.txt":
        parser = RequirementsTxtParser()
    elif filename == "pyproject.toml":
        parser = PyprojectTomlParser()
    elif filename == "uv.lock":
        parser = UvLockParser()
    elif filename in ("package.json", "package-lock.json"):
        parser = PackageJsonParser()
    else:
        raise ValueError(f"Unsupported manifest file format: {filename}")

    return parser.parse(manifest_path)
