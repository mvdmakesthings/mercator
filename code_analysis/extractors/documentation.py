"""
DocumentationExtractor extracts docstrings and comments from source code.
"""

from code_analysis.ast_parser import ASTParser
from code_analysis.models import Documentation

class DocumentationExtractor:
    """
    Extracts documentation blocks from code.
    """
    def extract(self, code: str, language: str = "python"):
        """
        Extract documentation blocks from code.
        Returns a list of Documentation objects.
        """
        if language != "python":
            # Only Python supported for now
            return []
        parser = ASTParser(language="python")
        root = parser.parse(code)
        docs = []
        # Traverse the AST to find module, class, and function docstrings
        def get_node_text(node):
            return code[node.start_byte:node.end_byte]
        for child in root.children:
            # Module docstring: first expression_statement with a string
            if child.type == "expression_statement" and child.child_count > 0:
                expr = child.children[0]
                if expr.type == "string":
                    summary = get_node_text(expr).strip('"\'')
                    docs.append(Documentation(summary=summary))
                    break  # Only the first string at module level is the module docstring
        # Class and function docstrings
        def visit(node):
            if node.type in ("function_definition", "class_definition"):
                # Look for first child that is an expression_statement with a string
                for c in node.children:
                    if c.type == "block":
                        for stmt in c.children:
                            if stmt.type == "expression_statement" and stmt.child_count > 0:
                                expr = stmt.children[0]
                                if expr.type == "string":
                                    summary = get_node_text(expr).strip('"\'')
                                    docs.append(Documentation(summary=summary))
                                    break
            for c in node.children:
                visit(c)
        visit(root)
        return docs

    def get_type(self):
        """Return the type of extractor."""
        return "documentation"
