"""
Test module for Halstead metrics calculations.
Tests cover basic and complex code examples, operator variety, and correlations between code complexity and metric values.
"""

from code_analysis.extractors.metrics_extractors.metrics_calculator import (
    calculate_metrics,
)


def test_halstead_metrics_basic():
    """Test Halstead metrics calculation with simple expressions and basic control flow.
    Verifies all metric categories are present and have positive values."""
    code = """
    int a = 1;
    int b = 2;
    int c = a + b;
    if (c > 2) {
        c = c - 1;
    }
    """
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


def test_halstead_metrics_complex():
    """Test Halstead metrics with more complex code.
    Uses a Calculator class with multiple methods to verify metrics increase with complexity.
    """
    code = """
    public class Calculator {
        private int result;

        public Calculator() {
            result = 0;
        }

        public int add(int a, int b) {
            result = a + b;
            return result;
        }

        public int subtract(int a, int b) {
            result = a - b;
            return result;
        }

        public int multiply(int a, int b) {
            result = a * b;
            return result;
        }

        public double divide(int a, int b) {
            if (b == 0) {
                throw new Exception("Division by zero");
            }
            result = a / b;
            return result;
        }

        public int getResult() {
            return result;
        }
    }
    """
    metrics = calculate_metrics(code)

    # Verify all required metrics exist
    assert "halstead_vocabulary" in metrics
    assert "halstead_length" in metrics
    assert "halstead_volume" in metrics
    assert "halstead_difficulty" in metrics
    assert "halstead_effort" in metrics

    # More complexity should result in higher values
    assert metrics["halstead_vocabulary"] > 20
    assert metrics["halstead_length"] > 50
    assert metrics["halstead_volume"] > 300
    # Adjust threshold based on actual implementation
    assert metrics["halstead_difficulty"] > 1.5


def test_halstead_metrics_with_operators():
    """Test Halstead metrics with a comprehensive set of operators.
    Covers arithmetic, comparison, logical, and bitwise operators."""
    code = """
    public void testOperators() {
        int a = 5;
        int b = 10;

        // Testing arithmetic operators
        int sum = a + b;
        int diff = a - b;
        int product = a * b;
        int quotient = a / b;
        int mod = a % b;

        // Testing comparison operators
        bool isEqual = a == b;
        bool isNotEqual = a != b;
        bool isGreater = a > b;
        bool isLess = a < b;
        bool isGreaterOrEqual = a >= b;
        bool isLessOrEqual = a <= b;

        // Testing logical operators
        bool logicalAnd = (a > 0) && (b > 0);
        bool logicalOr = (a > 0) || (b < 0);
        bool logicalNot = !(a == b);

        // Testing bitwise operators
        int bitwiseAnd = a & b;
        int bitwiseOr = a | b;
        int bitwiseXor = a ^ b;
        int bitwiseComplement = ~a;
        int leftShift = a << 2;
        int rightShift = b >> 1;
    }
    """
    metrics = calculate_metrics(code)

    # Check for higher number of unique operators due to diverse operations
    assert metrics["halstead_vocabulary"] >= 25
    assert metrics["halstead_length"] >= 70
    assert metrics["halstead_volume"] >= 400


def test_halstead_empty_code():
    """Test Halstead metrics with minimal code.
    Verifies metrics can handle edge case of nearly empty input."""
    # Since the implementation requires non-empty code, test with minimal code
    minimal_code = "int x;"
    metrics = calculate_metrics(minimal_code)

    assert "halstead_vocabulary" in metrics
    assert "halstead_length" in metrics
    assert "halstead_volume" in metrics
    assert "halstead_difficulty" in metrics
    assert "halstead_effort" in metrics


def test_halstead_correlation():
    """Test the correlation between code complexity and Halstead metrics.
    Compares simple and complex code to verify that metrics increase with complexity."""
    simple_code = """int x = 1 + 2;"""
    simple_metrics = calculate_metrics(simple_code)

    complex_code = """
    public int fibonacci(int n) {
        if (n <= 1) return n;
        int a = 0, b = 1, c = 0;
        for (int i = 2; i <= n; i++) {
            c = a + b;
            a = b;
            b = c;
        }
        return b;
    }
    """
    complex_metrics = calculate_metrics(complex_code)

    # Complex code should have higher Halstead metrics
    assert (
        complex_metrics["halstead_vocabulary"] > simple_metrics["halstead_vocabulary"]
    )
    assert complex_metrics["halstead_length"] > simple_metrics["halstead_length"]
    assert complex_metrics["halstead_volume"] > simple_metrics["halstead_volume"]
    assert (
        complex_metrics["halstead_difficulty"] > simple_metrics["halstead_difficulty"]
    )
    assert complex_metrics["halstead_effort"] > simple_metrics["halstead_effort"]
