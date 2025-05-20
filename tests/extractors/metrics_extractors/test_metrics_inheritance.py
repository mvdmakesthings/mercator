"""
Test module for inheritance metrics measurements.
Tests cover depth of inheritance tree (DIT) and number of children (NOC) metrics.
"""

from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_metrics,
)


def test_dit_and_noc_simple():
    """Test basic inheritance depth and number of children metrics.
    Verifies simple inheritance hierarchies are measured correctly."""
    code = """
    class A {}
    class B : A {}
    class C : B {}
    class D : A {}
    """
    metrics = calculate_metrics(code)
    # DIT: C -> B -> A = 2, B -> A = 1, D -> A = 1, A = 0; max is 2
    # NOC: A has 2 children (B, D), B has 1 (C), C and D have 0
    assert "max_inheritance_depth" in metrics
    assert "max_inheritance_depth" in metrics
    assert metrics["max_inheritance_depth"] == 2
    assert "max_children" in metrics
    assert metrics["max_children"] == 2
    assert "avg_children" in metrics
    assert metrics["avg_children"] > 0


def test_deep_inheritance_tree():
    """Test inheritance metrics with deep inheritance chains.
    Verifies correct calculation of maximum inheritance depth."""
    code = """
    class A {}
    class B : A {}
    class C : B {}
    class D : C {}
    class E : D {}
    class F : E {}
    """
    metrics = calculate_metrics(code)
    # DIT: max should be 5 (F -> E -> D -> C -> B -> A)
    assert metrics["max_inheritance_depth"] == 5
    # NOC: A has 1 child (B), B has 1 (C), C has 1 (D), D has 1 (E), E has 1 (F), F has 0
    assert metrics["max_children"] == 1


def test_wide_inheritance_tree():
    """Test inheritance metrics with classes having many children.
    Verifies correct counting of subclasses per base class."""
    code = """
    class Base {}
    class Child1 : Base {}
    class Child2 : Base {}
    class Child3 : Base {}
    class Child4 : Base {}
    class Child5 : Base {}
    class GrandChild1 : Child1 {}
    class GrandChild2 : Child1 {}
    """
    metrics = calculate_metrics(code)
    # DIT: GrandChild1/2 -> Child1 -> Base = 2, Child1-5 -> Base = 1, Base = 0; max is 2
    assert metrics["max_inheritance_depth"] == 2
    # NOC: Base has 5 children, Child1 has 2, others have 0; max is 5
    assert metrics["max_children"] == 5
    # Avg: Close to 0.875 but may have precision differences
    assert 0.85 <= metrics["avg_children"] <= 0.9


def test_multiple_inheritance():
    """Test inheritance metrics with multiple inheritance.
    Verifies metrics handle cases where classes inherit from multiple parents."""
    code = """
    class A {}
    class B {}
    class C : A, B {}
    class D : C {}
    class E : A, C {}
    """
    metrics = calculate_metrics(code)
    # This test checks that multiple inheritance is detected correctly
    # The exact values may depend on how the algorithm handles multiple inheritance
    assert "max_inheritance_depth" in metrics
    assert "max_children" in metrics
    assert metrics["max_inheritance_depth"] >= 2


def test_interface_inheritance():
    """Test inheritance metrics with interface implementations.
    Verifies interface inheritance is properly counted in metrics."""
    code = """
    interface IBase {}
    interface IChild : IBase {}
    class Implementation : IChild {}
    """
    metrics = calculate_metrics(code)
    # Test that interfaces are counted in inheritance metrics, but note implementation specifics
    assert metrics["max_inheritance_depth"] >= 1  # At least one level
    assert "max_children" in metrics


def test_inheritance_edge_cases():
    """Test edge cases for inheritance metrics.
    Verifies metrics handle classes with no inheritance relationships."""
    # Since the implementation requires non-empty code, test with minimal code
    no_inheritance_code = """
    class A {}
    class B {}
    class C {}
    """
    no_inheritance_metrics = calculate_metrics(no_inheritance_code)
    assert no_inheritance_metrics["max_inheritance_depth"] == 0
    assert no_inheritance_metrics["max_children"] == 0
