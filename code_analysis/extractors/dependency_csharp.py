"""
Dependency extractor for C# using Tree-sitter AST.
Extracts using directives, base classes/interfaces, and fully qualified type references.
"""
# pylint: disable=line-too-long
from code_analysis.ast_parser import ASTParser
from code_analysis.models import Dependency

class CSharpDependencyExtractor:
    """Extracts dependencies from C# source code using Tree-Sitter ASTs."""
    def __init__(self, code: str):
        self.code = code
        self.parser = ASTParser("csharp")
        self.tree = self.parser.parse(code)
        self.dependencies = set()

    def extract(self):
        """Extract using directives, base classes/interfaces, and qualified type references."""
        root = self.tree
        def get_text(node):
            return self.code[node.start_byte:node.end_byte]
        def walk(node):
            # Using directives
            if node.type == "using_directive":
                for child in node.children:
                    if child.type in ("identifier", "qualified_name"):
                        self.dependencies.add((get_text(child), "using"))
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
        return [Dependency(name=name, type=dep_type, resolved=False) for name, dep_type in self.dependencies]
