from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics

def test_dit_and_noc_simple():
    code = '''
    class A {}
    class B : A {}
    class C : B {}
    class D : A {}
    '''
    metrics = calculate_metrics(code)
    # DIT: C -> B -> A = 2, B -> A = 1, D -> A = 1, A = 0; max is 2
    # NOC: A has 2 children (B, D), B has 1 (C), C and D have 0
    assert "max_inheritance_depth" in metrics
    assert "max_inheritance_depth" in metrics
    assert metrics["max_inheritance_depth"] == 2
    assert "max_children" in metrics
    assert metrics["max_children"] == 2
    assert "avg_children" in metrics
    assert metrics["avg_children"] > 0
