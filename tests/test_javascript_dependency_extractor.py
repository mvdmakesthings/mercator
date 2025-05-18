from code_analysis.extractors.dependency_javascript import extract_javascript_dependencies

def test_javascript_dependency_extractor_stub():
    code = "import foo from 'foo';\nconst bar = require('bar');\n"
    deps = extract_javascript_dependencies(code)
    assert isinstance(deps, list)
