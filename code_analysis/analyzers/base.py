"""
Base class for all language analyzers.
"""

from code_analysis.models import FileAnalysisResult


class BaseAnalyzer:
    """
    Abstract base class for all language analyzers.
    Subclasses must implement the analyze() method.
    Provides generic AST helpers for reuse.
    """

    def __init__(self, filepath: str, code: str):
        self.filepath = filepath
        self.code = code

    def _get_text(self, node) -> str:
        return self.code[node.start_byte : node.end_byte]

    def _get_preceding_comment(self, siblings, idx) -> str:
        if idx > 0 and siblings[idx - 1].type == "comment":
            return self._get_text(siblings[idx - 1]).strip()
        return None

    def _walk_with_context(self, node, siblings=None, idx=0, current_namespace=None):
        """
        Walk the AST with context, yielding nodes and their context.
        
        Args:
            node: The AST node to walk
            siblings: List of sibling nodes
            idx: Index of the current node in its siblings list
            current_namespace: Current namespace context
            
        Yields:
            Tuple of (node, siblings, idx, current_namespace)
        """
        if siblings is None:
            siblings = []
        yield (node, siblings, idx, current_namespace)
        for c_idx, child in enumerate(node.children):
            yield from self._walk_with_context(
                child, node.children, c_idx, current_namespace
            )

    def analyze(self) -> FileAnalysisResult:
        """
        Analyze the file and return a FileAnalysisResult.
        """
        raise NotImplementedError

    def get_filepath(self) -> str:
        """Return the file path being analyzed."""
        return self.filepath
