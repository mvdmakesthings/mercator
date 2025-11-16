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


def test_lazy_loading():
    """Test lazy loading of AST and parser."""
    from unittest.mock import MagicMock, patch

    # Mock the get_ast_parser function where it's imported in base.py
    with patch('code_analysis.analyzers.base.get_ast_parser') as mock_get_ast_parser:
        mock_parser = MagicMock()
        mock_root_node = MagicMock()
        mock_parser.parse.return_value = mock_root_node
        mock_get_ast_parser.return_value = mock_parser

        analyzer = MockAnalyzer("/test/file.py", "class Test:\n    pass")

        # Verify lazy loading properties exist
        assert hasattr(analyzer, "ast")
        assert hasattr(analyzer, "parser")

        # Access the properties to trigger lazy loading
        parser = analyzer.parser
        ast = analyzer.ast

        # Verify they return the mocked values
        assert parser == mock_parser
        assert ast == mock_root_node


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


def test_analyze_with_syntax_errors():
    """Test analyze() method with syntax errors."""
    from unittest.mock import MagicMock, patch

    analyzer = MockAnalyzer("/test/file.py", "invalid syntax {{{")

    # Mock has_syntax_errors to return True
    with patch.object(analyzer, 'has_syntax_errors', return_value=True):
        result = analyzer.analyze()

        assert result.filepath == "/test/file.py"
        assert result.language == "mock"
        assert result.classes == []
        assert result.functions == []
        assert result.dependencies == []
        assert result.metrics == {}
        assert result.code_smells == []
        assert len(result.errors) == 1
        assert "Syntax error" in result.errors[0]


def test_analyze_with_metrics_disabled():
    """Test analyze() with metrics calculation disabled."""
    from unittest.mock import MagicMock, patch, PropertyMock

    config = AnalyzerConfig(calculate_metrics=False, detect_code_smells=True)
    analyzer = MockAnalyzer("/test/file.py", "class Test:\n    pass", config)

    # Create mock AST
    mock_ast = MagicMock()
    mock_ast.type = "root"

    # Mock the dependencies - need to patch ast as a property
    with patch.object(analyzer, 'has_syntax_errors', return_value=False), \
         patch.object(type(analyzer), 'ast', new_callable=PropertyMock, return_value=mock_ast), \
         patch.object(analyzer, 'extract_classes', return_value=[]), \
         patch.object(analyzer, 'extract_functions', return_value=[]), \
         patch.object(analyzer, 'extract_dependencies', return_value=[]), \
         patch('code_analysis.analyzers.base.detect_code_smells', return_value=[]):

        result = analyzer.analyze()

        assert result.metrics == {}
        assert result.code_smells == []


def test_analyze_with_code_smells_disabled():
    """Test analyze() with code smell detection disabled."""
    from unittest.mock import MagicMock, patch, PropertyMock
    from code_analysis.metrics.models import FileMetricsResult

    config = AnalyzerConfig(calculate_metrics=True, detect_code_smells=False)
    analyzer = MockAnalyzer("/test/file.py", "class Test:\n    pass", config)

    mock_metrics_result = FileMetricsResult(
        filepath="/test/file.py",
        metrics={"loc": 2},
        evaluations=[]
    )

    # Create mock AST
    mock_ast = MagicMock()
    mock_ast.type = "root"

    # Mock the dependencies - need to patch ast as a property
    with patch.object(analyzer, 'has_syntax_errors', return_value=False), \
         patch.object(type(analyzer), 'ast', new_callable=PropertyMock, return_value=mock_ast), \
         patch.object(analyzer, 'extract_classes', return_value=[]), \
         patch.object(analyzer, 'extract_functions', return_value=[]), \
         patch.object(analyzer, 'extract_dependencies', return_value=[]), \
         patch('code_analysis.analyzers.base.MetricsPipeline') as mock_pipeline:

        mock_instance = MagicMock()
        mock_instance.calculate_file_metrics.return_value = mock_metrics_result
        mock_pipeline.return_value = mock_instance

        result = analyzer.analyze()

        assert result.code_smells == []
        assert result.metrics == {"loc": 2}


def test_extract_class_info_defaults():
    """Test extract_class_info() with default implementation."""
    from unittest.mock import MagicMock

    analyzer = MockAnalyzer("/test/file.py", "class Test:\n    pass")

    # Create mock nodes
    class MockNode:
        def __init__(self):
            self.type = "class_definition"
            self.start_byte = 0
            self.end_byte = 10

    node = MockNode()
    siblings = [node]

    class_info = analyzer.extract_class_info(node, siblings, 0)

    assert class_info is not None
    assert class_info.name == ""  # Default empty name
    assert class_info.methods == []
    assert class_info.fields is None
    assert class_info.bases is None


def test_extract_function_info_defaults():
    """Test extract_function_info() with default implementation."""
    from unittest.mock import MagicMock

    code = "def test():\n    pass"
    analyzer = MockAnalyzer("/test/file.py", code)

    # Create mock nodes
    class MockNode:
        def __init__(self):
            self.type = "function_definition"
            self.start_byte = 0
            self.end_byte = 20

    node = MockNode()
    siblings = [node]

    func_info = analyzer.extract_function_info(node, siblings, 0)

    assert func_info is not None
    assert func_info.name == ""  # Default empty name
    assert func_info.signature == code[:20]  # get_text extracts from code
    assert func_info.parameters == []
    assert func_info.metrics is None


def test_is_class_child_with_parent_traversal():
    """Test is_class_child() with parent traversal."""
    analyzer = MockAnalyzer("/test/file.py", "class Test:\n    def method():\n        pass")

    # Create mock node hierarchy
    class MockNode:
        def __init__(self, type_, parent=None):
            self.type = type_
            self.parent = parent

    class_node = MockNode("class_definition")
    method_node = MockNode("method_definition", parent=class_node)
    statement_node = MockNode("statement", parent=method_node)

    # statement_node should find class_definition in parent chain
    assert analyzer.is_class_child(statement_node) is True

    # method_node should find class_definition as direct parent
    assert analyzer.is_class_child(method_node) is True

    # class_node has no class parent
    assert analyzer.is_class_child(class_node) is False

    # Node with no parent
    orphan = MockNode("identifier")
    assert analyzer.is_class_child(orphan) is False


def test_default_extract_methods():
    """Test default implementations of extract methods."""
    from unittest.mock import MagicMock

    analyzer = MockAnalyzer("/test/file.py", "")
    mock_node = MagicMock()

    # Test default extract_classes
    assert analyzer.extract_classes(mock_node) == []

    # Test default extract_functions
    assert analyzer.extract_functions(mock_node) == []

    # Test default extract_dependencies
    assert analyzer.extract_dependencies() == []


def test_get_text():
    """Test get_text() method."""
    code = "class Test:\n    def method():\n        pass"
    analyzer = MockAnalyzer("/test/file.py", code)

    class MockNode:
        def __init__(self, start, end):
            self.start_byte = start
            self.end_byte = end

    # Extract "class Test:"
    node = MockNode(0, 11)
    assert analyzer.get_text(node) == "class Test:"

    # Extract "def method():"
    node = MockNode(16, 29)
    assert analyzer.get_text(node) == "def method():"


def test_check_syntax_errors():
    """Test _check_syntax_errors() helper method."""
    analyzer = MockAnalyzer("/test/file.py", "")

    class MockNode:
        def __init__(self, type_, children=None):
            self.type = type_
            self.children = children or []

    # Tree without errors
    node = MockNode("root", [
        MockNode("class_definition"),
        MockNode("function_definition")
    ])
    assert analyzer._check_syntax_errors(node) is False

    # Tree with ERROR node at root
    error_node = MockNode("ERROR")
    assert analyzer._check_syntax_errors(error_node) is True

    # Tree with ERROR node nested
    nested_error = MockNode("root", [
        MockNode("class_definition", [
            MockNode("ERROR")
        ])
    ])
    assert analyzer._check_syntax_errors(nested_error) is True


def test_has_syntax_errors():
    """Test has_syntax_errors() method."""
    from unittest.mock import MagicMock, patch, PropertyMock

    analyzer = MockAnalyzer("/test/file.py", "valid code")

    # Mock ast to return None
    with patch.object(type(analyzer), 'ast', new_callable=PropertyMock, return_value=None):
        assert analyzer.has_syntax_errors() is True

    # Mock ast with valid tree
    class MockNode:
        def __init__(self):
            self.type = "root"
            self.children = []

    with patch.object(type(analyzer), 'ast', new_callable=PropertyMock, return_value=MockNode()), \
         patch.object(analyzer, '_check_syntax_errors', return_value=False):
        assert analyzer.has_syntax_errors() is False

    # Mock ast with error tree
    with patch.object(type(analyzer), 'ast', new_callable=PropertyMock, return_value=MockNode()), \
         patch.object(analyzer, '_check_syntax_errors', return_value=True):
        assert analyzer.has_syntax_errors() is True


def test_extract_parameters_generic_csharp_style():
    """Test _extract_parameters_generic() with C# style configuration."""
    from code_analysis.models import MethodParameter

    analyzer = MockAnalyzer("/test/file.cs", "void Method(int x, string y)")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self.start_byte = 0
            self.end_byte = len(text)
            self._text = text

    # Mock C# parameter structure: method -> parameter_list -> parameters
    param1_name = MockNode("identifier", text="x")
    param1_type = MockNode("type", text="int")
    param1 = MockNode("parameter", [param1_type, param1_name])

    param2_name = MockNode("identifier", text="y")
    param2_type = MockNode("type", text="string")
    param2 = MockNode("parameter", [param2_type, param2_name])

    param_list = MockNode("parameter_list", [param1, MockNode(","), param2])
    method_node = MockNode("method_declaration", [param_list])

    # Override get_text to return the text attribute
    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    config = {
        "param_list_types": ["parameter_list"],
        "param_node_types": ["parameter"],
        "name_node_types": ["identifier"],
        "type_node_types": ["type"]
    }

    params = analyzer._extract_parameters_generic(method_node, config)

    assert len(params) == 2
    assert params[0].name == "x"
    assert params[0].type == "int"
    assert params[1].name == "y"
    assert params[1].type == "string"


def test_extract_parameters_generic_python_style():
    """Test _extract_parameters_generic() with Python style (splat parameters)."""
    from code_analysis.models import MethodParameter

    analyzer = MockAnalyzer("/test/file.py", "def func(*args, **kwargs)")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Mock Python splat parameter structure
    args_name = MockNode("identifier", text="args")
    args_splat = MockNode("list_splat_pattern", [args_name])

    kwargs_name = MockNode("identifier", text="kwargs")
    kwargs_splat = MockNode("dictionary_splat_pattern", [kwargs_name])

    param_list = MockNode("parameters", [args_splat, MockNode(","), kwargs_splat])
    func_node = MockNode("function_definition", [param_list])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    config = {
        "param_list_types": ["parameters"],
        "param_node_types": ["identifier", "list_splat_pattern", "dictionary_splat_pattern"],
        "name_node_types": ["identifier"],
        "splat_types": ["list_splat_pattern", "dictionary_splat_pattern"]
    }

    params = analyzer._extract_parameters_generic(func_node, config)

    assert len(params) == 2
    assert params[0].name == "args"
    assert params[1].name == "kwargs"


def test_extract_parameters_generic_javascript_style():
    """Test _extract_parameters_generic() with JavaScript style (default/rest parameters)."""
    from code_analysis.models import MethodParameter

    analyzer = MockAnalyzer("/test/file.js", "function test(x = 5, ...rest)")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Mock JavaScript default parameter
    default_name = MockNode("identifier", text="x")
    default_param = MockNode("assignment_pattern", [default_name, MockNode("number", text="5")])

    # Mock rest parameter
    rest_name = MockNode("identifier", text="rest")
    rest_param = MockNode("rest_pattern", [rest_name])

    param_list = MockNode("formal_parameters", [default_param, MockNode(","), rest_param])
    func_node = MockNode("function_declaration", [param_list])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    config = {
        "param_list_types": ["formal_parameters"],
        "param_node_types": ["identifier", "assignment_pattern", "rest_pattern"],
        "name_node_types": ["identifier"],
        "default_node_types": ["assignment_pattern"],
        "splat_types": ["rest_pattern"]
    }

    params = analyzer._extract_parameters_generic(func_node, config)

    assert len(params) == 2
    assert params[0].name == "x"
    assert params[1].name == "rest"


def test_extract_parameters_generic_direct_identifiers():
    """Test _extract_parameters_generic() with simple direct identifiers."""
    from code_analysis.models import MethodParameter

    analyzer = MockAnalyzer("/test/file.js", "function test(a, b, c)")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Simple identifiers as direct children
    param_a = MockNode("identifier", text="a")
    param_b = MockNode("identifier", text="b")
    param_c = MockNode("identifier", text="c")

    param_list = MockNode("formal_parameters", [param_a, MockNode(","), param_b, MockNode(","), param_c])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    config = {
        "param_list_types": ["formal_parameters"],
        "name_node_types": ["identifier"]
    }

    params = analyzer._extract_parameters_generic(param_list, config)

    assert len(params) == 3
    assert params[0].name == "a"
    assert params[1].name == "b"
    assert params[2].name == "c"


def test_extract_fields_generic():
    """Test _extract_fields_generic() with various field node types."""
    from code_analysis.models import FieldInfo

    analyzer = MockAnalyzer("/test/file.cs", "class Test { int x; string y; }")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Create field declarations
    field1_name = MockNode("identifier", text="x")
    field1_type = MockNode("type", text="int")
    field1 = MockNode("field_declaration", [field1_type, field1_name])

    field2_name = MockNode("identifier", text="y")
    field2_type = MockNode("type", text="string")
    field2 = MockNode("field_declaration", [field2_type, field2_name])

    # Create class body
    class_body = MockNode("declaration_list", [field1, field2])
    class_node = MockNode("class_declaration", [class_body])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    fields = analyzer._extract_fields_generic(class_node)

    assert len(fields) == 2
    assert fields[0].name == "x"
    assert fields[0].type == "int"
    assert fields[1].name == "y"
    assert fields[1].type == "string"


def test_extract_fields_generic_custom_node_types():
    """Test _extract_fields_generic() with custom field node types."""
    from code_analysis.models import FieldInfo

    analyzer = MockAnalyzer("/test/file.py", "class Test:\n    x: int\n    y: str")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Create variable declarations
    var1_name = MockNode("identifier", text="x")
    var1_type = MockNode("type_annotation", text="int")
    var1 = MockNode("variable_declaration", [var1_name, var1_type])

    var2_name = MockNode("identifier", text="y")
    var2_type = MockNode("type_annotation", text="str")
    var2 = MockNode("variable_declaration", [var2_name, var2_type])

    # Create class body
    class_body = MockNode("block", [var1, var2])
    class_node = MockNode("class_definition", [class_body])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    # Use custom field node types
    fields = analyzer._extract_fields_generic(class_node, field_node_types=["variable_declaration"])

    assert len(fields) == 2
    assert fields[0].name == "x"
    assert fields[1].name == "y"


def test_extract_fields_generic_direct_children():
    """Test _extract_fields_generic() with direct field children (no body container)."""
    from code_analysis.models import FieldInfo

    analyzer = MockAnalyzer("/test/file.js", "class Test { x; y; }")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Create field declarations as direct children
    field1_name = MockNode("identifier", text="x")
    field1 = MockNode("property_declaration", [field1_name])

    field2_name = MockNode("identifier", text="y")
    field2 = MockNode("property_declaration", [field2_name])

    # Class node with direct field children
    class_node = MockNode("class_declaration", [field1, field2])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    fields = analyzer._extract_fields_generic(class_node, field_node_types=["property_declaration"])

    assert len(fields) == 2
    assert fields[0].name == "x"
    assert fields[1].name == "y"


def test_extract_single_field():
    """Test _extract_single_field() helper method."""
    from code_analysis.models import FieldInfo

    analyzer = MockAnalyzer("/test/file.cs", "int x;")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Field with name and type
    field_name = MockNode("identifier", text="x")
    field_type = MockNode("type", text="int")
    field_node = MockNode("field_declaration", [field_type, field_name])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    field = analyzer._extract_single_field(field_node)

    assert field is not None
    assert field.name == "x"
    assert field.type == "int"


def test_extract_single_field_no_name():
    """Test _extract_single_field() with no identifier (should return None)."""
    analyzer = MockAnalyzer("/test/file.cs", "")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Field with only type, no name
    field_type = MockNode("type", text="int")
    field_node = MockNode("field_declaration", [field_type])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    field = analyzer._extract_single_field(field_node)

    assert field is None


def test_extract_parameters_generic_default_config():
    """Test _extract_parameters_generic() with default config (None)."""
    from code_analysis.models import MethodParameter

    analyzer = MockAnalyzer("/test/file.py", "def test(a, b):\n    pass")

    class MockNode:
        def __init__(self, type_, children=None, text=""):
            self.type = type_
            self.children = children or []
            self._text = text

    # Simple parameter list with default config
    param_a = MockNode("identifier", text="a")
    param_b = MockNode("identifier", text="b")
    param_list = MockNode("parameters", [param_a, MockNode(","), param_b])

    def mock_get_text(node):
        return node._text

    analyzer.get_text = mock_get_text

    # Call with None config to trigger default config creation
    params = analyzer._extract_parameters_generic(param_list, config=None)

    assert len(params) == 2
    assert params[0].name == "a"
    assert params[1].name == "b"


def test_get_documentation_returns_none_when_disabled():
    """Test get_documentation() returns None when extract_documentation is disabled."""
    from code_analysis.models import Documentation

    config = AnalyzerConfig(extract_documentation=False)
    analyzer = MockAnalyzer("/test/file.py", "# comment\nclass Test:\n    pass", config)

    class MockNode:
        def __init__(self, type_, text):
            self.type = type_
            self.text = text
            self.start_byte = 0
            self.end_byte = len(text)

    comment_node = MockNode("comment", "# Class comment")
    class_node = MockNode("class_definition", "class Test:")

    # Should return None because extract_documentation is False
    doc = analyzer.get_documentation(class_node, [comment_node, class_node], 1)
    assert doc is None
