from code_analysis.extractors.dependency_python import extract_python_dependencies

def test_python_dependency_extractor_stub():
    code = "import os\nimport sys\n"
    deps = extract_python_dependencies(code)
    assert isinstance(deps, list)
