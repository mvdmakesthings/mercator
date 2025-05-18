from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.models import FileAnalysisResult

C_SHARP_SAMPLE = '''
// This is a sample C# class
namespace Sample {
    // Main class doc
    class MyClass {
        // Method doc
        void MyMethod() {
        }
    }
    // Top-level method doc
    void TopLevelMethod() {
    }
}
'''

C_SHARP_COMPLEX_SAMPLE = '''
using System;
using MyLib;

namespace Outer {
    // Outer class doc
    public class OuterClass : BaseOuter, IOuter {
        // Outer method doc
        public void OuterMethod() {}
        // Nested class doc
        class Nested : BaseNested {
            void NestedMethod() {}
        }
    }
    // Top-level function doc
    void TopLevelFunc() {}
}

namespace AnotherNS {
    class AnotherClass {}
}
'''

def test_csharp_analyzer_extracts_classes_and_methods():
    analyzer = CSharpAnalyzer(filepath="test.cs", code=C_SHARP_SAMPLE)
    result: FileAnalysisResult = analyzer.analyze()
    class_names = [cls.name for cls in result.classes]
    method_names = [m.name for cls in result.classes for m in cls.methods]
    function_names = [f.name for f in result.functions]
    # Check class extraction
    assert "MyClass" in class_names
    # Check method extraction
    assert "MyMethod" in method_names
    # Check top-level function extraction
    assert "TopLevelMethod" in function_names
    # Check doc extraction
    class_docs = [cls.doc.summary for cls in result.classes if cls.doc]
    method_docs = [m.doc.summary for cls in result.classes for m in cls.methods if m.doc]
    assert any("Main class doc" in doc for doc in class_docs)
    assert any("Method doc" in doc for doc in method_docs)

def test_csharp_analyzer_complex():
    analyzer = CSharpAnalyzer(filepath="complex.cs", code=C_SHARP_COMPLEX_SAMPLE)
    result: FileAnalysisResult = analyzer.analyze()
    # Check namespaces
    class_namespaces = {cls.name: cls.namespace for cls in result.classes}
    assert class_namespaces["OuterClass"] == "Outer"
    assert class_namespaces["Nested"] == "Outer"
    assert class_namespaces["AnotherClass"] == "AnotherNS"
    # Check inheritance
    outer_bases = [cls.bases for cls in result.classes if cls.name == "OuterClass"][0] or []
    assert "BaseOuter" in outer_bases
    assert "IOuter" in outer_bases
    nested_bases = [cls.bases for cls in result.classes if cls.name == "Nested"][0] or []
    assert "BaseNested" in nested_bases
    # Check dependencies
    dep_names = [d.name for d in result.dependencies]
    assert "System" in dep_names
    assert "MyLib" in dep_names
    # Check doc extraction
    outer_doc = [cls.doc.summary for cls in result.classes if cls.name == "OuterClass" and cls.doc][0]
    assert "Outer class doc" in outer_doc
    # Check top-level function
    func_names = [f.name for f in result.functions]
    assert "TopLevelFunc" in func_names
