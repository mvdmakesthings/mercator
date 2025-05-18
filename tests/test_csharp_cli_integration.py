import os
import tempfile
import json
import pytest
from code_analysis.cli import analyze_file
from code_analysis.models import FileAnalysisResult

C_SHARP_SAMPLE = '''
using System;
using MyCompany.MyLib;

namespace Demo {
    /// <summary>Demo class</summary>
    class Foo : Bar, IBaz {
        /// <summary>Does something</summary>
        void Method(int x) {
            System.Console.WriteLine("hi");
            MyCompany.MyLib.Helper.Do();
        }
    }
}
'''

def test_csharp_cli_integration(tmp_path):
    # Write sample C# file
    cs_file = tmp_path / "sample.cs"
    cs_file.write_text(C_SHARP_SAMPLE)

    # Run analysis via CLI logic
    result = analyze_file(str(cs_file))
    assert result is not None
    assert isinstance(result, FileAnalysisResult)
    # Check dependencies
    dep_names_types = {(d.name, d.type) for d in result.dependencies}
    assert ("System", "using") in dep_names_types
    assert ("MyCompany.MyLib", "using") in dep_names_types
    assert ("Bar", "base") in dep_names_types
    assert ("IBaz", "base") in dep_names_types
    assert any(t == "qualified" for n, t in dep_names_types)
    # Check class extraction
    assert any(cls.name == "Foo" for cls in result.classes)
    # Check method extraction
    foo_class = next(cls for cls in result.classes if cls.name == "Foo")
    assert any(m.name == "Method" for m in foo_class.methods)
    # Check documentation extraction
    assert foo_class.doc and "Demo class" in foo_class.doc.summary
    method = next(m for m in foo_class.methods if m.name == "Method")
    assert method.doc and "Does something" in method.doc.summary
