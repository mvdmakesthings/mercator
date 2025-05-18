"""
ASTParser wraps Tree-Sitter for parsing source code into ASTs.
Supports multiple languages via language parameter.
"""
from tree_sitter import Language, Parser

LANGUAGE_MAPPING = {
    "python": "tree_sitter_python",
    "javascript": "tree_sitter_javascript",
    "typescript": "tree_sitter_javascript",  # Typescript handled as JS superset
    "c_sharp": "tree_sitter_c_sharp",
    "ruby": "tree_sitter_ruby",
}

class ASTParser:
    def __init__(self, language: str):
        """
        Initialize Tree-Sitter parser for the given language.
        """
        module_name = LANGUAGE_MAPPING.get(language)
        if not module_name:
            raise ValueError(f"Unsupported language: {language}")
        self.language = language
        self.parser = Parser()
        # Dynamically import the language module
        lang_mod = __import__(module_name)
        self.parser.set_language(lang_mod.language())

    def parse(self, code: str):
        """
        Parse code and return the AST root node.
        """
        tree = self.parser.parse(bytes(code, "utf8"))
        return tree.root_node
