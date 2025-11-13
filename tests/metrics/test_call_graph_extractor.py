"""
Tests for CallGraphExtractor.

This extractor builds call graphs and identifies entry points for reachability analysis.
"""

import unittest
from unittest.mock import Mock

from code_analysis.metrics.extractors.call_graph import CallGraphExtractor
from code_analysis.models import ClassInfo, FieldInfo, FunctionInfo, MethodParameter


class TestCallGraphExtractor(unittest.TestCase):
    """Test suite for CallGraphExtractor."""

    def setUp(self):
        """Set up test fixtures."""
        self.extractor = CallGraphExtractor()

    def _create_mock_node(self, node_type: str, children=None, text=None):
        """Helper to create mock AST nodes."""
        node = Mock()
        node.type = node_type
        node.children = children if children is not None else []
        if text is not None:
            node.text = text.encode("utf-8") if isinstance(text, str) else text
        return node

    # ===== Basic Functionality Tests =====

    def test_extract_empty_code(self):
        """Test extraction with no classes or functions."""
        result = self.extractor.extract(
            code="", classes=[], functions=[], ast_root=None, context=None
        )

        assert result["call_graph"] == {}
        assert result["reverse_call_graph"] == {}
        assert result["entry_points"] == []
        assert result["method_locations"] == {}

    def test_extract_single_class_no_calls(self):
        """Test class with method but no calls."""
        method = FunctionInfo(
            name="DoSomething",
            signature="public void DoSomething()",
            doc=None,
            metrics=None,
            parameters=[],
            access="public",
        )

        cls = ClassInfo(name="MyClass", doc=None, methods=[method], fields=None, bases=None, access="public")

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert "MyClass.DoSomething" in result["call_graph"]
        assert result["call_graph"]["MyClass.DoSomething"] == []
        assert "MyClass.DoSomething" in result["entry_points"]  # Public method

    def test_extract_standalone_function(self):
        """Test standalone function (not in a class)."""
        func = FunctionInfo(
            name="Helper",
            signature="def Helper():",
            doc=None,
            metrics=None,
            parameters=[],
        )

        result = self.extractor.extract(
            code="", classes=[], functions=[func], ast_root=None, context=None
        )

        assert "Helper" in result["call_graph"]
        assert "Helper" in result["entry_points"]  # Standalone functions are entry points
        assert result["method_locations"]["Helper"] == (None, "Helper")

    # ===== Call Graph Construction Tests =====

    def test_build_call_graph_simple_call(self):
        """Test call graph with simple method call."""
        # Create AST structure: class MyClass { DoWork() { Helper(); } Helper() {} }
        helper_call_id = self._create_mock_node("identifier", text="Helper")
        helper_call = self._create_mock_node("call_expression", [helper_call_id])

        do_work_name = self._create_mock_node("identifier", text="DoWork")
        do_work_method = self._create_mock_node("method_declaration", [do_work_name, helper_call])

        helper_name = self._create_mock_node("identifier", text="Helper")
        helper_method = self._create_mock_node("method_declaration", [helper_name])

        class_name = self._create_mock_node("identifier", text="MyClass")
        class_node = self._create_mock_node(
            "class_declaration", [class_name, do_work_method, helper_method]
        )

        ast_root = self._create_mock_node("program", [class_node])

        # Create ClassInfo
        do_work = FunctionInfo(
            name="DoWork", signature="void DoWork()", doc=None, metrics=None, parameters=[]
        )
        helper = FunctionInfo(
            name="Helper", signature="void Helper()", doc=None, metrics=None, parameters=[]
        )
        cls = ClassInfo(name="MyClass", doc=None, methods=[do_work, helper], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=ast_root, context=None
        )

        # DoWork calls Helper
        assert "MyClass.DoWork" in result["call_graph"]
        assert "Helper" in result["call_graph"]["MyClass.DoWork"]
        assert result["call_graph"]["MyClass.Helper"] == []

    def test_build_call_graph_multiple_calls(self):
        """Test call graph with multiple method calls."""
        # Create AST: class Test { Main() { Foo(); Bar(); } Foo() {} Bar() {} }
        foo_call_id = self._create_mock_node("identifier", text="Foo")
        foo_call = self._create_mock_node("call_expression", [foo_call_id])

        bar_call_id = self._create_mock_node("identifier", text="Bar")
        bar_call = self._create_mock_node("call_expression", [bar_call_id])

        main_name = self._create_mock_node("identifier", text="Main")
        main_method = self._create_mock_node("method_declaration", [main_name, foo_call, bar_call])

        foo_name = self._create_mock_node("identifier", text="Foo")
        foo_method = self._create_mock_node("method_declaration", [foo_name])

        bar_name = self._create_mock_node("identifier", text="Bar")
        bar_method = self._create_mock_node("method_declaration", [bar_name])

        class_name = self._create_mock_node("identifier", text="Test")
        class_node = self._create_mock_node(
            "class_declaration", [class_name, main_method, foo_method, bar_method]
        )

        ast_root = self._create_mock_node("program", [class_node])

        # Create ClassInfo
        main = FunctionInfo(
            name="Main", signature="void Main()", doc=None, metrics=None, parameters=[]
        )
        foo = FunctionInfo(
            name="Foo", signature="void Foo()", doc=None, metrics=None, parameters=[]
        )
        bar = FunctionInfo(
            name="Bar", signature="void Bar()", doc=None, metrics=None, parameters=[]
        )
        cls = ClassInfo(name="Test", doc=None, methods=[main, foo, bar], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=ast_root, context=None
        )

        # Main calls both Foo and Bar
        assert "Test.Main" in result["call_graph"]
        assert "Foo" in result["call_graph"]["Test.Main"]
        assert "Bar" in result["call_graph"]["Test.Main"]
        assert len(result["call_graph"]["Test.Main"]) == 2

    def test_build_call_graph_member_access(self):
        """Test call graph with member access (obj.Method())."""
        # Create AST: class Test { Run() { obj.Execute(); } Execute() {} }
        obj_id = self._create_mock_node("identifier", text="obj")
        method_id = self._create_mock_node("identifier", text="Execute")
        member_access = self._create_mock_node("member_access_expression", [obj_id, method_id])
        execute_call = self._create_mock_node("call_expression", [member_access])

        run_name = self._create_mock_node("identifier", text="Run")
        run_method = self._create_mock_node("method_declaration", [run_name, execute_call])

        execute_name = self._create_mock_node("identifier", text="Execute")
        execute_method = self._create_mock_node("method_declaration", [execute_name])

        class_name = self._create_mock_node("identifier", text="Test")
        class_node = self._create_mock_node(
            "class_declaration", [class_name, run_method, execute_method]
        )

        ast_root = self._create_mock_node("program", [class_node])

        # Create ClassInfo
        run = FunctionInfo(
            name="Run", signature="void Run()", doc=None, metrics=None, parameters=[]
        )
        execute = FunctionInfo(
            name="Execute", signature="void Execute()", doc=None, metrics=None, parameters=[]
        )
        cls = ClassInfo(name="Test", doc=None, methods=[run, execute], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=ast_root, context=None
        )

        # Run calls Execute (extracts rightmost identifier)
        assert "Test.Run" in result["call_graph"]
        assert "Execute" in result["call_graph"]["Test.Run"]

    # ===== Reverse Call Graph Tests =====

    def test_reverse_call_graph(self):
        """Test reverse call graph construction."""
        # Create AST: class Test { A() { B(); } B() { C(); } C() {} }
        b_call_id = self._create_mock_node("identifier", text="B")
        b_call = self._create_mock_node("call_expression", [b_call_id])

        a_name = self._create_mock_node("identifier", text="A")
        a_method = self._create_mock_node("method_declaration", [a_name, b_call])

        c_call_id = self._create_mock_node("identifier", text="C")
        c_call = self._create_mock_node("call_expression", [c_call_id])

        b_name = self._create_mock_node("identifier", text="B")
        b_method = self._create_mock_node("method_declaration", [b_name, c_call])

        c_name = self._create_mock_node("identifier", text="C")
        c_method = self._create_mock_node("method_declaration", [c_name])

        class_name = self._create_mock_node("identifier", text="Test")
        class_node = self._create_mock_node(
            "class_declaration", [class_name, a_method, b_method, c_method]
        )

        ast_root = self._create_mock_node("program", [class_node])

        # Create ClassInfo
        a = FunctionInfo(name="A", signature="void A()", doc=None, metrics=None, parameters=[])
        b = FunctionInfo(name="B", signature="void B()", doc=None, metrics=None, parameters=[])
        c = FunctionInfo(name="C", signature="void C()", doc=None, metrics=None, parameters=[])
        cls = ClassInfo(name="Test", doc=None, methods=[a, b, c], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=ast_root, context=None
        )

        # Forward: A->B, B->C
        assert "B" in result["call_graph"]["Test.A"]
        assert "C" in result["call_graph"]["Test.B"]

        # Reverse: B called by A, C called by B
        assert "Test.A" in result["reverse_call_graph"]["B"]
        assert "Test.B" in result["reverse_call_graph"]["C"]

    # ===== Entry Point Detection Tests =====

    def test_entry_point_public_method(self):
        """Test that public methods in public classes are entry points."""
        method = FunctionInfo(
            name="Process", signature="public void Process()", doc=None, metrics=None, parameters=[], access="public"
        )

        cls = ClassInfo(name="Service", doc=None, methods=[method], fields=None, bases=None, access="public")

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert "Service.Process" in result["entry_points"]

    def test_entry_point_main_method(self):
        """Test that methods named 'Main' are entry points."""
        method = FunctionInfo(
            name="Main", signature="static void Main()", doc=None, metrics=None, parameters=[], access="private"
        )  # Even private Main is entry point

        cls = ClassInfo(name="Program", doc=None, methods=[method], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert "Program.Main" in result["entry_points"]

    def test_entry_point_constructors(self):
        """Test that constructors are entry points."""
        # C# style constructor (method name == class name)
        ctor = FunctionInfo(
            name="MyClass",
            signature="public MyClass()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(name="MyClass", doc=None, methods=[ctor], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert "MyClass.MyClass" in result["entry_points"]

    def test_entry_point_python_init(self):
        """Test that __init__ methods are entry points."""
        init = FunctionInfo(
            name="__init__",
            signature="def __init__(self):",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(name="MyClass", doc=None, methods=[init], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert "MyClass.__init__" in result["entry_points"]

    def test_entry_point_javascript_constructor(self):
        """Test that 'constructor' methods are entry points."""
        ctor = FunctionInfo(
            name="constructor",
            signature="constructor()",
            doc=None,
            metrics=None,
            parameters=[],
        )

        cls = ClassInfo(name="MyClass", doc=None, methods=[ctor], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert "MyClass.constructor" in result["entry_points"]

    def test_entry_point_framework_callbacks(self):
        """Test that framework callback methods are entry points."""
        on_init = FunctionInfo(
            name="OnInit", signature="void OnInit()", doc=None, metrics=None, parameters=[], access="private"
        )  # Even private callbacks are entry points

        cls = ClassInfo(name="Component", doc=None, methods=[on_init], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert "Component.OnInit" in result["entry_points"]

    def test_entry_point_private_method_not_included(self):
        """Test that private methods (not special names) are NOT entry points."""
        method = FunctionInfo(
            name="Helper", signature="private void Helper()", doc=None, metrics=None, parameters=[], access="private"
        )

        cls = ClassInfo(name="Service", doc=None, methods=[method], fields=None, bases=None, access="public")

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert "Service.Helper" not in result["entry_points"]

    # ===== Method Location Tracking Tests =====

    def test_method_locations_class_methods(self):
        """Test that method locations track class and method names."""
        method = FunctionInfo(
            name="DoWork", signature="void DoWork()", doc=None, metrics=None, parameters=[]
        )

        cls = ClassInfo(name="Worker", doc=None, methods=[method], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        assert result["method_locations"]["Worker.DoWork"] == ("Worker", "DoWork")

    def test_method_locations_standalone_functions(self):
        """Test that standalone functions have None as class name."""
        func = FunctionInfo(
            name="Utility", signature="def Utility():", doc=None, metrics=None, parameters=[]
        )

        result = self.extractor.extract(
            code="", classes=[], functions=[func], ast_root=None, context=None
        )

        assert result["method_locations"]["Utility"] == (None, "Utility")

    # ===== Edge Cases =====

    def test_extract_no_ast_fallback(self):
        """Test that extraction works without AST (returns empty call graph)."""
        method = FunctionInfo(
            name="Test", signature="void Test()", doc=None, metrics=None, parameters=[]
        )

        cls = ClassInfo(name="MyClass", doc=None, methods=[method], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=None, context=None
        )

        # Without AST, call graph is empty but structure exists
        assert "MyClass.Test" in result["call_graph"]
        assert result["call_graph"]["MyClass.Test"] == []

    def test_extract_handles_bytes_text(self):
        """Test that byte strings in AST are decoded correctly."""
        method_name_bytes = self._create_mock_node("identifier", text=b"TestMethod")
        method_node = self._create_mock_node("method_declaration", [method_name_bytes])

        class_name_bytes = self._create_mock_node("identifier", text=b"TestClass")
        class_node = self._create_mock_node("class_declaration", [class_name_bytes, method_node])

        ast_root = self._create_mock_node("program", [class_node])

        method = FunctionInfo(
            name="TestMethod", signature="void TestMethod()", doc=None, metrics=None, parameters=[]
        )
        cls = ClassInfo(name="TestClass", doc=None, methods=[method], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=ast_root, context=None
        )

        # Should handle bytes correctly
        assert "TestClass.TestMethod" in result["call_graph"]

    def test_extract_recursive_calls(self):
        """Test call graph with recursive method calls."""
        # Create AST: class Test { Recurse() { Recurse(); } }
        recurse_call_id = self._create_mock_node("identifier", text="Recurse")
        recurse_call = self._create_mock_node("call_expression", [recurse_call_id])

        recurse_name = self._create_mock_node("identifier", text="Recurse")
        recurse_method = self._create_mock_node("method_declaration", [recurse_name, recurse_call])

        class_name = self._create_mock_node("identifier", text="Test")
        class_node = self._create_mock_node("class_declaration", [class_name, recurse_method])

        ast_root = self._create_mock_node("program", [class_node])

        # Create ClassInfo
        recurse = FunctionInfo(
            name="Recurse", signature="void Recurse()", doc=None, metrics=None, parameters=[]
        )
        cls = ClassInfo(name="Test", doc=None, methods=[recurse], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls], functions=[], ast_root=ast_root, context=None
        )

        # Recurse calls itself
        assert "Test.Recurse" in result["call_graph"]
        assert "Recurse" in result["call_graph"]["Test.Recurse"]

    def test_extract_multiple_classes(self):
        """Test call graph with multiple classes."""
        # Create two classes with methods
        method1 = FunctionInfo(
            name="Method1", signature="void Method1()", doc=None, metrics=None, parameters=[]
        )
        cls1 = ClassInfo(name="ClassA", doc=None, methods=[method1], fields=None, bases=None)

        method2 = FunctionInfo(
            name="Method2", signature="void Method2()", doc=None, metrics=None, parameters=[]
        )
        cls2 = ClassInfo(name="ClassB", doc=None, methods=[method2], fields=None, bases=None)

        result = self.extractor.extract(
            code="", classes=[cls1, cls2], functions=[], ast_root=None, context=None
        )

        assert "ClassA.Method1" in result["call_graph"]
        assert "ClassB.Method2" in result["call_graph"]
        assert result["method_locations"]["ClassA.Method1"] == ("ClassA", "Method1")
        assert result["method_locations"]["ClassB.Method2"] == ("ClassB", "Method2")


if __name__ == "__main__":
    unittest.main()
