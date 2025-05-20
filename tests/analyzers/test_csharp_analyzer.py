"""
Unit tests for the CSharpAnalyzer. Verifies extraction of classes, methods, metrics, and code smells from C# code samples.
"""
import pathlib
from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.models import FileAnalysisResult

SAMPLE_CS_PATH = pathlib.Path(__file__).parent.parent / "code_samples" / "sample.cs"
with open(SAMPLE_CS_PATH, encoding="utf-8") as f:
    C_SHARP_SAMPLE = f.read()

def test_csharp_analyzer_extracts_classes_and_methods():
    """Test that CSharpAnalyzer extracts classes, methods, and docstrings from C# code."""
    analyzer = CSharpAnalyzer(filepath="test.cs", code=C_SHARP_SAMPLE)
    result: FileAnalysisResult = analyzer.analyze()
    class_names = [cls.name for cls in result.classes]
    method_names = [m.name for cls in result.classes for m in cls.methods]
    function_names = [f.name for f in result.functions]
    # Check class extraction
    expected_classes = {"Foo", "Bar", "ItemsChangedEventArgs", "ProcessOptions"}
    assert expected_classes.issubset(
        set(class_names)
    ), f"Expected classes {expected_classes} in extracted class names, got {set(class_names)}."
    # Check method extraction
    assert "Process" in method_names, "Expected 'Process' in extracted method names."
    # Check top-level function extraction (none expected in sample.cs)
    assert function_names == [], "Expected no top-level functions in sample.cs."
    # Check doc extraction
    class_docs = [cls.doc.summary for cls in result.classes if cls.doc]
    method_docs = [
        m.doc.summary for cls in result.classes for m in cls.methods if m.doc
    ]
    assert class_docs, "Expected at least one class docstring."
    assert method_docs, "Expected at least one method docstring."


def test_csharp_analyzer_complex():
    """Test that CSharpAnalyzer extracts namespaces, inheritance, dependencies, and docstrings."""
    analyzer = CSharpAnalyzer(filepath="complex.cs", code=C_SHARP_SAMPLE)
    result: FileAnalysisResult = analyzer.analyze()
    # Check namespaces
    class_namespaces = {cls.name: cls.namespace for cls in result.classes}
    # All classes in sample.cs are in namespace 'Demo'
    assert all(
        ns == "Demo" for ns in class_namespaces.values()
    ), "All classes should be in the 'Demo' namespace."
    # Check inheritance
    foo_bases = [cls.bases for cls in result.classes if cls.name == "Foo"][0] or []
    assert "Bar" in foo_bases, "Expected 'Bar' as a base class of Foo."
    assert "IBaz" in foo_bases, "Expected 'IBaz' as a base class of Foo."
    assert "IDisposable" in foo_bases, "Expected 'IDisposable' as a base class of Foo."
    # Check dependencies
    dep_names = [d for d in result.dependencies]
    assert "System" in dep_names, "Expected 'System' in dependencies."
    assert "MyCompany.MyLib" in dep_names, "Expected 'MyCompany.MyLib' in dependencies."
    # Check doc extraction
    foo_doc = [
        cls.doc.summary for cls in result.classes if cls.name == "Foo" and cls.doc
    ][0]
    assert foo_doc, "Expected Foo to have a docstring."
    # Check top-level function
    func_names = [f.name for f in result.functions]
    assert func_names == [], "Expected no top-level functions in sample.cs."


def test_csharp_metrics_and_code_smells():
    """Test that CSharpAnalyzer extracts metrics and code smells from C# code."""
    analyzer = CSharpAnalyzer(filepath="metrics_smells.cs", code=C_SHARP_SAMPLE)
    result: FileAnalysisResult = analyzer.analyze()
    # Check metrics
    assert (
        "max_cyclomatic_complexity" in result.metrics
    ), "Expected 'max_cyclomatic_complexity' in metrics."
    assert (
        result.metrics["max_cyclomatic_complexity"] > 0
    ), "Expected max_cyclomatic_complexity > 0."
    assert "loc" in result.metrics, "Expected 'loc' in metrics."
    assert result.metrics["loc"] > 0, "Expected loc > 0."
    assert (
        "maintainability_index" in result.metrics
    ), "Expected 'maintainability_index' in metrics."
    # Check code smells
    smells = result.code_smells
    assert isinstance(smells, list), "Expected code_smells to be a list."
    # Check that metrics are present for at least one method
    method_metrics = [m.metrics for c in result.classes for m in c.methods if m.metrics]
    assert any(
        m for m in method_metrics
    ), "Expected at least one method to have metrics."
