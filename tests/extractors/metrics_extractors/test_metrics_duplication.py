from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics

def test_duplication():
    code = '''
    class A {
        void foo() { bar(); }
        void baz() { bar(); }
        void baz() { bar(); }
    }
    '''
    metrics = calculate_metrics(code)
    assert "duplicated_lines" in metrics
    assert "duplication_ratio" in metrics
    assert metrics["duplicated_lines"] > 0
    assert metrics["duplication_ratio"] > 0
