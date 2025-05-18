from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.ast_parser import ASTParser
from code_analysis.models import ClassInfo, FunctionInfo

C_SHARP_CLASS_SAMPLE = '''
namespace Demo {
    // Class doc
    class Foo {
        // Field doc
        int x;
        // Method doc
        void Bar() {}
    }
}
'''

def test_extract_classes_and_functions():
    analyzer = CSharpAnalyzer(filepath="foo.cs", code=C_SHARP_CLASS_SAMPLE)
    parser = ASTParser("csharp")
    tree = parser.parse(C_SHARP_CLASS_SAMPLE)
    classes = analyzer.extract_classes(tree)
    assert any(cls.name == "Foo" for cls in classes)
    assert any(m.name == "Bar" for cls in classes for m in cls.methods)
    # Test extract_functions returns empty (no top-level methods)
    functions = analyzer.extract_functions(tree)
    assert functions == []

def test_extract_class_info_and_function_info():
    analyzer = CSharpAnalyzer(filepath="foo.cs", code=C_SHARP_CLASS_SAMPLE)
    parser = ASTParser("csharp")
    tree = parser.parse(C_SHARP_CLASS_SAMPLE)
    # Find the class_declaration node
    def find_class_node(node):
        if node.type == "class_declaration":
            return node
        for child in node.children:
            result = find_class_node(child)
            if result:
                return result
        return None
    class_node = find_class_node(tree)
    # Siblings and idx for the class node
    parent = None
    siblings = [class_node]
    idx = 0
    class_info = analyzer.extract_class_info(class_node, siblings, idx, "Demo")
    assert isinstance(class_info, ClassInfo)
    assert class_info.name == "Foo"
    assert any(m.name == "Bar" for m in class_info.methods)
    # Test extract_function_info
    method_node = None
    for child in class_node.children:
        if child.type == "declaration_list":
            for member in child.children:
                if member.type == "method_declaration":
                    method_node = member
    assert method_node is not None
    func_info = analyzer.extract_function_info(method_node, [method_node], 0)
    assert isinstance(func_info, FunctionInfo)
    assert func_info.name == "Bar"
