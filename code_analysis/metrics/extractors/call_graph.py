"""
Call Graph Extractor - Shared Infrastructure for Method Call Analysis.

This extractor builds a complete call graph showing which methods call which other methods.
It serves as shared infrastructure for multiple metrics:
- DeadCodeExtractor: uses call graph + entry points for reachability analysis
- FanInOutExtractor: uses call graph for fan-in/fan-out calculations

Call Graph Structure:
- Forward graph: {method_name: [called_methods]} - who does this method call?
- Reverse graph: {method_name: [caller_methods]} - who calls this method?
- Entry points: [method_names] - methods that could be called externally

Entry Points are methods that could be invoked from outside the analyzed code:
- Public methods in public classes
- Methods named "Main" (program entry point)
- Constructors (invoked when objects created)
- Test methods (invoked by test frameworks)
- Methods with special names (OnInit, Dispose, etc.)

This extractor uses Tree-sitter AST for accurate call detection, avoiding
regex false positives from RFCExtractor patterns.
"""

from typing import Any, Dict, List, Optional, Set, Tuple

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class CallGraphExtractor:
    """
    Extracts complete call graph information from code.

    Builds bidirectional call graphs and identifies entry points for
    reachability analysis and fan-in/fan-out calculations.

    Metrics calculated:
    - call_graph: Forward call graph {method: [callees]}
    - reverse_call_graph: Reverse call graph {method: [callers]}
    - entry_points: List of methods callable from outside

    Dependencies:
    - None (uses AST and extracted ClassInfo/FunctionInfo from analyzers)
    """

    name = "call_graph"
    depends_on: List[str] = []

    # Method call node types across different languages
    METHOD_CALL_NODE_TYPES = {
        # C#/Java/JavaScript/TypeScript
        "method_invocation",
        "invocation_expression",
        "call_expression",
        # Python
        "call",
        # Ruby
        "method_call",
        # Generic
        "function_call",
    }

    # Class declaration node types
    CLASS_NODE_TYPES = {
        "class_declaration",
        "class_definition",
        "class",
    }

    # Entry point method names (case-insensitive)
    ENTRY_POINT_NAMES = {
        "main",
        "oninit",
        "initialize",
        "dispose",
        "finalize",
        "setup",
        "teardown",
    }

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Build complete call graph with entry point detection.

        Args:
            code: Source code string (not used directly)
            classes: Extracted class information from analyzers
            functions: Extracted function information from analyzers
            ast_root: Tree-sitter AST root node (optional, improves accuracy)
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - call_graph: Forward graph {caller: [callees]}
            - reverse_call_graph: Reverse graph {callee: [callers]}
            - entry_points: List of entry point method names
            - method_locations: Dict mapping method names to (class, method) tuples
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        # Build list of all methods with qualified names
        all_methods = self._collect_all_methods(classes, functions)

        # Build call graph using AST if available
        if ast_root:
            call_graph = self._build_call_graph_from_ast(ast_root, classes, all_methods)
        else:
            # Fallback: empty call graph (no calls detected)
            call_graph = {method: [] for method in all_methods.keys()}

        # Build reverse call graph (for fan-in)
        reverse_call_graph = self._build_reverse_graph(call_graph)

        # Identify entry points
        entry_points = self._identify_entry_points(classes, functions)

        return {
            "call_graph": call_graph,
            "reverse_call_graph": reverse_call_graph,
            "entry_points": entry_points,
            "method_locations": all_methods,
        }

    def _collect_all_methods(
        self, classes: List[ClassInfo], functions: List[FunctionInfo]
    ) -> Dict[str, Tuple[Optional[str], str]]:
        """
        Collect all methods with qualified names.

        Args:
            classes: List of classes
            functions: List of standalone functions

        Returns:
            Dict mapping qualified_name -> (class_name, method_name)
        """
        methods: Dict[str, Tuple[Optional[str], str]] = {}

        # Collect class methods
        for cls in classes:
            for method in cls.methods:
                qualified_name = f"{cls.name}.{method.name}"
                methods[qualified_name] = (cls.name, method.name)

        # Collect standalone functions
        for func in functions:
            methods[func.name] = (None, func.name)

        return methods

    def _build_call_graph_from_ast(
        self, ast_root: Any, classes: List[ClassInfo], all_methods: Dict[str, Tuple[Optional[str], str]]
    ) -> Dict[str, List[str]]:
        """
        Build call graph by analyzing AST for method calls.

        Args:
            ast_root: Tree-sitter AST root
            classes: List of classes
            all_methods: Dict of all method qualified names

        Returns:
            Call graph {caller_qualified_name: [callee_names]}
        """
        call_graph: Dict[str, List[str]] = {}

        # Find all class nodes with their names
        class_nodes = self._find_class_nodes_with_names(ast_root)
        class_node_map = {name: node for name, node in class_nodes}

        # Track dynamically-defined methods (Ruby define_method)
        dynamic_methods: Dict[str, List[str]] = {}

        # For each class, find method calls within each method
        for cls in classes:
            class_node = class_node_map.get(cls.name)

            if class_node:
                # Find all method declaration nodes within this class
                method_nodes = self._find_method_nodes_with_names(class_node)

                # Find dynamically-defined methods (Ruby define_method)
                defined_methods = self._find_ruby_define_method_calls(class_node)
                if defined_methods:
                    dynamic_methods[cls.name] = defined_methods

                for method_name, method_node in method_nodes:
                    # Build qualified name
                    qualified_name = f"{cls.name}.{method_name}"

                    # Find all method calls within this method
                    called_methods = self._find_method_calls_in_node(method_node)

                    call_graph[qualified_name] = called_methods

        # Add dynamically-defined methods to call graph
        for class_name, methods in dynamic_methods.items():
            for method_name in methods:
                qualified_name = f"{class_name}.{method_name}"
                if qualified_name not in call_graph:
                    call_graph[qualified_name] = []

        # Initialize remaining methods with empty call lists
        for method_name in all_methods:
            if method_name not in call_graph:
                call_graph[method_name] = []

        return call_graph

    def _find_class_nodes_with_names(self, root: Any) -> List[Tuple[str, Any]]:
        """
        Find all class nodes in AST with their names.

        Args:
            root: AST node to search from

        Returns:
            List of (class_name, class_node) tuples
        """
        nodes = []

        def traverse(node: Any) -> None:
            if hasattr(node, "type") and node.type in self.CLASS_NODE_TYPES:
                class_name = self._extract_identifier_from_node(node)
                if class_name:
                    nodes.append((class_name, node))
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(root)
        return nodes

    def _find_method_nodes_with_names(self, class_node: Any) -> List[Tuple[str, Any]]:
        """
        Find all method declaration nodes within a class with their names.

        Args:
            class_node: AST node representing a class

        Returns:
            List of (method_name, method_node) tuples
        """
        METHOD_NODE_TYPES = {
            "method_declaration",  # C#/Java
            "function_definition",  # Python
            "method_definition",  # JavaScript/TypeScript
            "method",  # Ruby
        }

        methods = []

        def traverse(node: Any, depth: int = 0) -> None:
            # Don't traverse too deep (avoid nested classes)
            if depth > 3:
                return

            if hasattr(node, "type") and node.type in METHOD_NODE_TYPES:
                method_name = self._extract_identifier_from_node(node)
                if method_name:
                    methods.append((method_name, node))

            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child, depth + 1)

        traverse(class_node)
        return methods

    def _find_ruby_define_method_calls(self, class_node: Any) -> List[str]:
        """
        Find all define_method calls in Ruby code and extract method names.

        Ruby's define_method allows runtime method creation:
            define_method(:foo) { ... }
            define_method("bar") { ... }

        Args:
            class_node: AST node representing a class

        Returns:
            List of method names defined via define_method
        """
        defined_methods = []

        def traverse(node: Any) -> None:
            if hasattr(node, "type") and node.type in self.METHOD_CALL_NODE_TYPES:
                # Check if this is a define_method call
                method_name = self._extract_method_name_from_call(node)
                if method_name == "define_method":
                    # Extract the method name from the first argument
                    target_method = self._extract_ruby_send_target(node)
                    if target_method:
                        defined_methods.append(target_method)

            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(class_node)
        return defined_methods

    def _extract_identifier_from_node(self, node: Any) -> Optional[str]:
        """
        Extract identifier (name) from a class or method node.

        Args:
            node: AST node (class or method declaration)

        Returns:
            Identifier name if found
        """
        if not hasattr(node, "children"):
            return None

        for child in node.children:
            if hasattr(child, "type") and child.type in ("identifier", "constant"):
                # identifier: most languages (C#, Java, Python, JavaScript, TypeScript)
                # constant: Ruby class names
                if hasattr(child, "text"):
                    text = child.text
                    return text.decode("utf-8") if isinstance(text, bytes) else text

        return None

    def _find_method_calls_in_node(self, node: Any) -> List[str]:
        """
        Find all method calls within a node (method body).

        Detects:
        - Standard method calls (foo(), obj.bar())
        - Ruby dynamic dispatch (send(:method), public_send(:method))

        Args:
            node: AST node (typically a method)

        Returns:
            List of called method names (not qualified)
        """
        method_names: Set[str] = set()

        def traverse(n: Any) -> None:
            if hasattr(n, "type") and n.type in self.METHOD_CALL_NODE_TYPES:
                method_name = self._extract_method_name_from_call(n)
                if method_name:
                    method_names.add(method_name)

                # Ruby dynamic dispatch: send(:method) or public_send(:method)
                if method_name in ("send", "public_send"):
                    dynamic_method = self._extract_ruby_send_target(n)
                    if dynamic_method:
                        method_names.add(dynamic_method)

            if hasattr(n, "children"):
                for child in n.children:
                    traverse(child)

        traverse(node)
        return list(method_names)

    def _extract_method_name_from_call(self, call_node: Any) -> Optional[str]:
        """
        Extract method name from a call expression node.

        Handles: foo(), obj.foo(), obj.bar().foo()

        Args:
            call_node: AST node representing a method call

        Returns:
            Method name if extractable
        """
        if not hasattr(call_node, "children") or not call_node.children:
            return None

        for child in call_node.children:
            if hasattr(child, "type"):
                # Direct identifier
                if child.type == "identifier":
                    if hasattr(child, "text"):
                        text = child.text
                        return text.decode("utf-8") if isinstance(text, bytes) else text

                # Member access (obj.method)
                if child.type in ("member_access_expression", "attribute", "field_expression"):
                    method_name = self._extract_rightmost_identifier(child)
                    if method_name:
                        return method_name

        return None

    def _extract_rightmost_identifier(self, node: Any) -> Optional[str]:
        """
        Extract rightmost identifier from member access (obj.foo.bar -> "bar").

        Args:
            node: Member access AST node

        Returns:
            Rightmost identifier
        """
        if not hasattr(node, "children"):
            return None

        for child in reversed(node.children):
            if hasattr(child, "type") and child.type == "identifier":
                if hasattr(child, "text"):
                    text = child.text
                    return text.decode("utf-8") if isinstance(text, bytes) else text

        return None

    def _extract_ruby_send_target(self, call_node: Any) -> Optional[str]:
        """
        Extract target method name from Ruby send() or public_send() call.

        Handles: send(:method), send("method"), public_send(:method)

        Args:
            call_node: AST node representing send() call

        Returns:
            Target method name if extractable
        """
        if not hasattr(call_node, "children"):
            return None

        # Look for argument list
        for child in call_node.children:
            if hasattr(child, "type") and child.type == "argument_list":
                # Find first argument (method name)
                for arg in child.children:
                    if hasattr(arg, "type"):
                        # Symbol literal: :method_name
                        if arg.type in ("simple_symbol", "symbol"):
                            if hasattr(arg, "text"):
                                text = arg.text
                                symbol_text = text.decode("utf-8") if isinstance(text, bytes) else text
                                # Remove leading colon
                                return symbol_text.lstrip(":")

                        # String literal: "method_name" or 'method_name'
                        if arg.type == "string":
                            # Extract string content (skip quotes)
                            if hasattr(arg, "children"):
                                for string_child in arg.children:
                                    if hasattr(string_child, "type") and string_child.type == "string_content":
                                        if hasattr(string_child, "text"):
                                            text = string_child.text
                                            return text.decode("utf-8") if isinstance(text, bytes) else text
        return None

    def _build_reverse_graph(self, call_graph: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """
        Build reverse call graph (callee -> [callers]).

        Args:
            call_graph: Forward graph {caller: [callees]}

        Returns:
            Reverse graph {callee: [callers]}
        """
        reverse_graph: Dict[str, List[str]] = {}

        for caller, callees in call_graph.items():
            for callee in callees:
                if callee not in reverse_graph:
                    reverse_graph[callee] = []
                reverse_graph[callee].append(caller)

        return reverse_graph

    def _identify_entry_points(
        self, classes: List[ClassInfo], functions: List[FunctionInfo]
    ) -> List[str]:
        """
        Identify methods that could be called from outside the analyzed code.

        Entry points include:
        - Public methods in public classes
        - Methods named "Main"
        - Constructors
        - Methods with special framework names

        Args:
            classes: List of classes
            functions: List of standalone functions

        Returns:
            List of entry point qualified names
        """
        entry_points = []

        # Check class methods
        for cls in classes:
            # Public class check (if access info available)
            is_public_class = cls.access == "public" if cls.access else True

            for method in cls.methods:
                qualified_name = f"{cls.name}.{method.name}"

                # Public methods in public classes
                if is_public_class:
                    method_access = method.access if method.access else "public"
                    if method_access == "public":
                        entry_points.append(qualified_name)
                        continue

                # Special entry point names
                if method.name.lower() in self.ENTRY_POINT_NAMES:
                    entry_points.append(qualified_name)
                    continue

                # Constructors (various naming conventions)
                if self._is_constructor(method.name, cls.name):
                    entry_points.append(qualified_name)

        # Standalone functions are generally entry points
        for func in functions:
            entry_points.append(func.name)

        return entry_points

    def _is_constructor(self, method_name: str, class_name: str) -> bool:
        """
        Check if a method is a constructor.

        Args:
            method_name: Name of the method
            class_name: Name of the containing class

        Returns:
            True if constructor
        """
        # C#/Java: method name == class name
        if method_name == class_name:
            return True

        # Python: __init__
        if method_name == "__init__":
            return True

        # JavaScript: constructor
        if method_name == "constructor":
            return True

        # Ruby: initialize
        if method_name == "initialize":
            return True

        return False
