"""
Centralized AST Node Type Definitions.

This module provides shared constants for Tree-sitter AST node types
used across analyzers and metric extractors. Centralizing these definitions
eliminates duplication and ensures consistency.

Node types are organized by their semantic purpose rather than language,
allowing code that works across multiple language analyzers.
"""

from typing import Set

# Method/Function Declaration Node Types
# Used by: MethodLengthExtractor, BaseAnalyzer, various analyzers
METHOD_NODE_TYPES: Set[str] = {
    "method_declaration",  # C#, Java
    "function_definition",  # Python
    "function_declaration",  # JavaScript, TypeScript, C
    "arrow_function",  # JavaScript, TypeScript
    "function",  # Ruby
    "method",  # Ruby
}

# Method Call/Invocation Node Types
# Used by: RFCExtractor, CallGraphExtractor, FanInOutExtractor
METHOD_CALL_NODE_TYPES: Set[str] = {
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

# Class Declaration Node Types
# Used by: Various analyzers, InheritanceExtractor, CBOExtractor
CLASS_NODE_TYPES: Set[str] = {
    "class_declaration",  # C#, Java, TypeScript
    "class_definition",  # Python
    "class",  # Ruby, generic
    "struct_declaration",  # C#
    "interface_declaration",  # C#, Java, TypeScript
    "enum_declaration",  # C#, Java
}

# Control Flow Node Types (for Cyclomatic Complexity)
# Used by: CyclomaticComplexityExtractor, NestingDepthExtractor
CONTROL_FLOW_NODE_TYPES: Set[str] = {
    "if_statement",
    "elif_statement",
    "else_statement",
    "for_statement",
    "while_statement",
    "do_statement",
    "switch_statement",
    "case_statement",
    "try_statement",
    "catch_clause",
    "except_clause",
    "conditional_expression",  # Ternary operators
}

# Parameter Node Types
# Used by: BaseAnalyzer parameter extraction
PARAMETER_NODE_TYPES: Set[str] = {
    "parameter",
    "parameter_declaration",
    "formal_parameter",
    "required_parameter",
    "optional_parameter",
}

# Identifier Node Types
# Used broadly across analyzers for name extraction
IDENTIFIER_NODE_TYPES: Set[str] = {
    "identifier",
    "name",
    "simple_identifier",
}

# Error Node Types
# Used by: Syntax error checking across analyzers
ERROR_NODE_TYPES: Set[str] = {
    "ERROR",
    "error",
}

# Import/Using/Dependency Node Types
# Used by: DependencyExtractors
IMPORT_NODE_TYPES: Set[str] = {
    "import_statement",  # Python, JavaScript
    "import_declaration",  # TypeScript, Java
    "using_directive",  # C#
    "require_call",  # Ruby, Node.js
}

# Comment Node Types
# Used by: CommentDensityExtractor
COMMENT_NODE_TYPES: Set[str] = {
    "comment",
    "line_comment",
    "block_comment",
    "documentation_comment",
}
