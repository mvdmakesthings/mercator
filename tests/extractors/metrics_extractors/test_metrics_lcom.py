from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics

def test_lcom_basic():
    code = '''
    class A {
        int x;
        int y;
        void foo() { x = 1; }
        void bar() { y = 2; }
        void baz() { x = 3; y = 4; }
    }
    '''
    metrics = calculate_metrics(code)
    # LCOM should be present and non-negative
    assert "max_lcom" in metrics
    assert metrics["max_lcom"] >= 0
    assert "avg_lcom" in metrics
    assert metrics["avg_lcom"] >= 0
