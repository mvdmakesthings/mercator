import pytest
from code_analysis.extractors.metrics_extractor.loc import calculate_loc_metrics

def test_loc_basic():
    code = '''
    // This is a comment
    class Foo {
        void bar() {
            int x = 1; // inline comment
        }
        /* block
        comment */
        void baz() {}
    }
    '''
    result = calculate_loc_metrics(code)
    assert result["loc"] == 11
    assert result["sloc"] == 6
    assert result["comment_lines"] == 3
    assert result["blank_lines"] == 2

def test_loc_empty():
    code = """\n\n\n"""
    result = calculate_loc_metrics(code)
    assert result["loc"] == 3
    assert result["sloc"] == 0
    assert result["comment_lines"] == 0
    assert result["blank_lines"] == 3
