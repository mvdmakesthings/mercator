"""
Tests for InheritanceExtractor.

This module tests the inheritance metrics calculation, including:
- Single and multiple inheritance scenarios
- Deep hierarchies
- Classes with many children
- Orphan classes (no inheritance)
- Circular reference handling
- Diamond inheritance patterns
- External base classes
"""

import pytest

from code_analysis.metrics.extractors.inheritance import InheritanceExtractor
from code_analysis.models import ClassInfo


class TestInheritanceExtractor:
    """Test suite for InheritanceExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = InheritanceExtractor()

    def test_extract_empty_code(self):
        """Test extraction with no classes."""
        result = self.extractor.extract(
            code="# Empty file",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 0
        assert result["avg_children"] == 0.0
        assert result["max_children"] == 0

    def test_extract_single_class_no_inheritance(self):
        """Test extraction with a single class that has no base classes."""
        cls = ClassInfo(
            name="SimpleClass",
            doc=None,
            methods=[],
            bases=None,  # No inheritance
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 0
        assert result["avg_children"] == 0.0
        assert result["max_children"] == 0

    def test_extract_simple_single_inheritance(self):
        """Test extraction with simple parent-child relationship."""
        parent = ClassInfo(
            name="Parent",
            doc=None,
            methods=[],
            bases=None,
        )
        child = ClassInfo(
            name="Child",
            doc=None,
            methods=[],
            bases=["Parent"],
        )

        result = self.extractor.extract(
            code="",
            classes=[parent, child],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 1
        assert result["avg_children"] == 0.5  # Parent: 1, Child: 0 = avg 0.5
        assert result["max_children"] == 1

    def test_extract_deep_hierarchy(self):
        """Test extraction with deep inheritance chain."""
        classes = [
            ClassInfo(name="Root", doc=None, methods=[], bases=None),
            ClassInfo(name="Level1", doc=None, methods=[], bases=["Root"]),
            ClassInfo(name="Level2", doc=None, methods=[], bases=["Level1"]),
            ClassInfo(name="Level3", doc=None, methods=[], bases=["Level2"]),
            ClassInfo(name="Level4", doc=None, methods=[], bases=["Level3"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 4  # Root -> ... -> Level4
        assert result["avg_children"] == 0.8  # 4 children total / 5 classes = 0.8
        assert result["max_children"] == 1

    def test_extract_multiple_children(self):
        """Test extraction with a class having multiple children."""
        classes = [
            ClassInfo(name="Animal", doc=None, methods=[], bases=None),
            ClassInfo(name="Dog", doc=None, methods=[], bases=["Animal"]),
            ClassInfo(name="Cat", doc=None, methods=[], bases=["Animal"]),
            ClassInfo(name="Bird", doc=None, methods=[], bases=["Animal"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 1
        assert result["avg_children"] == 0.75  # 3 children / 4 classes = 0.75
        assert result["max_children"] == 3

    def test_extract_uneven_hierarchy(self):
        """Test extraction with hierarchy of different depths."""
        classes = [
            ClassInfo(name="Base", doc=None, methods=[], bases=None),
            ClassInfo(name="ShallowChild", doc=None, methods=[], bases=["Base"]),
            ClassInfo(name="DeepChild1", doc=None, methods=[], bases=["Base"]),
            ClassInfo(name="DeepChild2", doc=None, methods=[], bases=["DeepChild1"]),
            ClassInfo(name="DeepChild3", doc=None, methods=[], bases=["DeepChild2"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 3  # Base -> DeepChild1 -> DeepChild2 -> DeepChild3
        assert result["avg_children"] == 0.8  # Total 4 children / 5 classes = 0.8
        assert result["max_children"] == 2  # Base has 2 children

    def test_extract_multiple_inheritance(self):
        """Test extraction with multiple inheritance (class has multiple parents)."""
        classes = [
            ClassInfo(name="Mixin1", doc=None, methods=[], bases=None),
            ClassInfo(name="Mixin2", doc=None, methods=[], bases=None),
            ClassInfo(name="Combined", doc=None, methods=[], bases=["Mixin1", "Mixin2"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 1
        assert result["avg_children"] == 0.67  # 2 children / 3 classes = 0.67
        assert result["max_children"] == 1

    def test_extract_diamond_inheritance(self):
        """Test extraction with diamond inheritance pattern."""
        classes = [
            ClassInfo(name="Base", doc=None, methods=[], bases=None),
            ClassInfo(name="Left", doc=None, methods=[], bases=["Base"]),
            ClassInfo(name="Right", doc=None, methods=[], bases=["Base"]),
            ClassInfo(name="Bottom", doc=None, methods=[], bases=["Left", "Right"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        # Max depth: Base -> Left -> Bottom (or Base -> Right -> Bottom) = 2
        assert result["max_inheritance_depth"] == 2
        # Base has 2 children, Left has 1, Right has 1, Bottom has 0 = 4 children / 4 classes = 1.0
        assert result["avg_children"] == 1.0
        assert result["max_children"] == 2  # Base has 2 children

    def test_extract_external_base_class(self):
        """Test extraction with external base classes (not in analyzed files)."""
        classes = [
            ClassInfo(name="MyClass", doc=None, methods=[], bases=["ExternalBase"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        # External base counts as inheritance depth 1
        assert result["max_inheritance_depth"] == 1
        # ExternalBase has 1 child, MyClass has 0 = 1/2 = 0.5
        assert result["avg_children"] == 0.5
        assert result["max_children"] == 1

    def test_extract_mixed_internal_external_bases(self):
        """Test extraction with mix of internal and external base classes."""
        classes = [
            ClassInfo(name="InternalBase", doc=None, methods=[], bases=["ExternalBase"]),
            ClassInfo(name="Child", doc=None, methods=[], bases=["InternalBase"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        # ExternalBase -> InternalBase -> Child = depth 2
        assert result["max_inheritance_depth"] == 2
        # ExternalBase: 1, InternalBase: 1, Child: 0 = 2/3 = 0.67
        assert result["avg_children"] == 0.67
        assert result["max_children"] == 1

    def test_extract_orphan_classes(self):
        """Test extraction with orphan classes (no inheritance relationships)."""
        classes = [
            ClassInfo(name="Orphan1", doc=None, methods=[], bases=None),
            ClassInfo(name="Orphan2", doc=None, methods=[], bases=None),
            ClassInfo(name="Orphan3", doc=None, methods=[], bases=None),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 0
        assert result["avg_children"] == 0.0
        assert result["max_children"] == 0

    def test_extract_mixed_orphans_and_hierarchy(self):
        """Test extraction with both orphan classes and inheritance hierarchy."""
        classes = [
            ClassInfo(name="Parent", doc=None, methods=[], bases=None),
            ClassInfo(name="Child", doc=None, methods=[], bases=["Parent"]),
            ClassInfo(name="Orphan1", doc=None, methods=[], bases=None),
            ClassInfo(name="Orphan2", doc=None, methods=[], bases=None),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 1
        # Parent has 1 child, others have 0 = avg 1/4 = 0.25
        assert result["avg_children"] == 0.25
        assert result["max_children"] == 1

    def test_extract_complex_hierarchy(self):
        """Test extraction with complex multi-level, multi-branch hierarchy."""
        classes = [
            # Root
            ClassInfo(name="Root", doc=None, methods=[], bases=None),
            # Level 1 - 3 children
            ClassInfo(name="Branch1", doc=None, methods=[], bases=["Root"]),
            ClassInfo(name="Branch2", doc=None, methods=[], bases=["Root"]),
            ClassInfo(name="Branch3", doc=None, methods=[], bases=["Root"]),
            # Level 2 - Branch1 has 2 children
            ClassInfo(name="Leaf1A", doc=None, methods=[], bases=["Branch1"]),
            ClassInfo(name="Leaf1B", doc=None, methods=[], bases=["Branch1"]),
            # Level 2 - Branch2 has 1 child
            ClassInfo(name="Leaf2", doc=None, methods=[], bases=["Branch2"]),
            # Branch3 has no children
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 2  # Root -> Branch -> Leaf
        # Root: 3, Branch1: 2, Branch2: 1, Branch3: 0, Leaves: 0
        # Total: 6 children across 7 classes = 6/7 ≈ 0.86
        assert result["avg_children"] == 0.86
        assert result["max_children"] == 3  # Root has 3 children

    def test_extract_circular_reference_handling(self):
        """Test extraction with circular inheritance (invalid but handled)."""
        classes = [
            ClassInfo(name="A", doc=None, methods=[], bases=["B"]),
            ClassInfo(name="B", doc=None, methods=[], bases=["A"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        # Should handle gracefully without infinite loop
        # Each class has 1 parent and 1 child
        # Circular references still contribute to depth calculation
        assert result["max_inheritance_depth"] == 2  # A -> B -> A counts as depth 2 before cycle detection
        assert result["avg_children"] == 1.0  # A: 1, B: 1 = 2/2 = 1.0
        assert result["max_children"] == 1

    def test_extract_self_referential_base(self):
        """Test extraction with class inheriting from itself (invalid but handled)."""
        classes = [
            ClassInfo(name="SelfRef", doc=None, methods=[], bases=["SelfRef"]),
        ]

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        # Should handle gracefully - self-reference creates depth before cycle is detected
        assert result["max_inheritance_depth"] == 1  # SelfRef -> SelfRef counts as depth 1
        assert result["avg_children"] == 1.0  # SelfRef has 1 child (itself)
        assert result["max_children"] == 1

    def test_extract_empty_bases_list(self):
        """Test extraction with class having empty bases list."""
        cls = ClassInfo(
            name="EmptyBases",
            doc=None,
            methods=[],
            bases=[],  # Empty list instead of None
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 0
        assert result["avg_children"] == 0.0
        assert result["max_children"] == 0

    def test_extractor_name_attribute(self):
        """Test that extractor has correct name attribute."""
        assert self.extractor.name == "inheritance"

    def test_extractor_depends_on_attribute(self):
        """Test that extractor has empty depends_on list."""
        assert self.extractor.depends_on == []

    def test_build_inheritance_tree_basic(self):
        """Test _build_inheritance_tree with basic hierarchy."""
        classes = [
            ClassInfo(name="Parent", doc=None, methods=[], bases=None),
            ClassInfo(name="Child", doc=None, methods=[], bases=["Parent"]),
        ]

        parents, children = self.extractor._build_inheritance_tree(classes)

        assert parents["Parent"] == []
        assert parents["Child"] == ["Parent"]
        assert children["Parent"] == ["Child"]
        assert children["Child"] == []

    def test_build_inheritance_tree_multiple_children(self):
        """Test _build_inheritance_tree with multiple children."""
        classes = [
            ClassInfo(name="Animal", doc=None, methods=[], bases=None),
            ClassInfo(name="Dog", doc=None, methods=[], bases=["Animal"]),
            ClassInfo(name="Cat", doc=None, methods=[], bases=["Animal"]),
        ]

        parents, children = self.extractor._build_inheritance_tree(classes)

        assert set(children["Animal"]) == {"Dog", "Cat"}
        assert children["Dog"] == []
        assert children["Cat"] == []

    def test_build_inheritance_tree_external_base(self):
        """Test _build_inheritance_tree with external base class."""
        classes = [
            ClassInfo(name="MyClass", doc=None, methods=[], bases=["ExternalBase"]),
        ]

        parents, children = self.extractor._build_inheritance_tree(classes)

        assert parents["MyClass"] == ["ExternalBase"]
        assert children["MyClass"] == []
        assert children["ExternalBase"] == ["MyClass"]

    def test_calculate_max_depth_flat(self):
        """Test _calculate_max_depth with flat hierarchy."""
        class_parents = {
            "A": [],
            "B": [],
            "C": [],
        }

        max_depth = self.extractor._calculate_max_depth(class_parents)
        assert max_depth == 0

    def test_calculate_max_depth_linear(self):
        """Test _calculate_max_depth with linear hierarchy."""
        class_parents = {
            "Root": [],
            "Level1": ["Root"],
            "Level2": ["Level1"],
            "Level3": ["Level2"],
        }

        max_depth = self.extractor._calculate_max_depth(class_parents)
        assert max_depth == 3

    def test_inheritance_depth_root_class(self):
        """Test _inheritance_depth for root class (no parents)."""
        class_parents = {"Root": []}

        depth = self.extractor._inheritance_depth("Root", class_parents, set())
        assert depth == 0

    def test_inheritance_depth_direct_child(self):
        """Test _inheritance_depth for direct child of root."""
        class_parents = {
            "Root": [],
            "Child": ["Root"],
        }

        depth = self.extractor._inheritance_depth("Child", class_parents, set())
        assert depth == 1

    def test_inheritance_depth_multiple_parents(self):
        """Test _inheritance_depth with multiple parents."""
        class_parents = {
            "Base1": [],
            "Base2": ["Base1"],  # Deeper parent
            "Child": ["Base1", "Base2"],
        }

        depth = self.extractor._inheritance_depth("Child", class_parents, set())
        assert depth == 2  # Takes the deeper path through Base2

    def test_inheritance_depth_external_parent(self):
        """Test _inheritance_depth with external parent (not in class_parents)."""
        class_parents = {
            "MyClass": ["ExternalBase"],  # ExternalBase not in dict
        }

        depth = self.extractor._inheritance_depth("MyClass", class_parents, set())
        assert depth == 1  # Still counts as depth 1

    def test_inheritance_depth_circular_reference(self):
        """Test _inheritance_depth with circular reference."""
        class_parents = {
            "A": ["B"],
            "B": ["A"],
        }

        depth = self.extractor._inheritance_depth("A", class_parents, set())
        assert depth == 2  # A -> B -> A, cycle detected on second A, returns 2

    def test_extract_very_large_hierarchy(self):
        """Test extraction with very large hierarchy (performance test)."""
        # Create a wide tree: 1 root with 100 children
        classes = [ClassInfo(name="Root", doc=None, methods=[], bases=None)]
        for i in range(100):
            classes.append(
                ClassInfo(name=f"Child{i}", doc=None, methods=[], bases=["Root"])
            )

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 1
        # Root: 100, Child0-Child99: 0 each = 100/101 = 0.99
        assert result["avg_children"] == 0.99
        assert result["max_children"] == 100

    def test_extract_very_deep_hierarchy(self):
        """Test extraction with very deep hierarchy (performance test)."""
        # Create a deep chain: 50 levels
        classes = [ClassInfo(name="Level0", doc=None, methods=[], bases=None)]
        for i in range(1, 50):
            classes.append(
                ClassInfo(name=f"Level{i}", doc=None, methods=[], bases=[f"Level{i-1}"])
            )

        result = self.extractor.extract(
            code="",
            classes=classes,
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["max_inheritance_depth"] == 49
        # Level0-Level48 each have 1 child, Level49 has 0 = 49/50 = 0.98
        assert result["avg_children"] == 0.98
        assert result["max_children"] == 1
