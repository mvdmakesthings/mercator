from code_analysis.extractors.dependency_ruby import extract_ruby_dependencies

def test_ruby_dependency_extractor_stub():
    code = "require 'json'\nrequire_relative 'foo'\n"
    deps = extract_ruby_dependencies(code)
    assert isinstance(deps, list)
