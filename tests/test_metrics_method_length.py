import pytest
from code_analysis.extractors.metrics_extractor.method_length import calculate_method_length_metrics

def test_method_length_basic():
    code = '''
    class Foo {
        void bar() {
            int x = 1;
            x++;
        }
        void baz() {
            int y = 2;
        }
    }
    '''
    result = calculate_method_length_metrics(code, ["Foo"])
    assert result["max_method_length"] == 2
    assert result["min_method_length"] == 1
    assert result["avg_method_length"] == 1.5
    assert result["method_length_per_class"]["Foo"] == 3

def test_method_length_empty():
    code = '''
    class Bar {
        void foo() {}
    }
    '''
    result = calculate_method_length_metrics(code, ["Bar"])
    assert result["max_method_length"] == 0
    assert result["min_method_length"] == 0
    assert result["avg_method_length"] == 0.0
    assert result["method_length_per_class"]["Bar"] == 0
