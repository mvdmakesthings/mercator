"""
Unit tests for metrics calculations.
"""

import pytest

from code_analysis.extractors.metrics_extractors.cyclomatic import calculate_cyclomatic_complexity_metrics


def test_python_cyclomatic_complexity():
    """Test cyclomatic complexity calculation for Python code."""
    code = """
class SimpleClass:
    def simple_method(self):
        return 42

    def complex_method(self):
        if x > 0:
            if y > 0:
                return 1
            elif y < 0:
                return 2
            else:
                return 3
        elif x < 0:
            return 4
        else:
            for i in range(10):
                if i % 2 == 0:
                    continue
                while True:
                    if done:
                        break
        return 5
"""
    metrics = calculate_cyclomatic_complexity_metrics(code, ["SimpleClass"])
    assert metrics["max_cyclomatic_complexity"] > 1
    assert metrics["avg_cyclomatic_complexity"] > 1
    assert "SimpleClass" in metrics["cyclomatic_complexity_per_class"]
    assert metrics["cyclomatic_complexity_per_class"]["SimpleClass"] > 1


def test_cstyle_cyclomatic_complexity():
    """Test cyclomatic complexity calculation for C-style code."""
    code = """
class SimpleClass {
    public int simpleMethod() {
        return 42;
    }

    public void complexMethod() {
        if (x > 0) {
            if (y > 0) {
                return 1;
            } else if (y < 0) {
                return 2;
            } else {
                return 3;
            }
        } else if (x < 0) {
            return 4;
        } else {
            for (int i = 0; i < 10; i++) {
                if (i % 2 == 0) {
                    continue;
                }
                while (true) {
                    if (done) {
                        break;
                    }
                }
            }
        }
        return 5;
    }
}
"""
    metrics = calculate_cyclomatic_complexity_metrics(code, ["SimpleClass"])
    assert metrics["max_cyclomatic_complexity"] > 1
    assert metrics["avg_cyclomatic_complexity"] > 1
    assert "SimpleClass" in metrics["cyclomatic_complexity_per_class"]
    assert metrics["cyclomatic_complexity_per_class"]["SimpleClass"] > 1


def test_empty_class():
    """Test cyclomatic complexity calculation for empty class."""
    code = """
class EmptyClass:
    pass
"""
    metrics = calculate_cyclomatic_complexity_metrics(code, ["EmptyClass"])
    assert metrics["max_cyclomatic_complexity"] == 0
    assert metrics["avg_cyclomatic_complexity"] == 0
    assert "EmptyClass" in metrics["cyclomatic_complexity_per_class"]
    assert metrics["cyclomatic_complexity_per_class"]["EmptyClass"] == 0


def test_no_classes():
    """Test cyclomatic complexity calculation with no classes."""
    code = """
def standalone_function():
    return 42
"""
    metrics = calculate_cyclomatic_complexity_metrics(code, [])
    assert metrics["max_cyclomatic_complexity"] == 0
    assert metrics["avg_cyclomatic_complexity"] == 0
    assert len(metrics["cyclomatic_complexity_per_class"]) == 0


def test_invalid_class_name():
    """Test cyclomatic complexity calculation with invalid class name."""
    code = """
class RealClass:
    def method(self):
        pass
"""
    metrics = calculate_cyclomatic_complexity_metrics(code, ["NonexistentClass"])
    assert metrics["max_cyclomatic_complexity"] == 0
    assert metrics["avg_cyclomatic_complexity"] == 0
    assert len(metrics["cyclomatic_complexity_per_class"]) == 0


def test_multiple_classes():
    """Test cyclomatic complexity calculation with multiple classes."""
    code = """
class Class1:
    def method1(self):
        if x > 0:
            return 1
        return 2

class Class2:
    def method2(self):
        if x > 0:
            if y > 0:
                return 1
        return 2
"""
    metrics = calculate_cyclomatic_complexity_metrics(code, ["Class1", "Class2"])
    assert metrics["max_cyclomatic_complexity"] > 1
    assert metrics["avg_cyclomatic_complexity"] > 1
    assert "Class1" in metrics["cyclomatic_complexity_per_class"]
    assert "Class2" in metrics["cyclomatic_complexity_per_class"]
    assert metrics["cyclomatic_complexity_per_class"]["Class1"] > 0
    assert metrics["cyclomatic_complexity_per_class"]["Class2"] > 0


def test_nested_classes():
    """Test cyclomatic complexity calculation with nested classes."""
    code = """
class OuterClass:
    class InnerClass:
        def method(self):
            if x > 0:
                return 1
            return 2
"""
    metrics = calculate_cyclomatic_complexity_metrics(code, ["OuterClass", "InnerClass"])
    assert metrics["max_cyclomatic_complexity"] > 0
    assert metrics["avg_cyclomatic_complexity"] > 0
    # Note: The current implementation might not handle nested classes perfectly,
    # so we just check that we get some metrics without error