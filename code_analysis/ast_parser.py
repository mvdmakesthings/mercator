"""
ASTParser wraps Tree-Sitter for parsing source code into ASTs.
Supports multiple languages via language parameter.
"""
try:
    from tree_sitter import Parser
except ImportError:
    Parser = None

LANGUAGE_MAPPING = {
    "python": "tree_sitter_python",
    "javascript": "tree_sitter_javascript",
    "typescript": "tree_sitter_javascript",  # Typescript handled as JS superset
    "csharp": "tree_sitter_c_sharp",
    "c_sharp": "tree_sitter_c_sharp",
    "ruby": "tree_sitter_ruby",
}

class ASTParser:
    """
    Wrapper for Tree-Sitter parser for supported languages.
    """
    def __init__(self, language: str):
        if Parser is None:
            raise ImportError("tree_sitter is not installed.")
        module_name = LANGUAGE_MAPPING.get(language)
        if not module_name:
            raise ValueError(f"Unsupported language: {language}")
        self.language = language
        self.parser = Parser()
        lang_mod = __import__(module_name)
        self.parser.set_language(lang_mod.language())

    def parse(self, code: str):
        """
        Parse code and return the AST root node.
        """
        tree = self.parser.parse(bytes(code, "utf8"))
        return tree.root_node

    def get_language(self):
        """Return the language used by this parser."""
        return self.language
