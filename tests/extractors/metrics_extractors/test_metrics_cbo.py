from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics

def test_coupling_between_objects():
    code = '''
    class A {
        B b;
        void foo() { b.bar(); }
    }
    class B {
        void bar() {}
    }
    class C {
        A a;
        B b;
    }
    '''
    metrics = calculate_metrics(code)
    # CBO: A is coupled to B, C is coupled to A and B, B is not coupled to any
    assert "max_cbo" in metrics
    assert metrics["max_cbo"] >= 1
    assert "avg_cbo" in metrics
    assert metrics["avg_cbo"] > 0
