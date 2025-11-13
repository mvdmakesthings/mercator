"""
Tests for DuplicationExtractor.

This module tests the token-based duplication detection,
focusing on various clone types and edge cases.
"""

import pytest
from unittest.mock import Mock

from code_analysis.metrics.extractors.duplication import DuplicationExtractor
from code_analysis.models import ClassInfo, FunctionInfo


class MockNode:
    """Mock AST node for testing."""

    def __init__(self, node_type: str, children=None):
        self.type = node_type
        self.children = children or []


class TestDuplicationExtractor:
    """Test suite for DuplicationExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = DuplicationExtractor()

    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "duplication"
        assert self.extractor.depends_on == []

    def test_extract_empty_code_no_ast(self):
        """Test extraction with no AST root."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["duplicated_lines"] == 0
        assert result["duplication_ratio"] == 0.0

    def test_extract_short_code_below_threshold(self):
        """Test extraction with code below MIN_CLONE_TOKENS threshold."""
        # Create AST with only 10 tokens (below MIN_CLONE_TOKENS=30)
        nodes = [MockNode("identifier") for _ in range(10)]
        root = MockNode("program", nodes)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        assert result["duplicated_lines"] == 0
        assert result["duplication_ratio"] == 0.0

    def test_extract_no_duplicates(self):
        """Test extraction with unique code (no duplicates)."""
        # Create AST with 60 unique tokens
        nodes = [MockNode(f"token_{i}") for i in range(60)]
        root = MockNode("program", nodes)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        assert result["duplicated_lines"] == 0
        assert result["duplication_ratio"] == 0.0

    def test_extract_exact_duplicates_type1(self):
        """Test detection of exact duplicates (Type 1 clones)."""
        # Create sequence of 30 tokens, repeated twice
        sequence = [MockNode("if_statement")] + [MockNode("identifier") for _ in range(29)]
        duplicate_sequence = [MockNode("if_statement")] + [
            MockNode("identifier") for _ in range(29)
        ]

        root = MockNode("program", sequence + duplicate_sequence)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # Almost all tokens are duplicated (root adds 1 unique token)
        # 60 out of 61 total = 98.36%
        assert result["duplicated_lines"] > 0
        assert result["duplication_ratio"] > 95.0  # Very high duplication

    def test_extract_renamed_duplicates_type2(self):
        """Test detection of Type 2 clones (renamed identifiers)."""
        # First sequence with identifiers
        seq1 = [MockNode("if_statement")] + [MockNode("identifier") for _ in range(29)]

        # Second sequence - same structure but identifiers are "renamed"
        # (still same node type, so should match due to normalization)
        seq2 = [MockNode("if_statement")] + [MockNode("identifier") for _ in range(29)]

        root = MockNode("program", seq1 + seq2)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # Should detect duplication (almost 100%, minus root token)
        assert result["duplicated_lines"] > 0
        assert result["duplication_ratio"] > 95.0

    def test_extract_single_duplicate_two_occurrences(self):
        """Test detection of single duplicate with 2 occurrences."""
        # Sequence of 30 tokens
        sequence = [MockNode("statement") for _ in range(30)]

        # Add unique tokens before and after
        unique_before = [MockNode("unique_1") for _ in range(10)]
        unique_after = [MockNode("unique_2") for _ in range(10)]

        root = MockNode("program", unique_before + sequence + sequence + unique_after)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # 81 tokens total (1 program + 10 + 30 + 30 + 10), 60 duplicated
        assert result["duplicated_lines"] == 20  # 60 / 3
        assert 70.0 < result["duplication_ratio"] < 75.0  # ~74%

    def test_extract_multiple_duplicates_three_occurrences(self):
        """Test detection of duplicate with 3+ occurrences."""
        # Sequence of 30 tokens, repeated 3 times
        sequence = [MockNode("block") for _ in range(30)]

        root = MockNode("program", sequence + sequence + sequence)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # 91 tokens total (1 program + 90), 90 duplicated
        assert result["duplicated_lines"] == 30  # 90 / 3
        assert result["duplication_ratio"] > 95.0  # ~98.9%

    def test_extract_duplicate_at_start(self):
        """Test detection of duplicate at start of file."""
        # Duplicate at start
        duplicate_seq = [MockNode("start_block") for _ in range(30)]
        unique_seq = [MockNode("unique") for _ in range(40)]

        root = MockNode("program", duplicate_seq + duplicate_seq + unique_seq)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # Should detect duplication at start
        assert result["duplicated_lines"] > 0
        assert 0 < result["duplication_ratio"] < 100

    def test_extract_duplicate_at_end(self):
        """Test detection of duplicate at end of file."""
        # Duplicate at end
        unique_seq = [MockNode("unique") for _ in range(40)]
        duplicate_seq = [MockNode("end_block") for _ in range(30)]

        root = MockNode("program", unique_seq + duplicate_seq + duplicate_seq)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # Should detect duplication at end
        assert result["duplicated_lines"] > 0
        assert 0 < result["duplication_ratio"] < 100

    def test_extract_adjacent_duplicates(self):
        """Test detection of adjacent duplicate sequences."""
        # Two duplicate sequences right next to each other
        seq1 = [MockNode("block1") for _ in range(30)]
        seq2 = [MockNode("block2") for _ in range(30)]

        root = MockNode("program", seq1 + seq1 + seq2 + seq2)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # 121 tokens total (1 program + 120), 120 duplicated
        assert result["duplicated_lines"] == 40  # 120 / 3
        assert result["duplication_ratio"] > 95.0  # ~99.2%

    def test_extract_non_overlapping_duplicates(self):
        """Test detection of multiple non-overlapping duplicates."""
        # First duplicate
        seq1 = [MockNode("seq1") for _ in range(30)]
        # Second duplicate
        seq2 = [MockNode("seq2") for _ in range(30)]
        # Separator
        separator = [MockNode("unique") for _ in range(20)]

        root = MockNode(
            "program", seq1 + separator + seq1 + separator + seq2 + separator + seq2
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # Should detect both duplicates
        assert result["duplicated_lines"] > 0
        assert result["duplication_ratio"] > 50  # Most of the code is duplicated

    def test_calculate_duplicated_lines(self):
        """Test calculation of duplicated_lines metric."""
        # 90 tokens duplicated
        sequence = [MockNode("token") for _ in range(30)]
        root = MockNode("program", sequence + sequence + sequence)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # 90 tokens / 3 tokens per line = 30 lines
        assert result["duplicated_lines"] == 30

    def test_calculate_duplication_ratio(self):
        """Test calculation of duplication_ratio metric."""
        # Duplication: 30 tokens repeated twice
        sequence = [MockNode("dup") for _ in range(30)]
        unique = [MockNode("unique") for _ in range(30)]

        root = MockNode("program", sequence + sequence + unique)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # 91 tokens total (1 program + 60 + 30), 60 duplicated = ~65.9%
        assert 60.0 < result["duplication_ratio"] < 70.0

    def test_hundred_percent_duplication(self):
        """Test 100% duplication (entire file duplicated)."""
        # Entire file is duplicate
        sequence = [MockNode("all") for _ in range(30)]

        root = MockNode("program", sequence + sequence)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # Near 100% duplication (minus root token)
        assert result["duplication_ratio"] > 95.0

    def test_handles_comments_ignores(self):
        """Test that comments are ignored in duplication detection."""
        # Sequence with comments
        seq_with_comments = [MockNode("statement") for _ in range(15)]
        seq_with_comments += [MockNode("comment") for _ in range(5)]
        seq_with_comments += [MockNode("statement") for _ in range(15)]

        # Sequence without comments (same effective tokens)
        seq_without_comments = [MockNode("statement") for _ in range(30)]

        root = MockNode("program", seq_with_comments + seq_without_comments)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # After comment filtering, should detect duplication
        # seq_with_comments has 30 statements, seq_without_comments has 30 statements
        # Total: 60 statements duplicated (plus 1 root) = ~98%
        assert result["duplication_ratio"] > 95.0

    def test_handles_different_node_types(self):
        """Test handling of different node types (if, for, while, etc.)."""
        # Mix of different control structures
        sequence = [
            MockNode("if_statement"),
            MockNode("for_statement"),
            MockNode("while_statement"),
        ] * 10  # 30 nodes

        root = MockNode("program", sequence + sequence)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        assert result["duplicated_lines"] > 0
        assert result["duplication_ratio"] > 95.0

    def test_tokenize_normalizes_identifiers(self):
        """Test that identifiers are normalized to 'ID'."""
        nodes = [
            MockNode("identifier"),
            MockNode("identifier"),
            MockNode("type_identifier"),
        ]
        root = MockNode("program", nodes)

        tokens = self.extractor._tokenize_code(root)

        # All should be normalized to ("ID", "ID")
        assert tokens.count(("ID", "ID")) == 3

    def test_tokenize_normalizes_literals(self):
        """Test that literals are normalized to 'LIT'."""
        nodes = [
            MockNode("integer_literal"),
            MockNode("string_literal"),
            MockNode("boolean_literal"),
        ]
        root = MockNode("program", nodes)

        tokens = self.extractor._tokenize_code(root)

        # All should be normalized to ("LIT", "LIT")
        assert tokens.count(("LIT", "LIT")) == 3

    def test_tokenize_keeps_operators_unchanged(self):
        """Test that operators and keywords are kept as-is."""
        nodes = [
            MockNode("if_statement"),
            MockNode("binary_expression"),
            MockNode("assignment"),
        ]
        root = MockNode("program", nodes)

        tokens = self.extractor._tokenize_code(root)

        # Should keep original types
        assert ("if_statement", "if_statement") in tokens
        assert ("binary_expression", "binary_expression") in tokens
        assert ("assignment", "assignment") in tokens

    def test_detect_clones_returns_positions(self):
        """Test that _detect_clones returns position lists."""
        # Create exact duplicate sequence
        tokens = [("token", "token")] * 30 + [("token", "token")] * 30

        duplicates = self.extractor._detect_clones(tokens)

        # Should find duplicates
        assert len(duplicates) > 0
        # Each entry should be a list of positions
        assert all(isinstance(positions, list) for positions in duplicates)

    def test_count_duplicated_tokens_empty(self):
        """Test _count_duplicated_tokens with no duplicates."""
        duplicates = []

        count = self.extractor._count_duplicated_tokens(duplicates)

        assert count == 0

    def test_count_duplicated_tokens_single_duplicate(self):
        """Test _count_duplicated_tokens with single duplicate."""
        # One duplicate sequence at 2 positions (0-29, 30-59)
        duplicates = [[0, 30]]

        count = self.extractor._count_duplicated_tokens(duplicates)

        # 60 unique token positions (0-29 and 30-59)
        assert count == 60

    def test_count_duplicated_tokens_multiple_duplicates(self):
        """Test _count_duplicated_tokens with multiple duplicates."""
        # Two different duplicate sequences, non-overlapping
        duplicates = [
            [0, 30],  # positions 0-29, 30-59
            [60, 90],  # positions 60-89, 90-119
        ]

        count = self.extractor._count_duplicated_tokens(duplicates)

        # 120 unique token positions total
        assert count == 120

    def test_rounding_duplication_ratio(self):
        """Test that duplication_ratio is rounded to 2 decimal places."""
        # Create scenario with non-exact percentage
        sequence = [MockNode("dup") for _ in range(30)]
        unique = [MockNode("unique") for _ in range(10)]

        root = MockNode("program", unique + sequence + sequence)

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None,
        )

        # Should round to 2 decimal places and be in reasonable range
        # 71 tokens total (1 program + 10 + 60), 60 duplicated = ~84.5%
        assert isinstance(result["duplication_ratio"], float)
        assert 80.0 < result["duplication_ratio"] < 90.0

    def test_min_clone_tokens_constant(self):
        """Test that MIN_CLONE_TOKENS is set to industry standard."""
        assert self.extractor.MIN_CLONE_TOKENS == 30

    def test_tokens_per_line_constant(self):
        """Test that TOKENS_PER_LINE approximation is reasonable."""
        assert self.extractor.TOKENS_PER_LINE == 3
