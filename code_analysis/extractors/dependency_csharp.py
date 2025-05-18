"""
Dependency extractor for C# using Tree-sitter AST.
Extracts using directives, base classes/interfaces, and fully qualified type references.
"""
from code_analysis.ast_parser import ASTParser
from code_analysis.models import Dependency

class CSharpDependencyExtractor:
    """
    Dependency extractor for C# using Tree-sitter AST.
    Extracts using directives, base classes/interfaces, and fully qualified type references."""
    def __init__(self, code: str):
        self.code = code
        self.parser = ASTParser("csharp")
        self.tree = self.parser.parse(code)
        self.dependencies = set()

    def extract(self):
        """
        Extracts dependencies from the C# code.
        Returns a list of Dependency objects.
        """
        root = self.tree
        def get_text(node):
            return self.code[node.start_byte:node.end_byte]
        def walk(node):
            # Using directives
            if node.type == "using_directive":
                for child in node.children:
                    if child.type == "identifier" or child.type == "qualified_name":
                        self.dependencies.add((get_text(child), "using"))
            # Base classes/interfaces
            if node.type == "base_list":
                for child in node.children:
                    if child.type == "identifier":
                        self.dependencies.add((get_text(child), "base"))
            # Fully qualified type references (e.g., System.Console, System.Console.WriteLine)
            if node.type == "qualified_name" or node.type == "member_access_expression":
                self.dependencies.add((get_text(node), "qualified"))
            for child in node.children:
                walk(child)
        walk(root)
        return [Dependency(name=name, type=dep_type, resolved=False) for name, dep_type in self.dependencies]
