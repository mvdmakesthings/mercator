from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics

def test_halstead_metrics_basic():
    code = '''
    int a = 1;
    int b = 2;
    int c = a + b;
    if (c > 2) {
        c = c - 1;
    }
    '''
    metrics = calculate_metrics(code)
    # Halstead metrics should be present
    assert "halstead_vocabulary" in metrics
    assert "halstead_length" in metrics
    assert "halstead_volume" in metrics
    assert "halstead_difficulty" in metrics
    assert "halstead_effort" in metrics
    # Basic sanity checks
    assert metrics["halstead_vocabulary"] > 0
    assert metrics["halstead_length"] > 0
    assert metrics["halstead_volume"] > 0
    assert metrics["halstead_effort"] > 0
