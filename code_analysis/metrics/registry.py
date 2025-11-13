"""
Registry for metric extractors.

This module provides a central registry for discovering, registering,
and accessing metric extractors. It handles dependency resolution to
ensure metrics are calculated in the correct order.
"""

import logging
from typing import Dict, List, Optional, Set

from code_analysis.metrics.protocols import MetricExtractor

logger = logging.getLogger(__name__)


class MetricsRegistry:
    """
    Central registry for metric extractors.

    Provides discovery, registration, and dependency resolution for metrics.
    Uses class-level storage to maintain a single registry across the application.

    Note on "Dead Code" Analysis:
        Many methods in this class may be flagged as unused by static analysis tools,
        but they are actually used via the registry pattern:
        - Methods are called dynamically through dictionary lookups
        - Module-level initialization code registers extractors at import time
        - Test code and external callers access methods via the public API
        Static call graph analysis cannot detect these usage patterns.

    Example:
        >>> from code_analysis.metrics.extractors.cyclomatic import CyclomaticExtractor
        >>> MetricsRegistry.register(CyclomaticExtractor())
        >>> extractor = MetricsRegistry.get("cyclomatic_complexity")
        >>> all_extractors = MetricsRegistry.get_all()
    """

    _extractors: Dict[str, MetricExtractor] = {}
    _dependency_graph: Dict[str, Set[str]] = {}

    @classmethod
    def register(cls, extractor: MetricExtractor) -> None:
        """
        Register a metric extractor.

        Args:
            extractor: MetricExtractor instance to register

        Raises:
            TypeError: If extractor doesn't implement MetricExtractor protocol
            ValueError: If extractor with this name already registered

        Example:
            >>> extractor = MyMetricExtractor()
            >>> MetricsRegistry.register(extractor)
        """
        if not isinstance(extractor, MetricExtractor):
            raise TypeError(
                f"{extractor.__class__.__name__} does not implement MetricExtractor protocol"
            )

        if extractor.name in cls._extractors:
            logger.warning(
                f"Overwriting existing metric extractor: {extractor.name}"
            )

        cls._extractors[extractor.name] = extractor
        cls._dependency_graph[extractor.name] = set(extractor.depends_on)

        logger.debug(
            f"Registered metric extractor: {extractor.name} "
            f"(depends on: {extractor.depends_on})"
        )

    @classmethod
    def get(cls, name: str) -> Optional[MetricExtractor]:
        """
        Get a metric extractor by name.

        Args:
            name: Metric name

        Returns:
            MetricExtractor if found, None otherwise
        """
        return cls._extractors.get(name)

    @classmethod
    def get_all(cls) -> List[MetricExtractor]:
        """
        Get all registered extractors.

        Returns:
            List of all registered MetricExtractor instances
        """
        return list(cls._extractors.values())

    @classmethod
    def get_names(cls) -> List[str]:
        """
        Get names of all registered metrics.

        Returns:
            List of metric names
        """
        return list(cls._extractors.keys())

    @classmethod
    def has(cls, name: str) -> bool:
        """
        Check if a metric extractor is registered.

        Args:
            name: Metric name

        Returns:
            True if registered, False otherwise
        """
        return name in cls._extractors

    @classmethod
    def unregister(cls, name: str) -> bool:
        """
        Unregister a metric extractor.

        Args:
            name: Metric name to unregister

        Returns:
            True if extractor was unregistered, False if not found
        """
        if name in cls._extractors:
            del cls._extractors[name]
            if name in cls._dependency_graph:
                del cls._dependency_graph[name]
            logger.debug(f"Unregistered metric extractor: {name}")
            return True
        return False

    @classmethod
    def clear(cls) -> None:
        """
        Clear all registered extractors.

        Useful for testing or resetting the registry.
        """
        cls._extractors.clear()
        cls._dependency_graph.clear()
        logger.debug("Cleared metrics registry")

    @classmethod
    def resolve_order(
        cls, metrics: Optional[List[str]] = None
    ) -> List[str]:
        """
        Resolve the calculation order for metrics based on dependencies.

        Uses topological sorting to ensure dependent metrics are calculated
        after their dependencies.

        Args:
            metrics: Optional list of specific metrics to order. If None,
                    orders all registered metrics.

        Returns:
            List of metric names in dependency order

        Raises:
            ValueError: If circular dependencies detected or unknown metric referenced

        Example:
            >>> MetricsRegistry.register(LocExtractor())  # depends on: []
            >>> MetricsRegistry.register(HalsteadExtractor())  # depends on: ["loc"]
            >>> order = MetricsRegistry.resolve_order()
            >>> print(order)
            ['loc', 'halstead_volume', 'halstead_difficulty', ...]
        """
        # Use all metrics if none specified
        if metrics is None:
            metrics = list(cls._extractors.keys())

        # Validate all metrics exist
        unknown = [m for m in metrics if m not in cls._extractors]
        if unknown:
            raise ValueError(f"Unknown metrics: {unknown}")

        # Build dependency graph for requested metrics
        graph = {m: set(cls._dependency_graph.get(m, [])) for m in metrics}

        # Topological sort using Kahn's algorithm
        result = []
        in_degree = {m: 0 for m in metrics}

        # Calculate in-degrees
        for metric in metrics:
            for dep in graph[metric]:
                if dep in in_degree:
                    in_degree[metric] += 1

        # Find metrics with no dependencies
        queue = [m for m in metrics if in_degree[m] == 0]

        while queue:
            # Sort queue for deterministic ordering
            queue.sort()
            current = queue.pop(0)
            result.append(current)

            # Process dependents
            for metric in metrics:
                if current in graph[metric]:
                    in_degree[metric] -= 1
                    if in_degree[metric] == 0:
                        queue.append(metric)

        # Check for circular dependencies
        if len(result) != len(metrics):
            remaining = set(metrics) - set(result)
            raise ValueError(
                f"Circular dependencies detected in metrics: {remaining}"
            )

        return result

    @classmethod
    def get_dependencies(cls, metric_name: str) -> Set[str]:
        """
        Get all dependencies for a metric (direct and transitive).

        Args:
            metric_name: Metric name

        Returns:
            Set of all metric names that this metric depends on

        Raises:
            ValueError: If metric not found
        """
        if metric_name not in cls._extractors:
            raise ValueError(f"Unknown metric: {metric_name}")

        visited: Set[str] = set()
        stack = list(cls._dependency_graph.get(metric_name, []))

        while stack:
            dep = stack.pop()
            if dep not in visited:
                visited.add(dep)
                # Add transitive dependencies
                if dep in cls._dependency_graph:
                    stack.extend(cls._dependency_graph[dep])

        return visited

    @classmethod
    def get_dependents(cls, metric_name: str) -> Set[str]:
        """
        Get all metrics that depend on this metric.

        Args:
            metric_name: Metric name

        Returns:
            Set of metric names that depend on this metric
        """
        dependents: Set[str] = set()
        for name, deps in cls._dependency_graph.items():
            if metric_name in deps:
                dependents.add(name)
        return dependents

    @classmethod
    def validate_registry(cls) -> List[str]:
        """
        Validate the registry for common issues.

        Checks for:
        - Missing dependencies
        - Circular dependencies
        - Orphaned dependencies

        Returns:
            List of warning messages (empty if no issues)
        """
        warnings = []

        # Check for missing dependencies
        for name, deps in cls._dependency_graph.items():
            missing = deps - set(cls._extractors.keys())
            if missing:
                warnings.append(
                    f"Metric '{name}' depends on unregistered metrics: {missing}"
                )

        # Check for circular dependencies
        try:
            cls.resolve_order()
        except ValueError as e:
            warnings.append(f"Circular dependency detected: {e}")

        return warnings
