"""
Tests for FanInOutExtractor.

This module tests fan-in and fan-out metric calculation, which measures
method call dependencies and coupling.
"""

import pytest

from code_analysis.metrics.extractors.fan_in_out import FanInOutExtractor


class TestFanInOutExtractor:
    """Test suite for FanInOutExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = FanInOutExtractor()

    # Test: Basic Scenarios
    def test_extract_empty_code(self):
        """Test extraction with no methods (empty call graph)."""
        context = {
            "call_graph": {},
            "reverse_call_graph": {},
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result["max_fan_in"] == 0
        assert result["avg_fan_in"] == 0.0
        assert result["max_fan_out"] == 0
        assert result["avg_fan_out"] == 0.0

    def test_extract_single_method_no_calls(self):
        """Test single method with no calls (fan-in=0, fan-out=0)."""
        call_graph = {
            "ClassA.MethodA": [],
        }
        reverse_graph = {}
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["max_fan_in"] == 0
        assert result["avg_fan_in"] == 0.0
        assert result["max_fan_out"] == 0
        assert result["avg_fan_out"] == 0.0

    def test_extract_no_context(self):
        """Test extraction with no context provided."""
        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=None
        )

        assert result["max_fan_in"] == 0
        assert result["avg_fan_in"] == 0.0
        assert result["max_fan_out"] == 0
        assert result["avg_fan_out"] == 0.0

    def test_extract_empty_call_graph_in_context(self):
        """Test extraction with empty call graph in context."""
        context = {
            "call_graph": {},
            "reverse_call_graph": {},
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["max_fan_in"] == 0
        assert result["avg_fan_in"] == 0.0
        assert result["max_fan_out"] == 0
        assert result["avg_fan_out"] == 0.0

    def test_extract_context_missing_graphs(self):
        """Test extraction with context missing call graphs."""
        context = {}

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["max_fan_in"] == 0
        assert result["avg_fan_in"] == 0.0
        assert result["max_fan_out"] == 0
        assert result["avg_fan_out"] == 0.0

    # Test: Fan-Out Scenarios
    def test_extract_simple_fan_out(self):
        """Test simple fan-out: A calls B and C (fan-out=2)."""
        call_graph = {
            "ClassA.MethodA": ["MethodB", "MethodC"],
            "ClassA.MethodB": [],
            "ClassA.MethodC": [],
        }
        reverse_graph = {
            "MethodB": ["ClassA.MethodA"],
            "MethodC": ["ClassA.MethodA"],
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["max_fan_out"] == 2
        assert result["avg_fan_out"] == pytest.approx(0.67, rel=0.01)

    def test_extract_max_fan_out(self):
        """Test maximum fan-out calculation with multiple methods."""
        call_graph = {
            "ClassA.MethodA": ["MethodB", "MethodC", "MethodD", "MethodE"],  # fan-out=4
            "ClassA.MethodB": ["MethodC"],  # fan-out=1
            "ClassA.MethodC": [],  # fan-out=0
            "ClassA.MethodD": [],  # fan-out=0
            "ClassA.MethodE": [],  # fan-out=0
        }
        reverse_graph = {
            "MethodB": ["ClassA.MethodA"],
            "MethodC": ["ClassA.MethodA", "ClassA.MethodB"],
            "MethodD": ["ClassA.MethodA"],
            "MethodE": ["ClassA.MethodA"],
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["max_fan_out"] == 4
        assert result["avg_fan_out"] == 1.0  # (4+1+0+0+0)/5

    def test_extract_avg_fan_out(self):
        """Test average fan-out calculation."""
        call_graph = {
            "ClassA.Method1": ["MethodB", "MethodC"],  # fan-out=2
            "ClassA.Method2": ["MethodB"],  # fan-out=1
            "ClassA.Method3": ["MethodB", "MethodC", "MethodD"],  # fan-out=3
        }
        reverse_graph = {
            "MethodB": ["ClassA.Method1", "ClassA.Method2", "ClassA.Method3"],
            "MethodC": ["ClassA.Method1", "ClassA.Method3"],
            "MethodD": ["ClassA.Method3"],
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["avg_fan_out"] == 2.0  # (2+1+3)/3

    # Test: Fan-In Scenarios
    def test_extract_simple_fan_in(self):
        """Test simple fan-in: A and B both call C (fan-in for C=2)."""
        call_graph = {
            "ClassA.MethodA": ["MethodC"],
            "ClassA.MethodB": ["MethodC"],
            "ClassA.MethodC": [],
        }
        reverse_graph = {
            "ClassA.MethodC": ["ClassA.MethodA", "ClassA.MethodB"],
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["max_fan_in"] == 2
        assert result["avg_fan_in"] == pytest.approx(0.67, rel=0.01)

    def test_extract_max_fan_in(self):
        """Test maximum fan-in calculation with multiple callers."""
        call_graph = {
            "ClassA.Method1": ["MethodCommon"],
            "ClassA.Method2": ["MethodCommon"],
            "ClassA.Method3": ["MethodCommon"],
            "ClassA.Method4": ["MethodCommon"],
            "ClassA.MethodCommon": [],
        }
        reverse_graph = {
            "ClassA.MethodCommon": ["ClassA.Method1", "ClassA.Method2", "ClassA.Method3", "ClassA.Method4"],
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["max_fan_in"] == 4
        assert result["avg_fan_in"] == 0.8  # (0+0+0+0+4)/5

    def test_extract_avg_fan_in(self):
        """Test average fan-in calculation."""
        call_graph = {
            "ClassA.MethodA": ["MethodB", "MethodC"],
            "ClassA.MethodB": ["MethodC"],
            "ClassA.MethodC": [],
        }
        reverse_graph = {
            "ClassA.MethodB": ["ClassA.MethodA"],  # fan-in=1
            "ClassA.MethodC": ["ClassA.MethodA", "ClassA.MethodB"],  # fan-in=2
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["avg_fan_in"] == 1.0  # (0+1+2)/3

    # Test: Combined Fan-In and Fan-Out
    def test_extract_fan_in_and_fan_out_together(self):
        """Test fan-in and fan-out calculated together."""
        call_graph = {
            "ClassA.MethodA": ["MethodB"],  # fan-out=1
            "ClassA.MethodB": ["MethodC"],  # fan-out=1
            "ClassA.MethodC": [],  # fan-out=0
        }
        reverse_graph = {
            "ClassA.MethodB": ["ClassA.MethodA"],  # fan-in=1
            "ClassA.MethodC": ["ClassA.MethodB"],  # fan-in=1
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        # Fan-out: 1, 1, 0 -> max=1, avg=0.67
        assert result["max_fan_out"] == 1
        assert result["avg_fan_out"] == pytest.approx(0.67, rel=0.01)
        # Fan-in: 0, 1, 1 -> max=1, avg=0.67
        assert result["max_fan_in"] == 1
        assert result["avg_fan_in"] == pytest.approx(0.67, rel=0.01)

    def test_extract_multiple_methods_various_patterns(self):
        """Test multiple methods with various fan-in/fan-out patterns."""
        call_graph = {
            "ClassA.Entry": ["MethodA", "MethodB"],  # fan-out=2
            "ClassA.MethodA": ["Utility"],  # fan-out=1
            "ClassA.MethodB": ["Utility"],  # fan-out=1
            "ClassA.Utility": [],  # fan-out=0
            "ClassA.Unused": [],  # fan-out=0
        }
        reverse_graph = {
            "ClassA.MethodA": ["ClassA.Entry"],  # fan-in=1
            "ClassA.MethodB": ["ClassA.Entry"],  # fan-in=1
            "ClassA.Utility": ["ClassA.MethodA", "ClassA.MethodB"],  # fan-in=2
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        # Fan-out: 2, 1, 1, 0, 0 -> max=2, avg=0.8
        assert result["max_fan_out"] == 2
        assert result["avg_fan_out"] == 0.8
        # Fan-in: 0, 1, 1, 2, 0 -> max=2, avg=0.8
        assert result["max_fan_in"] == 2
        assert result["avg_fan_in"] == 0.8

    # Test: Edge Cases
    def test_extract_recursive_calls(self):
        """Test method that calls itself (recursive)."""
        call_graph = {
            "ClassA.Recursive": ["Recursive"],  # calls itself
            "ClassA.Other": [],
        }
        reverse_graph = {
            "ClassA.Recursive": ["ClassA.Recursive"],  # called by itself
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        # Fan-out: 1, 0 -> max=1, avg=0.5
        assert result["max_fan_out"] == 1
        assert result["avg_fan_out"] == 0.5
        # Fan-in: 1, 0 -> max=1, avg=0.5
        assert result["max_fan_in"] == 1
        assert result["avg_fan_in"] == 0.5

    def test_extract_transitive_calls(self):
        """Test transitive calls (A→B→C)."""
        call_graph = {
            "ClassA.MethodA": ["MethodB"],  # A calls B
            "ClassA.MethodB": ["MethodC"],  # B calls C
            "ClassA.MethodC": [],  # C calls nothing
        }
        reverse_graph = {
            "ClassA.MethodB": ["ClassA.MethodA"],
            "ClassA.MethodC": ["ClassA.MethodB"],
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        # Each method calls exactly one other (or nothing)
        assert result["max_fan_out"] == 1
        assert result["avg_fan_out"] == pytest.approx(0.67, rel=0.01)
        # Each method is called by exactly one other (or nothing)
        assert result["max_fan_in"] == 1
        assert result["avg_fan_in"] == pytest.approx(0.67, rel=0.01)

    def test_extract_complex_call_patterns(self):
        """Test complex call patterns with multiple relationships."""
        call_graph = {
            "ClassA.Main": ["Init", "Process", "Cleanup"],  # fan-out=3
            "ClassA.Init": ["LoadConfig", "Validate"],  # fan-out=2
            "ClassA.Process": ["Transform", "Validate"],  # fan-out=2
            "ClassA.Cleanup": ["Transform"],  # fan-out=1
            "ClassA.LoadConfig": [],  # fan-out=0
            "ClassA.Validate": [],  # fan-out=0
            "ClassA.Transform": [],  # fan-out=0
        }
        reverse_graph = {
            "ClassA.Init": ["ClassA.Main"],  # fan-in=1
            "ClassA.Process": ["ClassA.Main"],  # fan-in=1
            "ClassA.Cleanup": ["ClassA.Main"],  # fan-in=1
            "ClassA.LoadConfig": ["ClassA.Init"],  # fan-in=1
            "ClassA.Validate": ["ClassA.Init", "ClassA.Process"],  # fan-in=2
            "ClassA.Transform": ["ClassA.Process", "ClassA.Cleanup"],  # fan-in=2
        }
        context = {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_graph,
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        # Fan-out: 3, 2, 2, 1, 0, 0, 0 -> max=3, avg≈1.14
        assert result["max_fan_out"] == 3
        assert result["avg_fan_out"] == pytest.approx(1.14, rel=0.01)
        # Fan-in: 0, 1, 1, 1, 1, 2, 2 -> max=2, avg≈1.14
        assert result["max_fan_in"] == 2
        assert result["avg_fan_in"] == pytest.approx(1.14, rel=0.01)

    # Test: Dependency Attribute
    def test_depends_on_call_graph(self):
        """Test that extractor declares dependency on call_graph."""
        assert "call_graph" in self.extractor.depends_on
        assert len(self.extractor.depends_on) == 1

    def test_extractor_name(self):
        """Test that extractor has correct name."""
        assert self.extractor.name == "fan_in_out"
