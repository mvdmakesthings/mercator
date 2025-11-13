"""
Tests for DeadCodeExtractor.

This extractor identifies unreachable (dead) methods using reachability analysis.
"""

import unittest

from code_analysis.metrics.extractors.dead_code import DeadCodeExtractor


class TestDeadCodeExtractor(unittest.TestCase):
    """Test suite for DeadCodeExtractor."""

    def setUp(self):
        """Set up test fixtures."""
        self.extractor = DeadCodeExtractor()

    # ===== Basic Functionality Tests =====

    def test_extract_empty_code(self):
        """Test extraction with no methods."""
        context = {
            "call_graph": {},
            "entry_points": [],
            "method_locations": {},
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 0
        assert result["percent_dead_methods"] == 0.0
        assert result["dead_methods_details"] == []

    def test_extract_no_context(self):
        """Test extraction without context (no call graph available)."""
        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=None
        )

        assert result["dead_methods"] == 0
        assert result["percent_dead_methods"] == 0.0
        assert result["dead_methods_details"] == []

    def test_extract_empty_call_graph(self):
        """Test extraction with empty call graph in context."""
        context = {
            "call_graph": {},
            "entry_points": [],
            "method_locations": {},
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 0
        assert result["percent_dead_methods"] == 0.0

    # ===== Reachability Analysis Tests =====

    def test_extract_no_dead_methods(self):
        """Test when all methods are reachable."""
        # Main -> MethodA -> MethodB (all reachable)
        context = {
            "call_graph": {
                "Program.Main": ["MethodA"],
                "Program.MethodA": ["MethodB"],
                "Program.MethodB": [],
            },
            "entry_points": ["Program.Main"],
            "method_locations": {
                "Program.Main": ("Program", "Main"),
                "Program.MethodA": ("Program", "MethodA"),
                "Program.MethodB": ("Program", "MethodB"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 0
        assert result["percent_dead_methods"] == 0.0
        assert result["dead_methods_details"] == []

    def test_extract_single_dead_method(self):
        """Test detection of a single dead method."""
        # Main -> MethodA, but MethodB is unreachable
        context = {
            "call_graph": {
                "Program.Main": ["MethodA"],
                "Program.MethodA": [],
                "Program.MethodB": [],  # Dead - never called
            },
            "entry_points": ["Program.Main"],
            "method_locations": {
                "Program.Main": ("Program", "Main"),
                "Program.MethodA": ("Program", "MethodA"),
                "Program.MethodB": ("Program", "MethodB"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 1
        assert result["percent_dead_methods"] == 33.33  # 1/3 = 33.33%
        assert len(result["dead_methods_details"]) == 1
        assert result["dead_methods_details"][0] == {"class": "Program", "method": "MethodB"}

    def test_extract_multiple_dead_methods(self):
        """Test detection of multiple dead methods."""
        # Main -> MethodA, but MethodB and MethodC are unreachable
        context = {
            "call_graph": {
                "Program.Main": ["MethodA"],
                "Program.MethodA": [],
                "Program.MethodB": [],  # Dead
                "Program.MethodC": [],  # Dead
            },
            "entry_points": ["Program.Main"],
            "method_locations": {
                "Program.Main": ("Program", "Main"),
                "Program.MethodA": ("Program", "MethodA"),
                "Program.MethodB": ("Program", "MethodB"),
                "Program.MethodC": ("Program", "MethodC"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 2
        assert result["percent_dead_methods"] == 50.0  # 2/4 = 50%
        assert len(result["dead_methods_details"]) == 2
        # Results are sorted by qualified name
        assert result["dead_methods_details"][0]["method"] == "MethodB"
        assert result["dead_methods_details"][1]["method"] == "MethodC"

    def test_extract_transitive_reachability(self):
        """Test that transitive calls are detected as reachable."""
        # Main -> A -> B -> C (all should be reachable)
        context = {
            "call_graph": {
                "Test.Main": ["A"],
                "Test.A": ["B"],
                "Test.B": ["C"],
                "Test.C": [],
                "Test.Dead": [],  # Dead - not in call chain
            },
            "entry_points": ["Test.Main"],
            "method_locations": {
                "Test.Main": ("Test", "Main"),
                "Test.A": ("Test", "A"),
                "Test.B": ("Test", "B"),
                "Test.C": ("Test", "C"),
                "Test.Dead": ("Test", "Dead"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 1  # Only "Dead" is dead
        assert result["percent_dead_methods"] == 20.0  # 1/5 = 20%
        assert result["dead_methods_details"][0]["method"] == "Dead"

    def test_extract_multiple_entry_points(self):
        """Test with multiple entry points."""
        # Main -> A, Constructor -> B, but C is unreachable
        context = {
            "call_graph": {
                "Program.Main": ["A"],
                "Program.A": [],
                "Program.Program": ["B"],  # Constructor
                "Program.B": [],
                "Program.C": [],  # Dead - not called by any entry point
            },
            "entry_points": ["Program.Main", "Program.Program"],
            "method_locations": {
                "Program.Main": ("Program", "Main"),
                "Program.A": ("Program", "A"),
                "Program.Program": ("Program", "Program"),
                "Program.B": ("Program", "B"),
                "Program.C": ("Program", "C"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 1  # Only C is dead
        assert result["percent_dead_methods"] == 20.0  # 1/5 = 20%
        assert result["dead_methods_details"][0]["method"] == "C"

    def test_extract_circular_references(self):
        """Test with circular method calls (should not cause infinite loop)."""
        # Main -> A -> B -> A (circular), C is dead
        context = {
            "call_graph": {
                "Test.Main": ["A"],
                "Test.A": ["B"],
                "Test.B": ["A"],  # Circular reference
                "Test.C": [],  # Dead
            },
            "entry_points": ["Test.Main"],
            "method_locations": {
                "Test.Main": ("Test", "Main"),
                "Test.A": ("Test", "A"),
                "Test.B": ("Test", "B"),
                "Test.C": ("Test", "C"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 1  # Only C is dead
        assert result["percent_dead_methods"] == 25.0  # 1/4 = 25%
        assert result["dead_methods_details"][0]["method"] == "C"

    def test_extract_standalone_functions(self):
        """Test with standalone functions (not class methods)."""
        # main (entry point) -> helper, but unused is dead
        context = {
            "call_graph": {
                "main": ["helper"],
                "helper": [],
                "unused": [],  # Dead standalone function
            },
            "entry_points": ["main"],
            "method_locations": {
                "main": (None, "main"),
                "helper": (None, "helper"),
                "unused": (None, "unused"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 1
        assert result["percent_dead_methods"] == 33.33  # 1/3 = 33.33%
        assert result["dead_methods_details"][0] == {"class": "", "method": "unused"}

    # ===== Edge Cases =====

    def test_extract_all_methods_dead(self):
        """Test when all methods are dead (no entry points)."""
        context = {
            "call_graph": {
                "Program.A": [],
                "Program.B": [],
                "Program.C": [],
            },
            "entry_points": [],  # No entry points!
            "method_locations": {
                "Program.A": ("Program", "A"),
                "Program.B": ("Program", "B"),
                "Program.C": ("Program", "C"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 3  # All dead
        assert result["percent_dead_methods"] == 100.0
        assert len(result["dead_methods_details"]) == 3

    def test_extract_unqualified_method_calls(self):
        """Test with unqualified method names in callees."""
        # Main calls "Helper" (unqualified), should match "Utils.Helper"
        context = {
            "call_graph": {
                "Program.Main": ["Helper"],  # Unqualified
                "Utils.Helper": [],
                "Utils.Unused": [],  # Dead
            },
            "entry_points": ["Program.Main"],
            "method_locations": {
                "Program.Main": ("Program", "Main"),
                "Utils.Helper": ("Utils", "Helper"),
                "Utils.Unused": ("Utils", "Unused"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 1  # Only Unused is dead
        assert result["dead_methods_details"][0]["method"] == "Unused"

    def test_extract_method_locations_missing(self):
        """Test when method_locations is not in context."""
        context = {
            "call_graph": {
                "Program.Main": [],
                "Program.Dead": [],
            },
            "entry_points": ["Program.Main"],
            # method_locations missing
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 1
        # Should fall back to parsing qualified name
        assert result["dead_methods_details"][0] == {"class": "Program", "method": "Dead"}

    def test_extract_details_sorted(self):
        """Test that dead_methods_details are sorted by qualified name."""
        context = {
            "call_graph": {
                "Main": [],
                "Z": [],  # Dead
                "A": [],  # Dead
                "M": [],  # Dead
            },
            "entry_points": ["Main"],
            "method_locations": {
                "Main": (None, "Main"),
                "Z": (None, "Z"),
                "A": (None, "A"),
                "M": (None, "M"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 3
        # Should be sorted alphabetically
        assert result["dead_methods_details"][0]["method"] == "A"
        assert result["dead_methods_details"][1]["method"] == "M"
        assert result["dead_methods_details"][2]["method"] == "Z"

    # ===== Complex Scenarios =====

    def test_extract_complex_call_graph(self):
        """Test with a complex call graph."""
        # Entry: Main, Constructor
        # Main -> ServiceA -> HelperA
        # Constructor -> ServiceB
        # Dead: HelperB, Unused
        context = {
            "call_graph": {
                "App.Main": ["ServiceA"],
                "App.App": ["ServiceB"],  # Constructor
                "Services.ServiceA": ["HelperA"],
                "Services.ServiceB": [],
                "Utils.HelperA": [],
                "Utils.HelperB": [],  # Dead
                "Legacy.Unused": [],  # Dead
            },
            "entry_points": ["App.Main", "App.App"],
            "method_locations": {
                "App.Main": ("App", "Main"),
                "App.App": ("App", "App"),
                "Services.ServiceA": ("Services", "ServiceA"),
                "Services.ServiceB": ("Services", "ServiceB"),
                "Utils.HelperA": ("Utils", "HelperA"),
                "Utils.HelperB": ("Utils", "HelperB"),
                "Legacy.Unused": ("Legacy", "Unused"),
            },
        }

        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=context
        )

        assert result["dead_methods"] == 2  # HelperB and Unused
        assert result["percent_dead_methods"] == 28.57  # 2/7 = 28.57%
        dead_methods = [d["method"] for d in result["dead_methods_details"]]
        assert "HelperB" in dead_methods
        assert "Unused" in dead_methods

    # ===== Metadata Tests =====

    def test_extractor_name(self):
        """Test that extractor has correct name."""
        assert self.extractor.name == "dead_code"

    def test_extractor_depends_on(self):
        """Test that extractor declares dependency on call_graph."""
        assert "call_graph" in self.extractor.depends_on


if __name__ == "__main__":
    unittest.main()
