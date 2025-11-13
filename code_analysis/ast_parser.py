"""
ASTParser wraps Tree-Sitter for parsing source code into ASTs.
Supports multiple languages via uv-managed language packages.
"""
from tree_sitter_c_sharp import language as csharp_language
from tree_sitter_javascript import language as javascript_language
from tree_sitter_python import language as python_language
from tree_sitter_ruby import language as ruby_language
from tree_sitter_typescript import language_typescript as typescript_language
from tree_sitter_typescript import language_tsx as tsx_language
from tree_sitter import Language, Parser

LANGUAGE_OBJECTS = {
    "python": Language(python_language()),
    "javascript": Language(javascript_language()),
    "typescript": Language(typescript_language()),
    "tsx": Language(tsx_language()),
    "csharp": Language(csharp_language()),
    "c_sharp": Language(csharp_language()),
    "ruby": Language(ruby_language()),
}

# Singleton cache for ASTParser instances
_AST_PARSER_CACHE = {}


def get_ast_parser(language: str) -> "ASTParser":
    """
    Get a shared ASTParser instance for the given language.
    Ensures only one parser per language is created and reused.
    """
    if language not in _AST_PARSER_CACHE:
        _AST_PARSER_CACHE[language] = ASTParser(language)
    return _AST_PARSER_CACHE[language]


class ASTParser:
    """
    Wrapper for Tree-Sitter parser for supported languages.
    """

    def __init__(self, language: str):
        if language not in LANGUAGE_OBJECTS:
            raise ValueError(f"Unsupported language: {language}")
        self.language = language
        self.parser = Parser()
        self.parser.language = LANGUAGE_OBJECTS[language]

    def parse(self, code: str):
        """
        Parse code and return the AST root node.
        """
        tree = self.parser.parse(bytes(code, "utf8"))
        return tree.root_node

    def get_language(self):
        """Return the language used by this parser."""
        return self.language
