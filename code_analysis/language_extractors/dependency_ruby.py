"""
Dependency extractor for Ruby using Tree-sitter AST.
Extracts require/require_relative statements, gem dependencies, and module mixins.
"""
from __future__ import annotations

from typing import Any, Callable, List, Set, Tuple

from code_analysis.analyzers.ast_parser import get_ast_parser
from code_analysis.models import CodeImport
from code_analysis.utils.logging_utils import get_logger

logger = get_logger(__name__)


class RubyDependencyExtractor:
    """Extracts dependencies from Ruby source code using Tree-Sitter ASTs."""

    def __init__(self, code: str) -> None:
        self.code = code
        self.parser = get_ast_parser("ruby")
        self.tree = self.parser.parse(code)
        self.dependencies: Set[Tuple[str, str]] = set()

    def extract(self) -> List[CodeImport]:
        """
        Extract all dependency declarations from Ruby source code.

        Identifies and extracts:
        - require statements (external library imports)
        - require_relative statements (local file imports)
        - gem declarations (Gemfile-style dependencies)
        - include/extend statements (module mixins)

        Returns:
            List of CodeImport objects with name, type, and resolution status
        """
        root = self.tree

        def get_text(node):
            return self.code[node.start_byte : node.end_byte]

        def walk(node):
            # Debug: log node type and text
            logger.debug("NODE: %s TEXT: %s", node.type, get_text(node))

            # Handle call nodes - these include require, require_relative, include, extend, gem
            if node.type == "call":
                self._process_call_node(node, get_text)

            # Recursively walk children
            for child in node.children:
                walk(child)

        walk(root)
        return [
            CodeImport(name=name, type=dep_type, resolved=False)
            for name, dep_type in self.dependencies
        ]

    def _process_call_node(self, call_node: Any, get_text: Callable[[Any], str]) -> None:
        """
        Process a call node to extract dependency information.

        Handles:
        - require 'module_name'
        - require_relative './local_file'
        - gem 'gem_name', '~> 1.0'
        - include ModuleName
        - extend ModuleName
        """
        children = list(call_node.children)
        if not children:
            return

        # Get the method name (first identifier child)
        method_name = None
        for child in children:
            if child.type == "identifier":
                method_name = get_text(child)
                logger.debug("  CALL METHOD: %s", method_name)
                break

        if method_name not in {"require", "require_relative", "gem", "include", "extend"}:
            return

        # Extract arguments
        for child in children:
            if child.type == "argument_list":
                self._extract_arguments(child, method_name, get_text)

    def _extract_arguments(self, arg_list_node: Any, method_name: str, get_text: Callable[[Any], str]) -> None:
        """
        Extract module/gem names from argument list node.

        Processes different argument types (strings, constants, symbols) and
        adds them to the dependencies set. For gem declarations, only processes
        the first string argument (gem name), skipping version constraints.

        Args:
            arg_list_node: AST node representing the argument list
            method_name: Name of the method (require, gem, include, etc.)
            get_text: Function to extract text from AST nodes
        """
        # For gem declarations, only extract the first string argument (gem name)
        # Skip subsequent arguments (version constraints)
        first_string_processed = False

        for arg_child in arg_list_node.children:
            arg_type = arg_child.type
            logger.debug("    ARG TYPE: %s TEXT: %s", arg_type, get_text(arg_child))

            # String arguments: require "module", require_relative "./file", gem "name"
            if arg_type == "string":
                # For gem declarations, only process the first string (gem name)
                if method_name == "gem" and first_string_processed:
                    logger.debug("      SKIPPED: version constraint")
                    continue

                module_name = self._extract_string_content(arg_child, get_text)
                if module_name:
                    dep_type = self._get_dependency_type(method_name)
                    self.dependencies.add((module_name, dep_type))
                    logger.debug("      EXTRACTED: %s (%s)", module_name, dep_type)

                    if method_name == "gem":
                        first_string_processed = True

            # Constant arguments: include Walkable, extend Comparable
            elif arg_type in {"constant", "scope_resolution"}:
                module_name = get_text(arg_child)
                if module_name:
                    dep_type = "mixin" if method_name in {"include", "extend"} else method_name
                    self.dependencies.add((module_name, dep_type))
                    logger.debug("      EXTRACTED: %s (%s)", module_name, dep_type)

            # Simple symbol: gem 'rails' (handle edge case)
            elif arg_type == "simple_symbol":
                symbol_name = get_text(arg_child)
                if symbol_name.startswith(":"):
                    symbol_name = symbol_name[1:]
                if symbol_name and method_name == "gem":
                    self.dependencies.add((symbol_name, "gem"))
                    logger.debug("      EXTRACTED: %s (gem)", symbol_name)

    def _extract_string_content(self, string_node: Any, get_text: Callable[[Any], str]) -> str:
        """
        Extract the actual content from a string node, removing quotes.

        Handles:
        - Single-quoted strings: 'module'
        - Double-quoted strings: "module"
        - String content nodes
        """
        full_text = get_text(string_node)

        # Check if node has string_content child (newer Tree-sitter)
        for child in string_node.children:
            if child.type == "string_content":
                return get_text(child)

        # Fall back to removing quotes manually
        if full_text:
            # Remove surrounding quotes (single or double)
            if (full_text.startswith('"') and full_text.endswith('"')) or \
               (full_text.startswith("'") and full_text.endswith("'")):
                return full_text[1:-1]

        return full_text

    def _get_dependency_type(self, method_name: str) -> str:
        """
        Map Ruby method name to dependency type string.

        Args:
            method_name: Ruby method name (require, gem, include, etc.)

        Returns:
            Dependency type string for categorization
        """
        type_map = {
            "require": "require",
            "require_relative": "require_relative",
            "gem": "gem",
            "include": "mixin",
            "extend": "mixin"
        }
        return type_map.get(method_name, "unknown")
