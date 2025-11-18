"""
Dependency Health Metrics Extractor.

Analyzes package dependencies for security vulnerabilities, outdated versions,
and overall dependency health across Python, JavaScript/TypeScript, and Ruby ecosystems.

This extractor:
1. Detects dependency manifest files (requirements.txt, package.json, Gemfile, etc.)
2. Parses dependencies from manifest files
3. Queries OSV (Open Source Vulnerabilities) API for known vulnerabilities
4. Calculates comprehensive health metrics

Metrics Calculated:
------------------
- total_dependencies: Total count of dependencies
- outdated_dependencies: Count of dependencies behind latest version
- vulnerable_dependencies: Count with known CVEs
- critical_vulnerabilities: Count of critical severity vulnerabilities
- high_vulnerabilities: Count of high severity vulnerabilities
- medium_vulnerabilities: Count of medium severity vulnerabilities
- low_vulnerabilities: Count of low severity vulnerabilities
- dependency_health_score: Composite health score (0-100, higher is better)
- python_dependencies: Count of Python packages
- javascript_dependencies: Count of npm packages
- ruby_dependencies: Count of Ruby gems
- avg_dependency_age_months: Average age of dependencies (future)

Example:
    >>> from code_analysis.metrics.extractors.dependency_health import DependencyHealthExtractor
    >>> extractor = DependencyHealthExtractor()
    >>> result = extractor.extract(code="", classes=[], functions=[], ast_root=None,
    ...                            context={"project_root": "/path/to/project"})
    >>> print(result["vulnerable_dependencies"])
    2
    >>> print(result["dependency_health_score"])
    85.0
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from code_analysis.dependency.manifest_parsers import detect_manifest_files, parse_manifest_file
from code_analysis.dependency.models import Dependency, DependencyHealth, PackageEcosystem
from code_analysis.dependency.osv_client import OSVClient
from code_analysis.dependency.registry_client import PackageRegistryClient
from code_analysis.models import ClassInfo, FunctionInfo

logger = logging.getLogger(__name__)


class DependencyHealthExtractor:
    """
    Extracts dependency health metrics from package manifest files.

    Analyzes dependencies for security vulnerabilities and health issues
    using the OSV (Open Source Vulnerabilities) API.

    Dependencies:
    - None (operates independently)

    Usage Example:
        >>> extractor = DependencyHealthExtractor()
        >>> result = extractor.extract(
        ...     code="",
        ...     classes=[],
        ...     functions=[],
        ...     ast_root=None,
        ...     context={"project_root": "/path/to/project"}
        ... )
        >>> print(f"Found {result['vulnerable_dependencies']} vulnerable dependencies")
    """

    name = "dependency_health"
    depends_on: List[str] = []

    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize dependency health extractor.

        Args:
            cache_dir: Optional cache directory for API responses
        """
        self.osv_client = OSVClient(cache_dir=cache_dir)
        self.registry_client = PackageRegistryClient(cache_dir=cache_dir)

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Extract dependency health metrics.

        Args:
            code: Source code string (not used for dependency analysis)
            classes: Extracted class information (not used)
            functions: Extracted function information (not used)
            ast_root: Tree-sitter AST root node (not used)
            context: Context dict containing 'project_root' key

        Returns:
            Dictionary containing dependency health metrics:
            - total_dependencies: Total dependency count
            - outdated_dependencies: Count of outdated packages
            - vulnerable_dependencies: Count with vulnerabilities
            - critical_vulnerabilities: Critical severity count
            - high_vulnerabilities: High severity count
            - medium_vulnerabilities: Medium severity count
            - low_vulnerabilities: Low severity count
            - dependency_health_score: Composite score (0-100)
            - python_dependencies: Python package count
            - javascript_dependencies: npm package count
            - ruby_dependencies: Ruby gem count

        Example:
            >>> result = extractor.extract(
            ...     code="",
            ...     classes=[],
            ...     functions=[],
            ...     context={"project_root": "/my/project"}
            ... )
            >>> print(result["dependency_health_score"])
            78.5
        """
        # Extract project root from context
        if not context or "project_root" not in context:
            logger.warning("No project_root in context, cannot analyze dependencies")
            return self._empty_metrics()

        project_root = context["project_root"]

        try:
            # Step 1: Detect manifest files
            manifest_files = detect_manifest_files(project_root)

            if not manifest_files:
                logger.info(f"No dependency manifest files found in {project_root}")
                return self._empty_metrics()

            # Step 2: Parse dependencies from all manifest files
            all_dependencies = self._parse_all_manifests(manifest_files)

            if not all_dependencies:
                logger.info("No dependencies found in manifest files")
                return self._empty_metrics()

            # Step 3: Query vulnerabilities for all dependencies (batch mode)
            dependency_health = self._analyze_dependencies(all_dependencies)

            # Step 4: Calculate metrics
            metrics = self._calculate_metrics(dependency_health)

            return metrics

        except (OSError, ValueError, TypeError) as e:
            # Catch errors from file operations and dependency parsing:
            # - OSError: File system errors (permission denied, disk full)
            # - ValueError: Invalid manifest format or parsing errors
            # - TypeError: Unexpected data types in manifest parsing
            logger.error(
                f"Failed to analyze dependencies in {project_root}: {e}",
                exc_info=True,
            )
            return self._empty_metrics()

    def _parse_all_manifests(self, manifest_files: List[str]) -> List[Dependency]:
        """
        Parse all detected manifest files and extract dependencies.

        Args:
            manifest_files: List of manifest file paths

        Returns:
            List of all dependencies from all manifests
        """
        all_dependencies = []

        for manifest_path in manifest_files:
            try:
                logger.info(f"Parsing manifest file: {manifest_path}")
                dependencies = parse_manifest_file(manifest_path)
                all_dependencies.extend(dependencies)
                logger.info(
                    f"Found {len(dependencies)} dependencies in {Path(manifest_path).name}"
                )
            except (ValueError, OSError) as e:
                logger.warning(f"Failed to parse {manifest_path}: {e}")
                continue

        # Remove duplicates (same package from multiple manifests)
        unique_deps = {}
        for dep in all_dependencies:
            key = f"{dep.name}@{dep.version}@{dep.ecosystem.value}"
            if key not in unique_deps:
                unique_deps[key] = dep

        return list(unique_deps.values())

    def _analyze_dependencies(
        self, dependencies: List[Dependency]
    ) -> List[DependencyHealth]:
        """
        Analyze dependencies for vulnerabilities and health issues.

        Args:
            dependencies: List of dependencies to analyze

        Returns:
            List of DependencyHealth objects
        """
        # Query vulnerabilities in batch for efficiency
        vulnerability_results = self.osv_client.query_vulnerabilities_batch(dependencies)

        dependency_health_list = []

        for dep in dependencies:
            key = f"{dep.name}@{dep.version}"
            vulnerabilities = vulnerability_results.get(key, [])

            # Query latest version from package registry
            latest_version = self.registry_client.query_latest_version(
                dep.name, dep.ecosystem.value
            )

            # Determine if package is outdated
            is_outdated = False
            if latest_version and dep.version:
                is_outdated = self.registry_client.is_version_outdated(
                    dep.version, latest_version
                )

            health = DependencyHealth(
                dependency=dep,
                latest_version=latest_version,
                is_outdated=is_outdated,
                vulnerabilities=vulnerabilities,
            )

            dependency_health_list.append(health)

            if health.vulnerability_count > 0:
                logger.warning(
                    f"Found {health.vulnerability_count} vulnerabilities in "
                    f"{dep.name}@{dep.version} (score: {health.health_score}/100)"
                )

        return dependency_health_list

    def _calculate_metrics(
        self, dependency_health: List[DependencyHealth]
    ) -> Dict[str, Any]:
        """
        Calculate aggregate dependency health metrics.

        Args:
            dependency_health: List of DependencyHealth objects

        Returns:
            Dictionary of metrics
        """
        # Total dependencies
        total_dependencies = len(dependency_health)

        # Count outdated dependencies
        outdated_dependencies = sum(1 for dh in dependency_health if dh.is_outdated)

        # Count vulnerable dependencies
        vulnerable_dependencies = sum(
            1 for dh in dependency_health if dh.vulnerability_count > 0
        )

        # Count vulnerabilities by severity
        critical_vulnerabilities = sum(dh.critical_count for dh in dependency_health)
        high_vulnerabilities = sum(dh.high_count for dh in dependency_health)
        medium_vulnerabilities = sum(dh.medium_count for dh in dependency_health)
        low_vulnerabilities = sum(dh.low_count for dh in dependency_health)

        # Count dependencies by ecosystem
        python_dependencies = sum(
            1
            for dh in dependency_health
            if dh.dependency.ecosystem == PackageEcosystem.PYPI
        )
        javascript_dependencies = sum(
            1
            for dh in dependency_health
            if dh.dependency.ecosystem == PackageEcosystem.NPM
        )
        ruby_dependencies = sum(
            1
            for dh in dependency_health
            if dh.dependency.ecosystem == PackageEcosystem.RUBYGEMS
        )

        # Calculate composite health score (0-100)
        # Average of individual dependency health scores
        if total_dependencies > 0:
            avg_health_score = sum(dh.health_score for dh in dependency_health) / total_dependencies
        else:
            avg_health_score = 100.0  # No dependencies = perfect score

        # Calculate average dependency age in months
        avg_dependency_age_months = self._calculate_avg_dependency_age(dependency_health)

        return {
            # Dependency counts
            "total_dependencies": total_dependencies,
            "outdated_dependencies": outdated_dependencies,
            "vulnerable_dependencies": vulnerable_dependencies,
            # Vulnerability counts by severity
            "critical_vulnerabilities": critical_vulnerabilities,
            "high_vulnerabilities": high_vulnerabilities,
            "medium_vulnerabilities": medium_vulnerabilities,
            "low_vulnerabilities": low_vulnerabilities,
            # Composite health score
            "dependency_health_score": round(avg_health_score, 2),
            # Dependencies by ecosystem
            "python_dependencies": python_dependencies,
            "javascript_dependencies": javascript_dependencies,
            "ruby_dependencies": ruby_dependencies,
            # Dependency age
            "avg_dependency_age_months": round(avg_dependency_age_months, 1) if avg_dependency_age_months is not None else 0.0,
        }

    def _calculate_avg_dependency_age(
        self, dependency_health: List[DependencyHealth]
    ) -> Optional[float]:
        """
        Calculate average age of dependencies in months.

        Args:
            dependency_health: List of DependencyHealth objects

        Returns:
            Average age in months or None if no release dates available
        """
        from datetime import datetime, timezone

        ages = []
        current_date = datetime.now(timezone.utc)

        for dh in dependency_health:
            dep = dh.dependency
            # Query release date for this specific version
            release_date = self.registry_client.query_release_date(
                dep.name, dep.version, dep.ecosystem.value
            )

            if release_date:
                # Ensure release_date is timezone-aware
                if release_date.tzinfo is None:
                    # If naive, assume UTC
                    release_date = release_date.replace(tzinfo=timezone.utc)

                # Calculate age in months
                age_days = (current_date - release_date).days
                age_months = age_days / 30.44  # Average days per month
                ages.append(age_months)

        if ages:
            return sum(ages) / len(ages)
        return None

    def _empty_metrics(self) -> Dict[str, Any]:
        """
        Return empty metrics structure.

        Returns:
            Dictionary with all metrics set to zero
        """
        return {
            "total_dependencies": 0,
            "outdated_dependencies": 0,
            "vulnerable_dependencies": 0,
            "critical_vulnerabilities": 0,
            "high_vulnerabilities": 0,
            "medium_vulnerabilities": 0,
            "low_vulnerabilities": 0,
            "dependency_health_score": 100.0,  # No dependencies = perfect score
            "python_dependencies": 0,
            "javascript_dependencies": 0,
            "ruby_dependencies": 0,
            "avg_dependency_age_months": 0.0,
        }
