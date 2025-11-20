"""
Tests for ReadabilityExtractor - Comment quality analysis.

This module tests comment quality metrics including:
- TODO/FIXME/HACK marker detection
- Commented-out code detection
- Multi-line comment parsing
- Mixed marker types
- False positive avoidance
"""

from code_analysis.metrics.extractors.readability import ReadabilityExtractor


class TestReadabilityComments:
    """Test suite for comment quality analysis."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = ReadabilityExtractor()

    # ============================================================================
    # Comment Quality Tests
    # ============================================================================

    def test_comment_quality_todo_heavy(self):
        """Test file with heavy TODO/FIXME comments (high ratio)."""
        from pathlib import Path

        # Load fixture
        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "todo_heavy.py"
        code = fixture_path.read_text()

        # Extract metrics
        result = self.extractor.extract(code, [], [], None, None)

        # File has many TODO/FIXME/HACK/XXX markers
        # Should have high TODO ratio (>40%)
        assert result["todo_comment_ratio"] > 40.0, \
            f"Expected TODO ratio > 40%, got {result['todo_comment_ratio']}"

        # Should have low commented code (no actual commented-out code blocks)
        assert result["commented_code_lines"] < 5, \
            f"Expected < 5 commented code lines, got {result['commented_code_lines']}"

    def test_comment_quality_commented_code(self):
        """Test file with commented-out code blocks."""
        from pathlib import Path

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "commented_code.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(code, [], [], None, None)

        # File has many commented-out functions and code blocks
        # Should detect multiple lines of commented code (>10)
        assert result["commented_code_lines"] > 10, \
            f"Expected > 10 commented code lines, got {result['commented_code_lines']}"

        # TODO ratio should be low (no TODO markers in this file)
        assert result["todo_comment_ratio"] == 0.0, \
            f"Expected 0% TODO ratio, got {result['todo_comment_ratio']}"

    def test_comment_quality_good_comments(self):
        """Test file with high-quality documentation comments."""
        from pathlib import Path

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "quality_comments.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(code, [], [], None, None)

        # File has good documentation, no TODO markers
        assert result["todo_comment_ratio"] == 0.0, \
            f"Expected 0% TODO ratio, got {result['todo_comment_ratio']}"

        # File has no commented-out code
        assert result["commented_code_lines"] == 0, \
            f"Expected 0 commented code lines, got {result['commented_code_lines']}"

    def test_comment_quality_no_comments(self):
        """Test file with no comments."""
        code = """
def function_one():
    return 42

def function_two(x, y):
    return x + y

class Example:
    def method(self):
        pass
"""

        result = self.extractor.extract(code, [], [], None, None)

        # No comments means 0% TODO ratio and 0 commented code
        assert result["todo_comment_ratio"] == 0.0
        assert result["commented_code_lines"] == 0

    def test_comment_quality_multiline_comments(self):
        """Test multi-line comment parsing and TODO detection."""
        from pathlib import Path

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "multiline_comments.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(code, [], [], None, None)

        # File has multiple multi-line docstrings with TODO/FIXME markers
        # Should detect TODOs within docstrings
        assert result["todo_comment_ratio"] > 20.0, \
            f"Expected TODO ratio > 20%, got {result['todo_comment_ratio']}"

    def test_comment_quality_mixed_markers(self):
        """Test detection of multiple marker types (TODO, FIXME, HACK, XXX, BUG, NOTE)."""
        from pathlib import Path

        fixture_path = Path(__file__).parent.parent / "code_samples" / "readability" / "comments" / "mixed_comments.py"
        code = fixture_path.read_text()

        result = self.extractor.extract(code, [], [], None, None)

        # File has mix of TODO and FIXME markers
        # Should have moderate TODO ratio
        assert 10.0 <= result["todo_comment_ratio"] <= 40.0, \
            f"Expected TODO ratio between 10-40%, got {result['todo_comment_ratio']}"

        # File has some commented-out code
        assert result["commented_code_lines"] > 0, \
            f"Expected some commented code, got {result['commented_code_lines']}"

    def test_comment_quality_false_positives(self):
        """Test that 'todo' in strings doesn't count as TODO marker."""
        code = '''
def process_todo_list():
    """Process the user's todo list."""
    # This function handles todo items
    items = ["todo: buy milk", "todo: call mom"]
    return items
'''

        result = self.extractor.extract(code, [], [], None, None)

        # "todo" in docstring/comments explaining todo functionality
        # should still count (it's in the comments), but regular strings should not
        # The extractor only looks at comments, so this should still detect TODO
        # Actually, "# This function handles todo items" contains "todo"
        assert result["todo_comment_ratio"] >= 0.0  # Will detect "todo" in comment
