"""
ClassFunctionExtractor extracts classes and functions from source code.
"""

class ClassFunctionExtractor:
    """
    Extracts classes and functions from code.
    """
    def extract(self, code: str):
        """
        Extract classes and functions from code.
        Returns (classes, functions) as lists (stub for now).
        """
        _ = code  # avoid unused argument warning
        return [], []

    def get_type(self):
        """Return the type of extractor."""
        return "class_function"
