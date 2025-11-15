"""
Tests for the base analyzer functionality.
"""

import pytest
from code_analysis.analyzers.base import BaseAnalyzer, AnalyzerConfig
from code_analysis.models import Documentation

class MockAnalyzer(BaseAnalyzer):
    """Mock analyzer for testing base functionality."""

    def get_language(self) -> str:
        return "mock"

    def get_class_node_types(self) -> list:
        return ["class_definition", "class_declaration"]

    def get_documentation(self, node, siblings, idx):
        """Override for testing - just use the text from the comment node"""
        if not self.config.extract_documentation:
            return None

        if idx > 0 and siblings[idx - 1].type == "comment":
            return Documentation(summary=siblings[idx - 1].text)
        return None


def test_analyzer_initialization():
    """Test analyzer initialization with different configurations."""
    code = "class Test:\n    pass"

    # Test default config
    analyzer = MockAnalyzer("/test/file.py", code)
    assert analyzer.filepath == "/test/file.py"
    assert analyzer.code == code
    assert analyzer.config.calculate_metrics is True
    assert analyzer.config.detect_code_smells is True
    assert analyzer.config.extract_documentation is True

    # Test custom config
    config = AnalyzerConfig(
        calculate_metrics=False,
        detect_code_smells=False,
        extract_documentation=False,
        max_depth=5
    )
    analyzer = MockAnalyzer("/test/file.py", code, config)
    assert analyzer.config.calculate_metrics is False
    assert analyzer.config.detect_code_smells is False
    assert analyzer.config.extract_documentation is False
    assert analyzer.config.max_depth == 5


@pytest.mark.xfail(reason="Mock language is not supported by the AST parser")
def test_lazy_loading():
    """Test lazy loading of AST and parser."""
    # We expect this test to fail since 'mock' is not a supported language
    analyzer = MockAnalyzer("/test/file.py", "class Test:\n    pass")

    # Just verify the properties exist
    assert hasattr(analyzer, "ast")
    assert hasattr(analyzer, "parser")


def test_documentation_extraction():
    """Test documentation extraction from nodes."""
    code = '''
    """Module docstring."""

    # Class comment
    class Test:
        """Class docstring."""
        pass
    '''

    analyzer = MockAnalyzer("/test/file.py", code)

    # Create mock nodes and test doc extraction
    class MockNode:
        def __init__(self, type_, text):
            self.type = type_
            self.text = text
            self.start_byte = 0
            self.end_byte = len(text)

    comment_node = MockNode("comment", "# Class comment")
    class_node = MockNode("class_definition", "class Test:")

    # Test with preceding comment
    doc = analyzer.get_documentation(class_node, [comment_node, class_node], 1)
    assert isinstance(doc, Documentation)
    assert doc.summary == "# Class comment"

    # Test with disabled documentation extraction
    analyzer.config.extract_documentation = False
    doc = analyzer.get_documentation(class_node, [comment_node, class_node], 1)
    assert doc is None


def test_ast_walking():
    """Test AST walking functionality."""
    analyzer = MockAnalyzer("/test/file.py", "class Test:\n    pass")

    class MockNode:
        def __init__(self, type_, children=None):
            self.type = type_
            self.children = children or []
            self.start_byte = 0
            self.end_byte = 1
            self.parent = None
            self.text = b""
            self.is_named = True

    # Create a simple AST structure
    child1 = MockNode("child1")
    child2 = MockNode("child2")
    root = MockNode("root", [child1, child2])

    # Test walking
    nodes = list(analyzer.walk_ast(root))
    assert len(nodes) == 3  # root + 2 children
    assert nodes[0][0].type == "root"
    assert nodes[1][0].type == "child1"
    assert nodes[2][0].type == "child2"

    # Test max depth limiting
    analyzer.config.max_depth = 0
    nodes = list(analyzer.walk_ast(root))
    assert len(nodes) == 1  # only root
    assert nodes[0][0].type == "root"


def test_node_operations():
    """Test node operation methods."""
    analyzer = MockAnalyzer("/test/file.py", "class Test:\n    pass")

    class MockNode:
        def __init__(self, type_, text="", children=None, parent=None):
            self.type = type_
            self.text = text
            self.children = children or []
            self.parent = parent
            self.start_byte = 0
            self.end_byte = len(text)

    # Test node type retrieval
    node = MockNode("test_type")
    assert analyzer.get_node_type(node) == "test_type"

    # Test children retrieval
    child = MockNode("child")
    parent = MockNode("parent", children=[child])
    assert analyzer.get_node_children(parent) == [child]

    # Test parent retrieval
    child.parent = parent
    assert analyzer.get_node_parent(child) == parent


def test_filepath_retrieval():
    """Test filepath retrieval."""
    filepath = "/test/file.py"
    analyzer = MockAnalyzer(filepath, "")
    assert analyzer.get_filepath() == filepath
