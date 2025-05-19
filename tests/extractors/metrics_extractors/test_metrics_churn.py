from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics

def test_code_churn_single_version():
    code = '''
    class A {
        void foo() { bar(); }
        void bar() { baz(); }
        void baz() {}
    }
    '''
    metrics = calculate_metrics(code)
    assert "code_churn" in metrics
    assert metrics["code_churn"] == 5  # 5 non-empty lines

def test_code_churn_diff():
    code1 = '''
    class A {
        void foo() { bar(); }
        void bar() { baz(); }
    }
    '''
    code2 = '''
    class A {
        void foo() { bar(); }
        void bar() { baz(); }
        void baz() {}
    }
    '''
    from code_analysis.extractors.metrics_extractors.churn import calculate_code_churn_metrics
    metrics = calculate_code_churn_metrics(code2, previous_code=code1)
    assert metrics["lines_added"] > 0
    assert metrics["code_churn"] > 0
