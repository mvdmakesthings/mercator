"""
Integration tests for the Mercator core programmatic API.
"""
import os
import tempfile
import shutil
from code_analysis import core
from code_analysis.models import FileAnalysisResult

def create_temp_csharp_file(content: str, filename: str = "sample.cs"):
    temp_dir = tempfile.mkdtemp()
    file_path = os.path.join(temp_dir, filename)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return temp_dir, file_path

def test_analyze_files_csharp_basic():
    code = """
    namespace Demo {
        public class Foo {
            public void Bar() { }
        }
    }
    """
    temp_dir, file_path = create_temp_csharp_file(code)
    try:
        results = core.analyze_files(directory=temp_dir, language="csharp")
        assert isinstance(results, list)
        assert len(results) == 1
        result = results[0]
        assert isinstance(result, FileAnalysisResult)
        assert result.language == "csharp"
        assert result.filepath == file_path
        assert any(cls.name == "Foo" for cls in result.classes)
    finally:
        shutil.rmtree(temp_dir)

def test_analyze_files_output_dir():
    code = """
    namespace Demo {
        public class Bar {
            public void Baz() { }
        }
    }
    """
    temp_dir, file_path = create_temp_csharp_file(code, filename="bar.cs")
    output_dir = tempfile.mkdtemp()
    try:
        results = core.analyze_files(directory=temp_dir, language="csharp", output_dir=output_dir)
        assert os.path.exists(os.path.join(output_dir, "bar.cs.json"))
        assert len(results) == 1
    finally:
        shutil.rmtree(temp_dir)
        shutil.rmtree(output_dir)
