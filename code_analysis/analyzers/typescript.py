"""
Analyzer for TypeScript source files.
"""

from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.analyzers.utils import (
    ClassExtractionConfig,
    ClassInfoBuilder,
    FieldExtractor,
)

from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    MethodParameter,
)

# TypeScript parameter extraction configuration
TYPESCRIPT_PARAM_CONFIG = {
    "param_list_types": ["formal_parameters"],
    "param_node_types": ["required_parameter", "optional_parameter", "rest_pattern"],
    "name_node_types": ["identifier"],
    "type_node_types": ["type_annotation"],
    "default_node_types": ["assignment_pattern"],
    "splat_types": ["rest_pattern"],
}

# TypeScript class extraction configuration
TYPESCRIPT_CLASS_CONFIG = ClassExtractionConfig(
    name_node_types={"identifier", "type_identifier"},
    base_node_types={"extends_clause"},
    body_node_types={"class_body"},
    method_node_types={"method_definition"},
    field_node_types={"field_definition", "public_field_definition"},
)


class TypeScriptClassInfoBuilder(ClassInfoBuilder):
    """
    TypeScript-specific class info builder that handles generics and type parameters.
    """

    def extract(self, node, siblings, idx, post_process_method=None):
        """
        Extract class information with TypeScript-specific features.

        Args:
            node: The class declaration AST node
            siblings: Sibling nodes for context
            idx: Index of this node among siblings
            post_process_method: Optional callback for processing methods

        Returns:
            ClassInfo with TypeScript-specific attributes (generics, inheritance)
        """
        # Call parent implementation to get base class info
        class_info = super().extract(node, siblings, idx, post_process_method)

        # Extract TypeScript-specific generics (<T, U, etc.>)
        generics = []
        base_types = []

        for child in self.analyzer.get_node_children(node):
            child_type = self.analyzer.get_node_type(child)

            # Extract generics from type_parameters
            if child_type == "type_parameters":
                for param in self.analyzer.get_node_children(child):
                    if self.analyzer.get_node_type(param) == "type_parameter":
                        generics.append(self.analyzer.get_text(param))

            # Extract base classes from class_heritage
            elif child_type == "class_heritage":
                # TypeScript has: class_heritage -> extends_clause -> identifier
                for heritage_child in self.analyzer.get_node_children(child):
                    if self.analyzer.get_node_type(heritage_child) == "extends_clause":
                        for base_child in self.analyzer.get_node_children(heritage_child):
                            base_type = self.analyzer.get_node_type(base_child)
                            if base_type in {"identifier", "type_identifier"}:
                                base_types.append(self.analyzer.get_text(base_child))

        class_info.generics = generics if generics else None
        class_info.bases = base_types if base_types else class_info.bases
        return class_info


class TypeScriptAnalyzer(JavaScriptAnalyzer):
    """
    Analyzer for TypeScript source files.
    Extends JavaScriptAnalyzer since TypeScript is a superset of JavaScript.
    """

    def get_language(self) -> str:
        return "typescript"

    def extract_class_info(self, node, siblings, idx):
        """
        Extract class information from a class declaration node.
        Uses builder pattern with TypeScript-specific features (generics, type parameters).
        """
        # Use TypeScript-specific builder to extract class info
        builder = TypeScriptClassInfoBuilder(self).with_config(TYPESCRIPT_CLASS_CONFIG)
        return builder.extract(node, siblings, idx)

    def extract_function_info(self, node, siblings, idx):
        """
        Extract function information from a function declaration node.
        Extends JavaScript function extraction to handle TypeScript-specific features.
        """
        func_info = super().extract_function_info(node, siblings, idx)

        # Add TypeScript-specific features like return type
        for child in self.get_node_children(node):
            if self.get_node_type(child) == "type_annotation":
                # Skip the colon, get the actual return type
                type_children = self.get_node_children(child)
                if type_children and len(type_children) > 1:
                    func_info.return_type = self.get_text(type_children[1])

        return func_info

    def get_parameters(self, node) -> list:
        """
        Get the parameters for a function declaration node.
        Uses generic parameter extraction with TypeScript-specific type annotations.
        """
        # Use base class generic parameter extraction
        params = self._extract_parameters_generic(node, TYPESCRIPT_PARAM_CONFIG)

        # Fix parameter types to exclude the colon
        # The generic extraction gets ': number' but we want 'number'
        for param in params:
            if param.type and param.type.startswith(':'):
                # Remove leading colon and whitespace
                param.type = param.type.lstrip(': ')

        return params

    def extract_dependencies(self) -> list:
        """
        Extract import dependencies from the code.
        Extends JavaScript dependency extraction to handle TypeScript-specific imports.
        """
        deps = super().extract_dependencies()

        # Add TypeScript-specific imports (type imports)
        root = self.ast  # Use base class's parsed AST
        for node in self.get_node_children(root):
            if self.get_node_type(node) == "import_type":
                for child in self.get_node_children(node):
                    if self.get_node_type(child) == "string":
                        deps.append(self.get_text(child).strip('"\''))
        return deps