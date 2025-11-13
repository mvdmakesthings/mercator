"""
Base class for all language analyzers.

This module provides the foundation for language-specific code analyzers.
It defines common functionality and interfaces that all analyzers should implement.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Generator, List, Optional, Tuple, TypeVar

from code_analysis.ast_parser import get_ast_parser
from code_analysis.detectors.code_smells import detect_code_smells

# Import Metrics v2.0 system
from code_analysis.metrics import MetricsPipeline, MetricsRegistry
from code_analysis.metrics.extractors import (
    LocExtractor,
    CyclomaticComplexityExtractor,
    MethodLengthExtractor,
    CommentDensityExtractor,
    APISurfaceExtractor,
    NestingDepthExtractor,
    CBOExtractor,
    RFCExtractor,
    LCOMExtractor,
    InheritanceExtractor,
    HalsteadExtractor,
    CallGraphExtractor,
    FanInOutExtractor,
    DuplicationExtractor,
    DeadCodeExtractor,
)
from code_analysis.metrics.extractors.maintainability_index import MaintainabilityIndexExtractor

# Register extractors on import
if not MetricsRegistry.has("loc"):
    MetricsRegistry.register(LocExtractor())
if not MetricsRegistry.has("cyclomatic_complexity"):
    MetricsRegistry.register(CyclomaticComplexityExtractor())
if not MetricsRegistry.has("maintainability_index"):
    MetricsRegistry.register(MaintainabilityIndexExtractor())
if not MetricsRegistry.has("method_length"):
    MetricsRegistry.register(MethodLengthExtractor())
if not MetricsRegistry.has("comment_density"):
    MetricsRegistry.register(CommentDensityExtractor())
if not MetricsRegistry.has("api_surface"):
    MetricsRegistry.register(APISurfaceExtractor())
if not MetricsRegistry.has("nesting_depth"):
    MetricsRegistry.register(NestingDepthExtractor())
if not MetricsRegistry.has("cbo"):
    MetricsRegistry.register(CBOExtractor())
if not MetricsRegistry.has("rfc"):
    MetricsRegistry.register(RFCExtractor())
if not MetricsRegistry.has("lcom"):
    MetricsRegistry.register(LCOMExtractor())
if not MetricsRegistry.has("inheritance"):
    MetricsRegistry.register(InheritanceExtractor())
if not MetricsRegistry.has("halstead"):
    MetricsRegistry.register(HalsteadExtractor())
if not MetricsRegistry.has("call_graph"):
    MetricsRegistry.register(CallGraphExtractor())
if not MetricsRegistry.has("fan_in_out"):
    MetricsRegistry.register(FanInOutExtractor())
if not MetricsRegistry.has("duplication"):
    MetricsRegistry.register(DuplicationExtractor())
if not MetricsRegistry.has("dead_code"):
    MetricsRegistry.register(DeadCodeExtractor())

from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FileAnalysisResult,
    FunctionInfo,
    MethodParameter,
)

# Type variable for AST nodes - specific type depends on the parser used
Node = TypeVar('Node')
NodeContext = Tuple[Node, List[Node], int, Optional[str]]


@dataclass
class AnalyzerConfig:
    """Configuration options for analyzers."""
    calculate_metrics: bool = True
    detect_code_smells: bool = True
    extract_documentation: bool = True
    max_depth: Optional[int] = None


class BaseAnalyzer(ABC):
    """
    Abstract base class for all language analyzers.
    
    This class provides a common interface and shared functionality for analyzing
    source code files in different programming languages. It handles common tasks like:
    - AST traversal and node inspection
    - Documentation extraction
    - Metrics calculation
    - Code smell detection
    
    Subclasses must implement language-specific methods for extracting information
    from the AST and should override the analyze() method to provide complete analysis.
    
    Attributes:
        filepath (str): Path to the file being analyzed
        code (str): Source code content
        config (AnalyzerConfig): Configuration options for the analyzer
    """

    def __init__(self, filepath: str, code: str, config: Optional[AnalyzerConfig] = None):
        """
        Initialize the analyzer.

        Args:
            filepath: Path to the file to analyze
            code: Source code content
            config: Optional configuration options
        """
        self.filepath = filepath
        self.code = code
        self.config = config or AnalyzerConfig()
        self._ast = None
        self._parser = None

    @property
    def parser(self):
        """Lazy-loaded AST parser for the language."""
        if self._parser is None:
            self._parser = get_ast_parser(self.get_language())
        return self._parser

    @property
    def ast(self):
        """Lazy-loaded AST for the source code."""
        if self._ast is None:
            self._ast = self.parser.parse(self.code)
        return self._ast

    @abstractmethod
    def get_language(self) -> str:
        """
        Get the language identifier for this analyzer.
        
        Returns:
            String identifier for the language (e.g., "python", "javascript")
        """
        raise NotImplementedError

    def analyze(self) -> FileAnalysisResult:
        """
        Perform complete analysis of the source file.

        This method orchestrates the analysis process by:
        1. Checking for syntax errors
        2. Parsing the source code into an AST
        3. Extracting classes and functions
        4. Calculating metrics
        5. Detecting code smells
        6. Collecting dependencies

        Returns:
            FileAnalysisResult containing all analysis information
        """
        # Check for syntax errors first
        if self.has_syntax_errors():
            return FileAnalysisResult(
                filepath=self.filepath,
                language=self.get_language(),
                classes=[],
                functions=[],
                dependencies=[],
                metrics={},
                code_smells=[],
                errors=[f"Syntax error in {self.get_language()} code"],
            )

        root = self.ast  # Use lazy-loaded AST
        classes = self.extract_classes(root)
        functions = self.extract_functions(root)
        
        # Calculate metrics if enabled
        metrics = {}
        if self.config.calculate_metrics:
            pipeline = MetricsPipeline()
            result = pipeline.calculate_file_metrics(
                code=self.code,
                classes=classes,
                functions=functions,
                ast_root=root,
                filepath=self.filepath,
            )
            metrics = result.metrics
            # Note: evaluations are available in result.evaluations if needed
        
        # Detect code smells if enabled
        code_smells = []
        if self.config.detect_code_smells:
            code_smells = detect_code_smells(self.code, language=self.get_language())
        
        # Extract dependencies
        dependencies = self.extract_dependencies()
        
        return FileAnalysisResult(
            filepath=self.filepath,
            language=self.get_language(),
            classes=classes,
            functions=functions,
            dependencies=dependencies,
            metrics=metrics,
            code_smells=code_smells,
            errors=[],
        )

    def extract_class_info(self, node: Node, siblings: List[Node], idx: int) -> ClassInfo:
        """
        Extract class information from a class definition/declaration node.
        
        Args:
            node: AST node representing the class
            siblings: List of sibling nodes
            idx: Index of the node in siblings list
            
        Returns:
            ClassInfo object containing class details
        """
        class_name = None
        doc = self.get_documentation(node, siblings, idx)
        methods: List[Any] = []
        fields: List[Any] = []
        base_types: List[str] = []

        # Language-specific class info extraction to be implemented by subclasses
        return ClassInfo(
            name=class_name or "",
            doc=doc,
            methods=methods,
            fields=fields or None,
            bases=base_types if base_types else None,
        )
        
    def extract_function_info(self, node: Node, siblings: List[Node], idx: int) -> FunctionInfo:
        """
        Extract function information from a function definition/declaration node.
        
        Args:
            node: AST node representing the function
            siblings: List of sibling nodes
            idx: Index of the node in siblings list
            
        Returns:
            FunctionInfo object containing function details
        """
        func_name = None
        func_doc = self.get_documentation(node, siblings, idx)
        parameters: List[Any] = []

        # Language-specific function info extraction to be implemented by subclasses
        return FunctionInfo(
            name=func_name or "",
            signature=self.get_text(node),
            doc=func_doc,
            metrics=None,
            parameters=parameters,
        )
        
    def is_class_child(self, node: Node) -> bool:
        """
        Check if a node is a child of a class definition/declaration.
        
        Args:
            node: AST node to check
            
        Returns:
            True if node is within a class, False otherwise
        """
        parent = self.get_node_parent(node)
        while parent:
            if self.get_node_type(parent) in self.get_class_node_types():
                return True
            parent = self.get_node_parent(parent)
        return False
        
    @abstractmethod
    def get_class_node_types(self) -> List[str]:
        """
        Get the node types that represent class definitions in this language.
        
        Returns:
            List of node type strings that represent classes
        """
        raise NotImplementedError

    def extract_classes(self, root: Node) -> List[ClassInfo]:
        """
        Extract class information from the AST.
        
        Args:
            root: Root node of the AST
            
        Returns:
            List of ClassInfo objects
        """
        return []  # Default implementation - override in subclasses

    def extract_functions(self, root: Node) -> List[FunctionInfo]:
        """
        Extract function information from the AST.
        
        Args:
            root: Root node of the AST
            
        Returns:
            List of FunctionInfo objects
        """
        return []  # Default implementation - override in subclasses

    def extract_dependencies(self) -> List[str]:
        """
        Extract dependencies from the source code.
        
        Returns:
            List of dependency strings
        """
        return []  # Default implementation - override in subclasses

    def get_text(self, node: Node) -> str:
        """
        Get the source text for a node.
        
        Args:
            node: AST node
            
        Returns:
            Source text corresponding to the node
        """
        return self.code[node.start_byte:node.end_byte]

    def get_documentation(self, node: Node, siblings: List[Node], idx: int) -> Optional[Documentation]:
        """
        Extract documentation for a node.
        
        Args:
            node: AST node
            siblings: List of sibling nodes
            idx: Index of the node in its siblings list
            
        Returns:
            Documentation object if found, None otherwise
        """
        if not self.config.extract_documentation:
            return None
            
        # Look for preceding comment
        if idx > 0 and siblings[idx - 1].type == "comment":
            summary = self.get_text(siblings[idx - 1]).strip()
            return Documentation(summary=summary)
        return None

    def walk_ast(
        self,
        node: Node,
        siblings: Optional[List[Node]] = None,
        idx: int = 0,
        namespace: Optional[str] = None,
        depth: int = 0,
    ) -> Generator[NodeContext, None, None]:
        """
        Walk the AST with full context.
        
        This is a generator that yields each node along with its context information
        including siblings, position, and namespace.
        
        Args:
            node: Current AST node
            siblings: List of sibling nodes
            idx: Index of current node in siblings
            namespace: Current namespace
            depth: Current depth in the tree
            
        Yields:
            Tuple of (node, siblings, idx, namespace)
        """
        if siblings is None:
            siblings = []
            
        # Check max depth if configured
        if self.config.max_depth is not None and depth > self.config.max_depth:
            return
            
        yield (node, siblings, idx, namespace)
        
        # Recursively walk children
        for child_idx, child in enumerate(node.children):
            yield from self.walk_ast(
                node=child,
                siblings=node.children,
                idx=child_idx,
                namespace=namespace,
                depth=depth + 1
            )

    def get_node_type(self, node: Node) -> str:
        """
        Get the type of a node.
        
        Args:
            node: AST node
            
        Returns:
            String type identifier
        """
        return getattr(node, "type", "")

    def get_node_children(self, node: Node) -> List[Node]:
        """
        Get the children of a node.
        
        Args:
            node: AST node
            
        Returns:
            List of child nodes
        """
        return getattr(node, "children", [])

    def get_node_parent(self, node: Node) -> Optional[Node]:
        """
        Get the parent of a node.
        
        Args:
            node: AST node
            
        Returns:
            Parent node if it exists, None otherwise
        """
        return getattr(node, "parent", None)

    def get_filepath(self) -> str:
        """
        Get the path of the file being analyzed.

        Returns:
            File path string
        """
        return self.filepath

    # =========================================================================
    # Shared Helper Methods (Phase 1 Refactoring)
    # =========================================================================
    # The following methods provide generic implementations for common
    # extraction patterns across multiple language analyzers.
    # =========================================================================

    def _check_syntax_errors(self, root: Node) -> bool:
        """
        Check if the AST contains syntax errors.

        Walks the AST looking for ERROR nodes, which indicate syntax errors
        detected by the Tree-sitter parser.

        Args:
            root: Root node of the AST to check

        Returns:
            True if syntax errors found, False otherwise

        Example:
            >>> if self._check_syntax_errors(root):
            >>>     return FileAnalysisResult(errors=["Syntax error detected"])
        """
        from code_analysis.ast_node_types import ERROR_NODE_TYPES

        def check_node(node: Node) -> bool:
            if self.get_node_type(node) in ERROR_NODE_TYPES:
                return True
            for child in self.get_node_children(node):
                if check_node(child):
                    return True
            return False

        return check_node(root)

    def has_syntax_errors(self) -> bool:
        """
        Check if the parsed code has syntax errors.

        Returns:
            True if syntax errors are detected, False otherwise
        """
        if not self.ast:
            return True

        return self._check_syntax_errors(self.ast)

    def _extract_parameters_generic(
        self,
        node: Node,
        config: Optional[dict] = None,
    ) -> List[MethodParameter]:
        """
        Generic parameter extraction for methods/functions.

        Provides a configurable implementation that works across multiple languages
        by iterating through parameter list nodes and extracting parameter names/types.

        Args:
            node: AST node representing the function/method (must contain parameter list child)
            config: Optional configuration dictionary with keys:
                   - param_list_types: list of node types for parameter lists
                     (default: ["parameter_list", "formal_parameters", "parameters"])
                   - param_node_types: list of node types for individual parameters
                     (default: PARAMETER_NODE_TYPES from ast_node_types)
                   - name_node_types: list of node types for parameter names
                     (default: IDENTIFIER_NODE_TYPES from ast_node_types)
                   - type_node_types: list of node types for parameter types
                     (default: ["type", "type_annotation"])
                   - default_node_types: list of node types for default values
                     (e.g., ["equals_value_clause", "assignment_pattern"])
                   - splat_types: list of special parameter types like *args, **kwargs
                     (e.g., ["list_splat_pattern", "dictionary_splat_pattern", "rest_pattern"])

        Returns:
            List of MethodParameter objects

        Usage examples:
            >>> # C#: Simple usage with parameter nodes
            >>> config = {
            ...     "param_list_types": ["parameter_list"],
            ...     "param_node_types": ["parameter"],
            ...     "name_node_types": ["identifier"],
            ...     "type_node_types": ["type"]
            ... }
            >>> parameters = self._extract_parameters_generic(node, config)

            >>> # Python: Handle *args, **kwargs, and default parameters
            >>> config = {
            ...     "param_list_types": ["parameters"],
            ...     "param_node_types": ["identifier", "default_parameter", "typed_parameter"],
            ...     "splat_types": ["list_splat_pattern", "dictionary_splat_pattern"]
            ... }
            >>> parameters = self._extract_parameters_generic(node, config)

            >>> # JavaScript: Handle rest parameters and default values
            >>> config = {
            ...     "param_list_types": ["formal_parameters"],
            ...     "param_node_types": ["identifier", "assignment_pattern", "rest_pattern"]
            ... }
            >>> parameters = self._extract_parameters_generic(node, config)

        Note:
            Subclasses should define language-specific configs and call this method.
        """
        from code_analysis.ast_node_types import PARAMETER_NODE_TYPES, IDENTIFIER_NODE_TYPES

        # Apply default configuration
        if config is None:
            config = {}

        param_list_types = config.get("param_list_types",
                                      ["parameter_list", "formal_parameters", "parameters"])
        param_node_types = config.get("param_node_types", list(PARAMETER_NODE_TYPES))
        name_node_types = config.get("name_node_types", list(IDENTIFIER_NODE_TYPES))
        type_node_types = config.get("type_node_types", ["type", "type_annotation"])
        default_node_types = config.get("default_node_types",
                                       ["equals_value_clause", "assignment_pattern"])
        splat_types = config.get("splat_types", [])

        params = []

        # Check if the node itself is a parameter list, or if we need to find one
        param_list_nodes = []
        if self.get_node_type(node) in param_list_types:
            # Node itself is the parameter list
            param_list_nodes = [node]
        else:
            # Find parameter_list node among children
            for child in self.get_node_children(node):
                if self.get_node_type(child) in param_list_types:
                    param_list_nodes.append(child)

        # Process each parameter list node
        for param_list_node in param_list_nodes:
            # Iterate through parameters
            for param_child in self.get_node_children(param_list_node):
                param_type_str = self.get_node_type(param_child)

                # Skip punctuation nodes (commas, parentheses, etc.)
                if param_type_str in [",", "(", ")", ":", ";"]:
                    continue

                # Handle splat/rest parameters (Python *args, **kwargs; JS ...rest)
                if param_type_str in splat_types:
                    for splat_child in self.get_node_children(param_child):
                        splat_type = self.get_node_type(splat_child)
                        if splat_type in name_node_types:
                            params.append(MethodParameter(name=self.get_text(splat_child)))
                            break
                    continue

                # Handle default/assignment patterns (Python name=value, JS name=value)
                if param_type_str in default_node_types:
                    for default_child in self.get_node_children(param_child):
                        default_type = self.get_node_type(default_child)
                        if default_type in name_node_types:
                            params.append(MethodParameter(name=self.get_text(default_child)))
                            break
                    continue

                # Handle simple identifiers first (direct parameter names without children)
                if param_type_str in name_node_types:
                    params.append(MethodParameter(name=self.get_text(param_child)))
                    continue

                # Check if this is a complex parameter node (C# parameter with identifier + type)
                if param_type_str in param_node_types:
                    param_name = None
                    param_type = None

                    # Extract name and type from parameter node
                    for p_child in self.get_node_children(param_child):
                        p_child_type = self.get_node_type(p_child)

                        if p_child_type in name_node_types:
                            param_name = self.get_text(p_child)
                        elif any(type_pattern in p_child_type for type_pattern in type_node_types):
                            param_type = self.get_text(p_child)

                    if param_name:
                        params.append(MethodParameter(name=param_name, type=param_type))

        return params

    def _extract_fields_generic(
        self,
        class_node: Node,
        field_node_types: Optional[List[str]] = None,
    ) -> List[FieldInfo]:
        """
        Generic field extraction for classes.

        Provides a common implementation for extracting field/property information
        from class nodes across multiple languages.

        Args:
            class_node: AST node representing the class
            field_node_types: Optional list of node types representing fields.
                            If None, uses default: ["field_declaration", "property_declaration"]

        Returns:
            List of FieldInfo objects

        Usage in subclass:
            >>> fields = self._extract_fields_generic(class_node)
            >>> # Or with custom node types:
            >>> fields = self._extract_fields_generic(class_node, ["variable_declaration", "field"])

        Note:
            This is a basic implementation. Subclasses should override for
            language-specific field patterns (e.g., C# properties, Python class variables).
        """
        from code_analysis.ast_node_types import IDENTIFIER_NODE_TYPES

        if field_node_types is None:
            field_node_types = ["field_declaration", "property_declaration", "variable_declaration"]

        fields: List[Any] = []

        # Walk through class body looking for field declarations
        for child in self.get_node_children(class_node):
            child_type = self.get_node_type(child)

            # Check for declaration_list, class_body, or similar containers
            if child_type in ["declaration_list", "class_body", "block"]:
                for member in self.get_node_children(child):
                    member_type = self.get_node_type(member)

                    if member_type in field_node_types:
                        field = self._extract_single_field(member)
                        if field:
                            fields.append(field)

            # Direct field declaration (some languages)
            elif child_type in field_node_types:
                field = self._extract_single_field(child)
                if field:
                    fields.append(field)

        return fields

    def _extract_single_field(self, field_node: Node) -> Optional[FieldInfo]:
        """
        Extract a single field from a field declaration node.

        Helper method for _extract_fields_generic().

        Args:
            field_node: AST node representing a field/property declaration

        Returns:
            FieldInfo object if extraction successful, None otherwise
        """
        from code_analysis.ast_node_types import IDENTIFIER_NODE_TYPES

        field_name = None
        field_type = None

        for child in self.get_node_children(field_node):
            child_type = self.get_node_type(child)

            if child_type in IDENTIFIER_NODE_TYPES:
                field_name = self.get_text(child)
            elif child_type == "type" or "type" in child_type:
                field_type = self.get_text(child)

        if field_name:
            return FieldInfo(name=field_name, type=field_type)

        return None
