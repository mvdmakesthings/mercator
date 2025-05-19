from code_analysis.extractors.metrics_extractors.cyclomatic import calculate_cyclomatic_complexity_metrics

def test_cyclomatic_simple():
    code = '''
    class Foo {
        void bar() {
            if (x) {}
            for (int i=0; i<10; i++) {}
        }
    }
    '''
    result = calculate_cyclomatic_complexity_metrics(code, ["Foo"])
    assert result["max_cyclomatic_complexity"] == 3
    assert result["avg_cyclomatic_complexity"] == 3.0
    assert result["cyclomatic_complexity_per_class"]["Foo"] == 3

def test_cyclomatic_multiple_methods():
    code = '''
    class Bar {
        void a() {
            if (x) {}
        }
        void b() {
            if (x) {}
            while (y) {}
        }
    }
    '''
    result = calculate_cyclomatic_complexity_metrics(code, ["Bar"])
    assert result["max_cyclomatic_complexity"] == 3
    assert result["avg_cyclomatic_complexity"] == 2.5
    assert result["cyclomatic_complexity_per_class"]["Bar"] == 5

def test_cyclomatic_none():
    code = '''
    class Baz {
        void foo() {}
    }
    '''
    result = calculate_cyclomatic_complexity_metrics(code, ["Baz"])
    assert result["max_cyclomatic_complexity"] == 1
    assert result["avg_cyclomatic_complexity"] == 1.0
    assert result["cyclomatic_complexity_per_class"]["Baz"] == 1
