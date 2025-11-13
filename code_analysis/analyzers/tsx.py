"""
Analyzer for TSX (TypeScript with JSX) source files.

TSX extends TypeScript with JSX syntax for React components. This analyzer
handles TSX files by using the TSX-specific tree-sitter parser while
leveraging the same extraction logic as TypeScript.

Key differences from TypeScript analyzer:
- Uses tree_sitter_typescript.language_tsx() parser
- Handles JSX elements gracefully (they're part of the AST but not extracted as classes)
- Function components are extracted as regular functions
"""

from code_analysis.analyzers.typescript import TypeScriptAnalyzer


class TSXAnalyzer(TypeScriptAnalyzer):
    """
    Analyzer for TSX (TypeScript with JSX) source files.

    Extends TypeScriptAnalyzer since TSX is TypeScript + JSX syntax.
    The main difference is using the TSX parser which understands JSX elements.

    JSX elements (e.g., <div>, <Component />) are parsed as part of the AST
    but are not extracted as classes or functions. We only extract:
    - TypeScript classes
    - Functions (including React function components)
    - TypeScript interfaces

    JSX syntax is gracefully handled by the parser and doesn't break extraction.
    """

    def get_language(self) -> str:
        """
        Returns the language identifier for TSX.

        This ensures the analyzer uses the TSX parser from tree-sitter-typescript
        which understands JSX syntax.
        """
        return "tsx"
