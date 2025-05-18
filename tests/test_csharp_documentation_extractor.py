from code_analysis.extractors.documentation_csharp import CSharpDocumentationExtractor

C_SHARP_DOC_SAMPLE = '''
// File-level doc (should not be extracted)
namespace Demo {
    // Class doc
    class Foo {
        // Field doc
        int x;
        // Property doc
        int X { get; set; }
        // Method doc
        void Bar() {}
    }
    // Struct doc
    struct S {}
    // Interface doc
    interface IFoo {}
    // Enum doc
    enum E { A, B }
}
'''

def test_csharp_documentation_extractor():
    extractor = CSharpDocumentationExtractor(C_SHARP_DOC_SAMPLE)
    docs = extractor.extract()
    summaries = [doc.summary for doc in docs]
    assert any("Class doc" in s for s in summaries)
    assert any("Field doc" in s for s in summaries)
    assert any("Property doc" in s for s in summaries)
    assert any("Method doc" in s for s in summaries)
    assert any("Struct doc" in s for s in summaries)
    assert any("Interface doc" in s for s in summaries)
    assert any("Enum doc" in s for s in summaries)
    # File-level doc should not be included
    assert not any("File-level doc" in s for s in summaries)
