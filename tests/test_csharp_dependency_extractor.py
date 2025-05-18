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

def test_csharp_dependency_extractor():
    extractor = CSharpDependencyExtractor(C_SHARP_DEP_SAMPLE)
    deps = extractor.extract()
    dep_names_types = {(d.name, d.type) for d in deps}
    assert ("System", "using") in dep_names_types
    assert ("MyCompany.MyLib", "using") in dep_names_types
    assert ("Bar", "base") in dep_names_types
    assert ("IBaz", "base") in dep_names_types
    assert ("System.Console", "qualified") in dep_names_types or ("System.Console.WriteLine", "qualified") in dep_names_types
    assert ("MyCompany.MyLib.Helper", "qualified") in dep_names_types or ("MyCompany.MyLib.Helper.Do", "qualified") in dep_names_types
