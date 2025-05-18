from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.extractors.dependency_csharp import CSharpDependencyExtractor

C_SHARP_DEP_SAMPLE = '''
using System;
using MyCompany.MyLib;

namespace Demo {
    class Foo : Bar, IBaz {
        void Method() {
            System.Console.WriteLine("hi");
            MyCompany.MyLib.Helper.Do();
        }
    }
}
'''

def test_csharp_analyzer_integration_with_dependency_extractor():
    analyzer = CSharpAnalyzer(filepath="dep.cs", code=C_SHARP_DEP_SAMPLE)
    result = analyzer.analyze()
    dep_names_types = {(d.name, d.type) for d in result.dependencies}
    assert ("System", "using") in dep_names_types
    assert ("MyCompany.MyLib", "using") in dep_names_types
    assert ("Bar", "base") in dep_names_types
    assert ("IBaz", "base") in dep_names_types
    assert any(t == "qualified" for n, t in dep_names_types)
