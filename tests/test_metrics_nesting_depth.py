import pytest
from code_analysis.extractors.metrics_extractor.nesting_depth import calculate_nesting_depth

def test_nesting_depth_simple():
    code = '''
    class Foo {
        void bar() {
            if (x) {
                for (int i=0; i<10; i++) {
                    while (y) {
                        // do something
                    }
                }
            }
        }
    }
    '''
    result = calculate_nesting_depth(code, ["Foo"])
    assert result["max_nesting_depth"] == 3
    assert result["avg_nesting_depth"] == 3.0

def test_nesting_depth_multiple_methods():
    code = '''
    class Bar {
        void a() {
            if (x) {
                // do
            }
        }
        void b() {
            if (x) {
                for (int i=0; i<10; i++) {
                    // do
                }
            }
        }
    }
    '''
    result = calculate_nesting_depth(code, ["Bar"])
    assert result["max_nesting_depth"] == 2
    assert result["avg_nesting_depth"] == 1.5

def test_nesting_depth_no_control():
    code = '''
    class Baz {
        void foo() {
            int x = 1;
        }
    }
    '''
    result = calculate_nesting_depth(code, ["Baz"])
    assert result["max_nesting_depth"] == 0
    assert result["avg_nesting_depth"] == 0.0
