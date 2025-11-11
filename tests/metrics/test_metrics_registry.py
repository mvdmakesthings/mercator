"""
Tests for MetricsRegistry.

This module tests the registry operations including registration,
retrieval, dependency resolution, and validation.
"""

import pytest

from code_analysis.metrics.registry import MetricsRegistry
from code_analysis.models import ClassInfo, FunctionInfo


class MockExtractorNoDeps:
    """Mock extractor with no dependencies."""

    name = "mock_no_deps"
    depends_on = []

    def extract(self, code, classes, functions, ast_root=None, context=None):
        return {"mock_no_deps": 1}


class MockExtractorWithDeps:
    """Mock extractor with dependencies."""

    name = "mock_with_deps"
    depends_on = ["mock_no_deps"]

    def extract(self, code, classes, functions, ast_root=None, context=None):
        return {"mock_with_deps": 2}


class MockExtractorChainedDeps:
    """Mock extractor with chained dependencies."""

    name = "mock_chained"
    depends_on = ["mock_with_deps"]

    def extract(self, code, classes, functions, ast_root=None, context=None):
        return {"mock_chained": 3}


class InvalidExtractor:
    """Invalid extractor missing required protocol methods."""

    name = "invalid"


class TestMetricsRegistry:
    """Test suite for MetricsRegistry."""

    def setup_method(self):
        """Clear registry before each test."""
        MetricsRegistry.clear()

    def teardown_method(self):
        """Clear registry after each test."""
        MetricsRegistry.clear()

    def test_register_valid_extractor(self):
        """Test registering a valid extractor."""
        extractor = MockExtractorNoDeps()
        MetricsRegistry.register(extractor)

        assert MetricsRegistry.has("mock_no_deps")
        assert MetricsRegistry.get("mock_no_deps") is extractor

    def test_register_duplicate_extractor(self):
        """Test registering extractor with duplicate name logs warning."""
        extractor1 = MockExtractorNoDeps()
        extractor2 = MockExtractorNoDeps()

        MetricsRegistry.register(extractor1)
        MetricsRegistry.register(extractor2)  # Should log warning

        # Second registration should overwrite
        assert MetricsRegistry.has("mock_no_deps")
        assert MetricsRegistry.get("mock_no_deps") is extractor2

    def test_register_invalid_extractor(self):
        """Test registering invalid extractor raises TypeError."""
        extractor = InvalidExtractor()

        with pytest.raises(TypeError, match="does not implement MetricExtractor protocol"):
            MetricsRegistry.register(extractor)

    def test_get_existing_metric(self):
        """Test retrieving an existing metric extractor."""
        extractor = MockExtractorNoDeps()
        MetricsRegistry.register(extractor)

        result = MetricsRegistry.get("mock_no_deps")
        assert result is extractor

    def test_get_nonexistent_metric(self):
        """Test retrieving a non-existent metric returns None."""
        result = MetricsRegistry.get("nonexistent")
        assert result is None

    def test_get_all_extractors(self):
        """Test retrieving all registered extractors."""
        extractor1 = MockExtractorNoDeps()
        extractor2 = MockExtractorWithDeps()

        MetricsRegistry.register(extractor1)
        MetricsRegistry.register(extractor2)

        all_extractors = MetricsRegistry.get_all()
        assert len(all_extractors) == 2
        assert extractor1 in all_extractors
        assert extractor2 in all_extractors

    def test_get_all_when_empty(self):
        """Test get_all returns empty list when registry is empty."""
        all_extractors = MetricsRegistry.get_all()
        assert all_extractors == []

    def test_get_names(self):
        """Test retrieving all metric names."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())

        names = MetricsRegistry.get_names()
        assert len(names) == 2
        assert "mock_no_deps" in names
        assert "mock_with_deps" in names

    def test_has_returns_true_for_existing(self):
        """Test has() returns True for existing metric."""
        MetricsRegistry.register(MockExtractorNoDeps())
        assert MetricsRegistry.has("mock_no_deps") is True

    def test_has_returns_false_for_nonexistent(self):
        """Test has() returns False for non-existent metric."""
        assert MetricsRegistry.has("nonexistent") is False

    def test_unregister_existing_metric(self):
        """Test unregistering an existing metric."""
        MetricsRegistry.register(MockExtractorNoDeps())

        result = MetricsRegistry.unregister("mock_no_deps")
        assert result is True
        assert not MetricsRegistry.has("mock_no_deps")

    def test_unregister_nonexistent_metric(self):
        """Test unregistering a non-existent metric returns False."""
        result = MetricsRegistry.unregister("nonexistent")
        assert result is False

    def test_clear_removes_all_metrics(self):
        """Test clear() removes all registered metrics."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())

        assert len(MetricsRegistry.get_all()) == 2

        MetricsRegistry.clear()

        assert len(MetricsRegistry.get_all()) == 0
        assert not MetricsRegistry.has("mock_no_deps")
        assert not MetricsRegistry.has("mock_with_deps")

    def test_resolve_order_no_dependencies(self):
        """Test resolving order with no dependencies."""
        MetricsRegistry.register(MockExtractorNoDeps())

        order = MetricsRegistry.resolve_order()
        assert order == ["mock_no_deps"]

    def test_resolve_order_simple_chain(self):
        """Test resolving order with simple dependency chain."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())
        MetricsRegistry.register(MockExtractorChainedDeps())

        order = MetricsRegistry.resolve_order()

        # mock_no_deps must come before mock_with_deps
        # mock_with_deps must come before mock_chained
        assert order.index("mock_no_deps") < order.index("mock_with_deps")
        assert order.index("mock_with_deps") < order.index("mock_chained")

    def test_resolve_order_with_unknown_metric(self):
        """Test resolving order with unknown metric raises ValueError."""
        MetricsRegistry.register(MockExtractorNoDeps())

        with pytest.raises(ValueError, match="Unknown metrics"):
            MetricsRegistry.resolve_order(["mock_no_deps", "unknown_metric"])

    def test_resolve_order_circular_dependency(self):
        """Test resolving order with circular dependency raises ValueError."""

        class CircularA:
            name = "circular_a"
            depends_on = ["circular_b"]

            def extract(self, code, classes, functions, ast_root=None, context=None):
                return {}

        class CircularB:
            name = "circular_b"
            depends_on = ["circular_a"]

            def extract(self, code, classes, functions, ast_root=None, context=None):
                return {}

        MetricsRegistry.register(CircularA())
        MetricsRegistry.register(CircularB())

        with pytest.raises(ValueError, match="Circular dependencies detected"):
            MetricsRegistry.resolve_order()

    def test_resolve_order_specific_metrics(self):
        """Test resolving order for specific subset of metrics."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())
        MetricsRegistry.register(MockExtractorChainedDeps())

        # Only request first two metrics
        order = MetricsRegistry.resolve_order(["mock_no_deps", "mock_with_deps"])

        assert len(order) == 2
        assert "mock_chained" not in order
        assert order.index("mock_no_deps") < order.index("mock_with_deps")

    def test_get_dependencies_direct_only(self):
        """Test getting dependencies for metric with only direct deps."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())

        deps = MetricsRegistry.get_dependencies("mock_with_deps")
        assert deps == {"mock_no_deps"}

    def test_get_dependencies_transitive(self):
        """Test getting dependencies includes transitive dependencies."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())
        MetricsRegistry.register(MockExtractorChainedDeps())

        deps = MetricsRegistry.get_dependencies("mock_chained")
        # Should include both direct (mock_with_deps) and transitive (mock_no_deps)
        assert "mock_with_deps" in deps
        assert "mock_no_deps" in deps

    def test_get_dependencies_unknown_metric(self):
        """Test getting dependencies for unknown metric raises ValueError."""
        with pytest.raises(ValueError, match="Unknown metric"):
            MetricsRegistry.get_dependencies("unknown")

    def test_get_dependencies_no_deps(self):
        """Test getting dependencies for metric with no dependencies."""
        MetricsRegistry.register(MockExtractorNoDeps())

        deps = MetricsRegistry.get_dependencies("mock_no_deps")
        assert deps == set()

    def test_get_dependents(self):
        """Test getting metrics that depend on a given metric."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())
        MetricsRegistry.register(MockExtractorChainedDeps())

        dependents = MetricsRegistry.get_dependents("mock_no_deps")
        assert "mock_with_deps" in dependents

    def test_get_dependents_no_dependents(self):
        """Test getting dependents for metric with no dependents."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())

        dependents = MetricsRegistry.get_dependents("mock_with_deps")
        # mock_with_deps has no metrics depending on it (in this setup)
        # Actually mock_chained depends on it, but we didn't register it
        assert dependents == set()

    def test_validate_registry_valid(self):
        """Test validation returns empty list for valid registry."""
        MetricsRegistry.register(MockExtractorNoDeps())
        MetricsRegistry.register(MockExtractorWithDeps())

        warnings = MetricsRegistry.validate_registry()
        assert warnings == []

    def test_validate_registry_missing_dependencies(self):
        """Test validation detects missing dependencies."""
        # Register extractor with deps, but not its dependencies
        MetricsRegistry.register(MockExtractorWithDeps())

        warnings = MetricsRegistry.validate_registry()
        assert len(warnings) > 0
        assert any("unregistered metrics" in w for w in warnings)

    def test_validate_registry_circular_dependencies(self):
        """Test validation detects circular dependencies."""

        class CircularA:
            name = "circular_a"
            depends_on = ["circular_b"]

            def extract(self, code, classes, functions, ast_root=None, context=None):
                return {}

        class CircularB:
            name = "circular_b"
            depends_on = ["circular_a"]

            def extract(self, code, classes, functions, ast_root=None, context=None):
                return {}

        MetricsRegistry.register(CircularA())
        MetricsRegistry.register(CircularB())

        warnings = MetricsRegistry.validate_registry()
        assert len(warnings) > 0
        assert any("Circular dependency" in w for w in warnings)

    def test_registry_persistence_across_operations(self):
        """Test that registry maintains state across multiple operations."""
        extractor = MockExtractorNoDeps()
        MetricsRegistry.register(extractor)

        # Multiple get operations should return same instance
        assert MetricsRegistry.get("mock_no_deps") is extractor
        assert MetricsRegistry.get("mock_no_deps") is extractor

        # Registry should still have the extractor after queries
        assert MetricsRegistry.has("mock_no_deps")
        assert len(MetricsRegistry.get_all()) == 1
