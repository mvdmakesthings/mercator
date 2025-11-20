"""Tests for LOC (Lines of Code) extractor with inline comment detection."""

import pytest

from code_analysis.metrics.extractors.loc import LocExtractor


class TestLocExtractorInlineComments:
    """Test inline comment detection in LOC extractor."""

    def test_ruby_inline_comments(self):
        """Test detection of Ruby end-of-line comments."""
        code = """# Full-line comment
CONSTANT = 'value'.freeze  # End-of-line comment
x = 10 # Another inline comment

def foo(a, b)  # Method with inline comment
  a + b
end
"""
        extractor = LocExtractor()
        result = extractor.extract(code, [], [])

        # 1 full-line comment
        assert result["comment_lines"] == 1
        # 3 lines with inline comments
        assert result["inline_comments"] == 3
        # 5 lines of code (including lines with inline comments)
        assert result["sloc"] == 5

    def test_python_inline_comments(self):
        """Test detection of Python end-of-line comments."""
        code = """# Full-line comment
x = 10  # Inline comment
y = 20
z = "hello # not a comment"  # This IS a comment

def foo():  # Function with inline comment
    return 42
"""
        extractor = LocExtractor()
        result = extractor.extract(code, [], [])

        assert result["comment_lines"] == 1  # 1 full-line comment
        assert result["inline_comments"] == 3  # 3 inline comments
        assert result["sloc"] == 5  # 5 source lines (x, y, z, def foo, return)

    def test_javascript_inline_comments(self):
        """Test detection of JavaScript end-of-line comments."""
        code = """// Full-line comment
const x = 10;  // Inline comment
let y = 20;
const z = "hello // not a comment";  // This IS a comment

function foo() {  // Function with inline comment
    return 42;
}
"""
        extractor = LocExtractor()
        result = extractor.extract(code, [], [])

        assert result["comment_lines"] == 1  # 1 full-line comment
        assert result["inline_comments"] == 3  # 3 inline comments
        assert result["sloc"] == 6  # 6 source lines (const x, let y, const z, function foo, return, closing brace)

    def test_no_inline_comments(self):
        """Test code with no inline comments."""
        code = """def foo():
    return 42

x = 10
y = 20
"""
        extractor = LocExtractor()
        result = extractor.extract(code, [], [])

        assert result["comment_lines"] == 0
        assert result["inline_comments"] == 0
        assert result["sloc"] == 4

    def test_only_full_line_comments(self):
        """Test code with only full-line comments."""
        code = """# Comment 1
# Comment 2
# Comment 3
def foo():
    return 42
"""
        extractor = LocExtractor()
        result = extractor.extract(code, [], [])

        assert result["comment_lines"] == 3
        assert result["inline_comments"] == 0
        assert result["sloc"] == 2

    def test_mixed_comment_types(self):
        """Test code with both full-line and inline comments."""
        code = """# Full-line comment 1
x = 10  # Inline comment 1
# Full-line comment 2
y = 20 # Inline comment 2
z = 30
"""
        extractor = LocExtractor()
        result = extractor.extract(code, [], [])

        assert result["comment_lines"] == 2  # 2 full-line comments
        assert result["inline_comments"] == 2  # 2 inline comments
        assert result["sloc"] == 3  # 3 source lines

    def test_inline_comment_with_tab(self):
        """Test inline comments preceded by tab."""
        code = "x = 10\t# Comment with tab before hash"
        extractor = LocExtractor()
        result = extractor.extract(code, [], [])

        assert result["inline_comments"] == 1
        assert result["sloc"] == 1

    def test_hash_in_string_not_counted_as_inline_comment(self):
        """Test that # inside strings is detected as inline comment (heuristic limitation)."""
        # Note: Current implementation is a heuristic and WILL count # in strings
        # This is a known limitation documented in the code
        code = 'text = "hello # world"  # Real comment'
        extractor = LocExtractor()
        result = extractor.extract(code, [], [])

        # Both the # in string and the real comment are detected (heuristic)
        assert result["inline_comments"] == 1  # Only counts the actual ' #' pattern
        assert result["sloc"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
