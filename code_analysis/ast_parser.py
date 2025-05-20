"""
ASTParser wraps Tree-Sitter for parsing source code into ASTs.
Supports multiple languages via poetry-installed language packages.
"""
import tree_sitter_c_sharp as tscsharp
import tree_sitter_javascript as tsjavascript
import tree_sitter_python as tspython
import tree_sitter_ruby as tsruby
from tree_sitter import Language, Parser

LANGUAGE_OBJECTS = {
    "python": Language(tspython.language()),
    "javascript": Language(tsjavascript.language()),
    "typescript": Language(tsjavascript.language()),
    "csharp": Language(tscsharp.language()),
    "c_sharp": Language(tscsharp.language()),
    "ruby": Language(tsruby.language()),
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
