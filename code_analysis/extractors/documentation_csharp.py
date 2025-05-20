"""
Documentation extractor for C# using Tree-sitter AST.
Extracts doc comments for classes, methods, and fields.
"""
# pylint: disable=line-too-long
from code_analysis.ast_parser import get_ast_parser
from code_analysis.models import Documentation


class DocumentationExtractorCSharp:
    """Extracts documentation comments from C# source code using Tree-Sitter ASTs."""

    def __init__(self, code: str):
        self.code = code
        self.parser = get_ast_parser("csharp")
        self.tree = self.parser.parse(code)

    def extract(self):
        """Extract doc comments for classes, methods, fields, etc."""
        docs = []

        def get_text(node):
            return self.code[node.start_byte : node.end_byte]

        def get_preceding_comment(siblings, idx):
            if idx > 0 and siblings[idx - 1].type == "comment":
                return get_text(siblings[idx - 1]).strip()
            return None

        def walk(node, siblings=None, idx=0):
            if siblings is None:
                siblings = []
            if node.type in (
                "class_declaration",
                "struct_declaration",
                "interface_declaration",
                "enum_declaration",
            ):
                doc = get_preceding_comment(siblings, idx)
                if doc:
                    docs.append(Documentation(summary=doc))
                for c_idx, child in enumerate(node.children):
                    walk(child, node.children, c_idx)
                return
            if node.type in (
                "method_declaration",
                "field_declaration",
                "property_declaration",
            ):
                doc = get_preceding_comment(siblings, idx)
                if doc:
                    docs.append(Documentation(summary=doc))
            for c_idx, child in enumerate(node.children):
                walk(child, node.children, c_idx)

        walk(self.tree)
        return docs
