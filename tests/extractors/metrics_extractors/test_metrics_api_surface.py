"""
Test module for API surface area metrics.
Tests measure the public interface size of classes including methods and properties.
"""

from code_analysis.extractors.metrics_extractors.api_surface import (
    calculate_api_surface_area_metrics,
)


def test_api_surface_area_methods_and_properties():
    """Test API surface area calculation with methods and properties.
    Verifies public members are counted in the surface area."""

    code = """
    class Foo {
        public int x;
        private int y;
        public void bar() {}
        void baz() {}
        public string Name { get; set; }
    }
    """
    result = calculate_api_surface_area_metrics(code, ["Foo"])
    assert result["total_api_surface_area"] == 3  # x, bar, Name
    assert result["api_surface_area_per_class"]["Foo"] == 3


def test_api_surface_area_multiple_classes():
    """Test API surface area metrics across multiple classes.
    Verifies per-class and total surface area calculations."""

    code = """
    class A {
        public int a;
        public void foo() {}
    }
    class B {
        public int b;
        void bar() {}
    }
    """
    result = calculate_api_surface_area_metrics(code, ["A", "B"])
    assert result["total_api_surface_area"] == 3
    assert result["api_surface_area_per_class"]["A"] == 2
    assert result["api_surface_area_per_class"]["B"] == 1


def test_api_surface_area_none():
    """Test API surface area with no public members.
    Verifies zero surface area for classes with only private members."""

    code = """
    class C {
        private int x;
        void foo() {}
    }
    """
    result = calculate_api_surface_area_metrics(code, ["C"])
    assert result["total_api_surface_area"] == 0
    assert result["api_surface_area_per_class"]["C"] == 0
