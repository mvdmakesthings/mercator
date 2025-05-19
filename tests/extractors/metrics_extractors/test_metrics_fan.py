from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics

def test_fan_in_out():
    code = '''
    class A {
        void foo() { bar(); }
        void bar() { baz(); }
        void baz() {}
    }
    class B {
        void qux() { foo(); }
        void foo() {}
    }
    '''
    metrics = calculate_metrics(code)
    assert "max_fan_in" in metrics
    assert "avg_fan_in" in metrics
    assert "max_fan_out" in metrics
    assert "avg_fan_out" in metrics
    assert metrics["max_fan_in"] > 0
    assert metrics["max_fan_out"] > 0
