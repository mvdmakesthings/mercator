import pytest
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
    
def test_no_coupling():
    code = '''
    class A {
        void foo() {}
    }
    class B {
        void bar() {}
    }
    '''
    metrics = calculate_metrics(code)
    assert "max_cbo" in metrics
    assert metrics["max_cbo"] == 0
    assert "avg_cbo" in metrics
    assert metrics["avg_cbo"] == 0

def test_complex_coupling():
    code = '''
    class A {
        B b;
        C c;
        void foo() { 
            b.bar(); 
            c.process();
        }
    }
    class B {
        A a;
        void bar() { a.foo(); }
    }
    class C {
        void process() {}
    }
    class D {
        A a;
        B b;
        C c;
        void run() {
            a.foo();
            b.bar();
            c.process();
        }
    }
    '''
    metrics = calculate_metrics(code)
    assert "max_cbo" in metrics
    assert metrics["max_cbo"] >= 3  # D is coupled to 3 classes
    assert "avg_cbo" in metrics
    assert metrics["avg_cbo"] > 1   # Average should be > 1
