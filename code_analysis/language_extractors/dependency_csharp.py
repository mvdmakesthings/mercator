"""
Dependency extractor for C# using Tree-sitter AST.
Extracts using directives, base classes/interfaces, and fully qualified type references.
"""
# pylint: disable=line-too-long
from __future__ import annotations

from typing import Any, List, Optional, Set, Tuple

from code_analysis.analyzers.ast_parser import get_ast_parser
from code_analysis.models import CodeImport
from code_analysis.utils.logging_utils import get_logger

logger = get_logger(__name__)


class CSharpDependencyExtractor:
    """Extracts dependencies from C# source code using Tree-Sitter ASTs."""

    def __init__(self, code: str) -> None:
        self.code = code
        self.parser = get_ast_parser("csharp")
        self.tree = self.parser.parse(code)
        self.dependencies: Set[Tuple[str, str]] = set()

    def extract(self) -> List[CodeImport]:
        """Extract using directives, base classes/interfaces, and qualified type references."""
        root = self.tree

        def get_text(node: Any) -> str:
            return self.code[node.start_byte : node.end_byte]

        def get_qualified_name(node: Any) -> Optional[str]:
            if node.type == "qualified_name":
                parts = []
                for child in node.children:
                    if child.type in ("identifier", "qualified_name"):
                        parts.append(get_qualified_name(child))
                return ".".join(filter(None, parts))
            elif node.type == "identifier":
                return get_text(node)
            return None

        def walk(node: Any) -> None:
            # Debug: log node type and text
            logger.debug("NODE: %s TEXT: %s", node.type, get_text(node))
            # Using directives
            if node.type == "using_directive":
                logger.debug("USING_DIRECTIVE: %s", get_text(node))
                for child in node.children:
                    logger.debug("  CHILD: %s TEXT: %s", child.type, get_text(child))
                    if child.type == "identifier":
                        self.dependencies.add((get_text(child), "using"))
                    elif child.type == "qualified_name":
                        name = get_qualified_name(child)
                        logger.debug("    QUALIFIED_NAME: %s", name)
                        if name:
                            self.dependencies.add((name, "using"))
            # Base classes/interfaces
            if node.type == "base_list":
                for child in node.children:
                    if child.type == "identifier":
                        self.dependencies.add((get_text(child), "base"))
            # Fully qualified type references (e.g., System.Console, System.Console.WriteLine)
            if node.type in ("qualified_name", "member_access_expression"):
                self.dependencies.add((get_text(node), "qualified"))
            for child in node.children:
                walk(child)

        walk(root)
        return [
            CodeImport(name=name, type=dep_type, resolved=False)
            for name, dep_type in self.dependencies
        ]
