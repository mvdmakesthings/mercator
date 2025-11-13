"""
Inheritance Metrics Extractor.

Calculates inheritance-related metrics based on class hierarchies, which measure
the depth and breadth of inheritance relationships in the codebase.

Inheritance metrics help assess:
- Design complexity: Deep hierarchies increase understanding difficulty
- Maintenance burden: Changes to base classes affect many descendants
- Reusability patterns: Number of children indicates class reuse
- Design quality: Balanced hierarchies vs. overly deep or flat structures

Metrics Calculated:
------------------
1. **max_inheritance_depth** (DIT - Depth of Inheritance Tree):
   - Measures the longest path from a root class to a leaf class
   - Calculated as: depth from root to leaf (root = 0)
   - Higher values indicate more complex hierarchies

   Thresholds:
   - 0-3: Simple, easy to understand
   - 4-5: Moderate complexity, manageable
   - 6+: Complex, potential maintenance issues

2. **avg_children** (NOC - Number of Children):
   - Average number of immediate subclasses per class
   - Measures the breadth of the inheritance tree
   - Calculated as: total children / total classes with inheritance

   Thresholds:
   - 0-3: Focused, good encapsulation
   - 4-7: Moderate reuse
   - 8+: High reuse or potential code smell (God class)

3. **max_children**:
   - Maximum number of immediate subclasses any single class has
   - Identifies classes that are heavily extended

   Thresholds:
   - 0-5: Normal usage
   - 6-10: High reuse, monitor closely
   - 11+: Potential refactoring needed (too many responsibilities)

Implementation Details:
-----------------------
- Uses ClassInfo.bases field to identify parent classes
- Builds parent-to-children mappings for hierarchy traversal
- Handles external base classes (not in analyzed files) gracefully
- Detects circular inheritance (though invalid in most languages)
- Supports multiple inheritance (class can have multiple parents)

References:
-----------
- Chidamber & Kemerer (1994): "A Metrics Suite for Object Oriented Design"
- Martin Fowler: "Refactoring" - discusses inheritance depth trade-offs
"""

from typing import Any, Dict, List, Optional, Set

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)
from code_analysis.utils.extractor_helpers import (
    create_empty_metrics_result,
    safe_divide,
)


class InheritanceExtractor:
    """
    Extracts inheritance metrics from class hierarchies.

    Analyzes the inheritance relationships between classes to calculate
    metrics about hierarchy depth and breadth, which indicate design
    complexity and maintenance burden.

    This extractor:
    - Builds parent-to-children mappings from ClassInfo.bases
    - Calculates maximum depth using recursive traversal
    - Computes average and maximum children counts
    - Handles edge cases like orphan classes and external bases

    Attributes:
        name: Unique identifier for this metric extractor
        depends_on: List of metric names required (none for this extractor)
    """

    name = "inheritance"
    depends_on: List[str] = []

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate inheritance metrics from class information.

        Builds an inheritance tree from the provided classes and calculates
        depth and breadth metrics. Handles cases where base classes are
        external (not in the analyzed files).

        Args:
            code: Source code string (not used, inheritance info from classes)
            classes: List of extracted class information with bases field
            functions: List of extracted function information (not used)
            ast_root: Optional AST root node (not used)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - max_inheritance_depth: Deepest hierarchy level (int)
            - avg_children: Average immediate subclasses per class (float)
            - max_children: Maximum immediate subclasses for any class (int)

        Example:
            >>> extractor = InheritanceExtractor()
            >>> classes = [
            ...     ClassInfo(name="Base", bases=None, ...),
            ...     ClassInfo(name="Child1", bases=["Base"], ...),
            ...     ClassInfo(name="Child2", bases=["Base"], ...),
            ... ]
            >>> result = extractor.extract("", classes, [], None, None)
            >>> result["max_inheritance_depth"]
            1
            >>> result["avg_children"]
            2.0
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        if not classes:
            return create_empty_metrics_result(
                ["max_inheritance_depth", "avg_children", "max_children"]
            )

        # Build inheritance mappings
        class_parents, class_children = self._build_inheritance_tree(classes)

        # Calculate max inheritance depth
        max_depth = self._calculate_max_depth(class_parents)

        # Calculate children statistics
        children_counts = [len(children) for children in class_children.values()]
        max_children = max(children_counts) if children_counts else 0

        # Average children across all classes using safe_divide
        avg_children = safe_divide(sum(children_counts), len(children_counts))

        return {
            "max_inheritance_depth": max_depth,
            "avg_children": round(avg_children, 2),
            "max_children": max_children,
        }

    def _build_inheritance_tree(
        self, classes: List[ClassInfo]
    ) -> tuple[Dict[str, List[str]], Dict[str, List[str]]]:
        """
        Build parent and children mappings from class information.

        Creates two dictionaries:
        1. class_parents: Maps class name to list of parent class names
        2. class_children: Maps class name to list of child class names

        Args:
            classes: List of ClassInfo objects with bases field

        Returns:
            Tuple of (class_parents, class_children) dictionaries

        Example:
            >>> classes = [
            ...     ClassInfo(name="Animal", bases=None),
            ...     ClassInfo(name="Dog", bases=["Animal"]),
            ... ]
            >>> parents, children = self._build_inheritance_tree(classes)
            >>> parents["Dog"]
            ['Animal']
            >>> children["Animal"]
            ['Dog']
        """
        class_parents: Dict[str, List[str]] = {}
        class_children: Dict[str, List[str]] = {}

        # Initialize all classes
        for cls in classes:
            class_name = cls.name

            # Get parent classes (bases)
            bases = cls.bases if cls.bases else []
            class_parents[class_name] = bases

            # Initialize children list for this class
            if class_name not in class_children:
                class_children[class_name] = []

            # Update parent's children list
            for base in bases:
                if base not in class_children:
                    class_children[base] = []
                class_children[base].append(class_name)

        return class_parents, class_children

    def _calculate_max_depth(self, class_parents: Dict[str, List[str]]) -> int:
        """
        Calculate the maximum inheritance depth across all classes.

        Recursively traverses the inheritance tree to find the deepest path
        from any root class to a leaf class. Handles circular references
        by tracking visited classes.

        Args:
            class_parents: Dictionary mapping class names to parent class names

        Returns:
            Maximum depth (int), where root classes have depth 0

        Example:
            >>> parents = {
            ...     "Base": [],
            ...     "Middle": ["Base"],
            ...     "Leaf": ["Middle"],
            ... }
            >>> self._calculate_max_depth(parents)
            2
        """
        max_depth = 0

        for cls_name in class_parents:
            depth = self._inheritance_depth(cls_name, class_parents, set())
            max_depth = max(max_depth, depth)

        return max_depth

    def _inheritance_depth(
        self,
        cls_name: str,
        class_parents: Dict[str, List[str]],
        seen: Set[str],
    ) -> int:
        """
        Calculate the inheritance depth for a specific class.

        Recursively calculates how deep this class is in the inheritance
        hierarchy by finding the longest path to a root class.

        Args:
            cls_name: Name of the class to calculate depth for
            class_parents: Dictionary mapping class names to parent class names
            seen: Set of already visited class names (prevents infinite loops)

        Returns:
            Depth of this class (int), where:
            - Root class (no parents) = 0
            - Direct child of root = 1
            - Grandchild of root = 2, etc.

        Notes:
            - If class has multiple parents (multiple inheritance), returns
              the maximum depth among all parent paths
            - External base classes (not in class_parents) contribute 0 depth
            - Circular references are detected and handled gracefully
        """
        # Check for circular reference
        if cls_name in seen:
            return 0

        # Get parents, return 0 if class not found or has no parents
        parents = class_parents.get(cls_name, [])
        if not parents:
            return 0

        # Mark as visited to prevent infinite loops
        seen_copy = seen.copy()
        seen_copy.add(cls_name)

        # Calculate depth as 1 + maximum parent depth
        # For multiple inheritance, take the deepest parent path
        parent_depths = [
            self._inheritance_depth(parent, class_parents, seen_copy)
            for parent in parents
            if parent in class_parents  # Only consider internal parents
        ]

        if parent_depths:
            return 1 + max(parent_depths)
        else:
            # All parents are external (not in our class list)
            # Still counts as depth 1 (inherits from something)
            return 1
