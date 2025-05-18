"""
DocumentationExtractor extracts docstrings and comments from source code.
"""

class DocumentationExtractor:
    """
    Extracts documentation blocks from code.
    """
    def extract(self, code: str):
        """
        Extract documentation blocks from code.
        Returns a list of Documentation objects (stub for now).
        """
        _ = code  # avoid unused argument warning
        return []

    def get_type(self):
        """Return the type of extractor."""
        return "documentation"
