"""
Test module for dead code detection metrics.
Tests identify unused methods and calculate dead code percentages.
"""

from code_analysis.extractors.metrics_extractors.dead_code import (
    calculate_dead_code_metrics,
)


def test_dead_code_detects_unused():
    """Test detection of methods that are defined but not called.
    Verifies correct counting of uncalled methods in class."""

    code = """
    class Foo {
        void used() {
            unused();
        }
        void unused() {
        }
        void called() {
            used();
        }
    }
    """
    result = calculate_dead_code_metrics(code, ["Foo"])
    # 'unused' is called, so only 'called' is dead (not called by anyone)
    assert result["dead_methods"] == 1
    assert result["percent_dead_methods"] == 33.33


def test_dead_code_all_used():
    """Test with methods that all have references.
    Verifies zero dead code reported when all methods are called."""

    code = """
    class Bar {
        void a() {
            b();
        }
        void b() {
            a();
        }
    }
    """
    result = calculate_dead_code_metrics(code, ["Bar"])
    assert result["dead_methods"] == 0
    assert result["percent_dead_methods"] == 0.0


def test_dead_code_all_dead():
    """Test with methods that are all unused.
    Verifies 100% dead code when no methods are called."""

    code = """
    class Baz {
        void foo() {}
        void bar() {}
    }
    """
    result = calculate_dead_code_metrics(code, ["Baz"])
    assert result["dead_methods"] == 2
    assert result["percent_dead_methods"] == 100.0
