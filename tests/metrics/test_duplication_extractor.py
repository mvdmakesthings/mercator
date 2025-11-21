"""
Tests for DuplicationExtractor.

This module tests the token-based duplication detection,
focusing on various clone types and edge cases.
"""


from code_analysis.metrics.extractors.duplication import DuplicationExtractor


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
        # Create sequence of 50 tokens, repeated twice (updated from 30 for MIN_CLONE_TOKENS=50)
        sequence = [MockNode("if_statement")] + [MockNode("identifier") for _ in range(49)]
        duplicate_sequence = [MockNode("if_statement")] + [
            MockNode("identifier") for _ in range(49)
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
        # 100 out of 101 total = 99.01%
        assert result["duplicated_lines"] > 0
        assert result["duplication_ratio"] > 95.0  # Very high duplication

    def test_extract_renamed_duplicates_type2(self):
        """Test detection of Type 2 clones (renamed identifiers)."""
        # First sequence with identifiers (updated from 30 to 50 for MIN_CLONE_TOKENS=50)
        seq1 = [MockNode("if_statement")] + [MockNode("identifier") for _ in range(49)]

        # Second sequence - same structure but identifiers are "renamed"
        # (still same node type, so should match due to normalization)
        seq2 = [MockNode("if_statement")] + [MockNode("identifier") for _ in range(49)]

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
        # One duplicate sequence at 2 positions (0-49, 50-99) - updated for MIN_CLONE_TOKENS=50
        duplicates = [[0, 50]]

        count = self.extractor._count_duplicated_tokens(duplicates)

        # 100 unique token positions (0-49 and 50-99)
        assert count == 100

    def test_count_duplicated_tokens_multiple_duplicates(self):
        """Test _count_duplicated_tokens with multiple duplicates."""
        # Two different duplicate sequences, non-overlapping (updated for MIN_CLONE_TOKENS=50)
        duplicates = [
            [0, 50],   # positions 0-49, 50-99
            [100, 150], # positions 100-149, 150-199
        ]

        count = self.extractor._count_duplicated_tokens(duplicates)

        # 200 unique token positions total
        assert count == 200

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
        # Updated from 30 (Roy & Cordy 2007) to 50 (aligns with jscpd, modern languages)
        assert self.extractor.MIN_CLONE_TOKENS == 50

    def test_tokens_per_line_constant(self):
        """Test that TOKENS_PER_LINE approximation is reasonable."""
        assert self.extractor.TOKENS_PER_LINE == 3


class TestDuplicationFalsePositives:
    """Test cases for scenarios that should NOT be flagged as duplicates."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.duplication import DuplicationExtractor
        self.extractor = DuplicationExtractor()

    def test_import_statements_not_duplicates(self):
        """Sequential import statements should not be flagged as duplicates.

        This was a major source of false positives (97.3% in __init__.py).
        After AST filtering, imports should be skipped entirely.
        """
        # Create 10 Python import statements
        imports = []
        for i in range(10):
            import_node = MockNode("import_from_statement", [
                MockNode("identifier"),  # module name
                MockNode("import"),
                MockNode("identifier"),  # imported symbol
            ])
            imports.append(import_node)

        root = MockNode("module", imports)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag imports as duplicates (filtered at AST level)
        assert result["duplication_ratio"] == 0.0
        assert result["duplicated_lines"] == 0

    def test_type_definitions_not_duplicates(self):
        """Type aliases and interfaces should not be flagged as duplicates.

        Pydantic models and TypeScript interfaces have similar structure
        but are not meaningful duplicates.
        """
        # Create 5 type alias declarations (TypeScript style)
        types = []
        for i in range(5):
            type_alias = MockNode("type_alias_declaration", [
                MockNode("identifier"),  # type name
                MockNode("object_type", [
                    MockNode("property_signature", [
                        MockNode("identifier"),  # property name
                        MockNode("type_annotation", [MockNode("identifier")])
                    ])
                ])
            ])
            types.append(type_alias)

        root = MockNode("program", types)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag type definitions as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_field_declarations_not_duplicates(self):
        """Class field declarations should not be flagged as duplicates.

        Pydantic/dataclass fields have similar structure but are not
        meaningful duplicates - they define data models.
        """
        # Create 10 field declarations (Pydantic style)
        fields = []
        for i in range(10):
            field = MockNode("field_declaration", [
                MockNode("identifier"),  # field name
                MockNode("type_annotation", [MockNode("identifier")]),
                MockNode("assignment", [MockNode("integer_literal")])
            ])
            fields.append(field)

        root = MockNode("class_definition", fields)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag field declarations as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_enum_definitions_not_duplicates(self):
        """Enum member declarations should not be flagged as duplicates."""
        # Create enum with 10 members
        members = [
            MockNode("enum_member", [
                MockNode("identifier"),
                MockNode("integer_literal")
            ])
            for _ in range(10)
        ]
        enum = MockNode("enum_declaration", members)
        root = MockNode("program", [enum])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag enum members as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_mixed_imports_and_code(self):
        """File with imports + unique code should show low duplication.

        Real-world files have imports at top followed by business logic.
        Only the business logic should be analyzed for duplication.
        """
        # 5 imports (should be skipped)
        imports = [
            MockNode("import_from_statement", [MockNode("identifier")])
            for _ in range(5)
        ]

        # 100 unique tokens of business logic
        unique_code = [MockNode(f"statement_{i}") for i in range(100)]

        root = MockNode("module", imports + unique_code)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should ignore imports, report 0% duplication (code is unique)
        assert result["duplication_ratio"] == 0.0

    def test_business_logic_is_duplicate(self):
        """Actual duplicated business logic SHOULD still be flagged.

        Ensure AST filtering doesn't break detection of real duplicates.
        """
        # Create realistic business logic with control flow (60 tokens each)
        logic_block = []
        for _ in range(60):
            logic_block.append(MockNode("if_statement", [
                MockNode("binary_expression", [
                    MockNode("identifier"),
                    MockNode(">"),
                    MockNode("integer_literal")
                ])
            ]))

        # Duplicate the logic block
        root = MockNode("function", logic_block + logic_block)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # SHOULD detect duplication in business logic
        assert result["duplication_ratio"] > 50.0

    def test_property_signatures_not_duplicates(self):
        """TypeScript interface property signatures should not be flagged."""
        # Interface with property signatures
        properties = [
            MockNode("property_signature", [
                MockNode("identifier"),
                MockNode("type_annotation", [MockNode("identifier")])
            ])
            for _ in range(15)
        ]

        interface = MockNode("interface_declaration", properties)
        root = MockNode("program", [interface])

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag property signatures as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_export_statements_not_duplicates(self):
        """JavaScript/TypeScript export statements should not be flagged."""
        # Multiple export statements
        exports = [
            MockNode("export_statement", [
                MockNode("identifier"),
                MockNode("identifier")
            ])
            for _ in range(8)
        ]

        root = MockNode("program", exports)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag exports as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_min_clone_tokens_updated_to_50(self):
        """Test that MIN_CLONE_TOKENS was increased from 30 to 50."""
        assert self.extractor.MIN_CLONE_TOKENS == 50


class TestLanguageSpecificFiltering:
    """Test cases for language-specific filtering (Python, Ruby, C#, TypeScript, JSX)."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.duplication import DuplicationExtractor
        self.extractor = DuplicationExtractor()

    # ==================== Python Tests ====================

    def test_python_magic_methods_not_duplicates(self):
        """Python magic methods (__init__, __eq__, __str__) should not be flagged.

        Magic methods have repetitive boilerplate structure but are essential
        Python protocol methods, not code duplication.
        """
        # Create 5 magic methods with similar structure
        magic_methods = []
        for magic_name in ["__init__", "__eq__", "__str__", "__repr__", "__hash__"]:
            # Simulate function_definition with identifier child
            identifier = MockNode("identifier")
            identifier.text = magic_name.encode('utf-8')

            function = MockNode("function_definition", [
                identifier,
                MockNode("parameters"),
                MockNode("block", [MockNode("return_statement")])
            ])
            magic_methods.append(function)

        root = MockNode("module", magic_methods)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag magic methods as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_python_property_decorators_not_duplicates(self):
        """Python @property decorators should not be flagged.

        Property getters have identical decorator structure but define different
        data access patterns.
        """
        # Create 10 decorated_definition nodes (Python @property pattern)
        properties = [
            MockNode("decorated_definition", [
                MockNode("decorator", [MockNode("identifier")]),  # @property
                MockNode("function_definition", [
                    MockNode("identifier"),
                    MockNode("block", [MockNode("return_statement")])
                ])
            ])
            for _ in range(10)
        ]

        root = MockNode("class_definition", properties)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag @property decorators as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_python_regular_functions_are_duplicates(self):
        """Regular Python functions with identical logic SHOULD be flagged."""
        # Create 3 regular functions (not magic methods) with identical structure
        # Need 50+ tokens per function to trigger MIN_CLONE_TOKENS=50
        regular_functions = []
        for i in range(3):
            identifier = MockNode("identifier")
            identifier.text = f"process_data_{i}".encode('utf-8')  # Regular name

            # Create 60+ tokens to exceed MIN_CLONE_TOKENS threshold
            function = MockNode("function_definition", [
                identifier,
                MockNode("parameters"),
                MockNode("block", [
                    MockNode("if_statement", [
                        MockNode("identifier"),  # condition
                        MockNode("block", [MockNode("return_statement")])  # then
                    ])
                    for _ in range(30)  # 30 if statements * 3 nodes each = 90+ tokens
                ])
            ])
            regular_functions.append(function)

        root = MockNode("module", regular_functions)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # SHOULD flag regular functions as duplicates
        assert result["duplication_ratio"] > 50.0

    # ==================== Ruby Tests ====================

    def test_ruby_attr_accessor_not_duplicates(self):
        """Ruby attr_accessor declarations should not be flagged.

        These metaprogramming declarations create getters/setters but are
        data structure definitions, not logic duplication.
        """
        # Create 15 attr_accessor calls (Ruby pattern)
        attr_calls = []
        for method_name in ["attr_accessor", "attr_reader", "attr_writer"] * 5:
            identifier = MockNode("identifier")
            identifier.text = method_name.encode('utf-8')

            call = MockNode("call", [
                identifier,
                MockNode("argument_list", [
                    MockNode("simple_symbol") for _ in range(3)  # :name, :age, :email
                ])
            ])
            attr_calls.append(call)

        root = MockNode("class", attr_calls)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag attr_accessor as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_ruby_module_mixins_not_duplicates(self):
        """Ruby include/extend statements should not be flagged.

        Module mixins are like imports and should be filtered.
        """
        # Create 10 include/extend calls
        mixin_calls = []
        for method_name in ["include", "extend", "prepend"] * 4:  # 12 total (trim to 10)
            identifier = MockNode("identifier")
            identifier.text = method_name.encode('utf-8')

            call = MockNode("call", [
                identifier,
                MockNode("constant")  # Module name
            ])
            mixin_calls.append(call)

        root = MockNode("class", mixin_calls[:10])
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag module mixins as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_ruby_regular_method_calls_are_duplicates(self):
        """Regular Ruby method calls with identical logic SHOULD be flagged."""
        # Create 3 regular method calls (not attr_accessor/include)
        # Need 50+ tokens to trigger MIN_CLONE_TOKENS=50
        regular_calls = []
        for i in range(3):
            identifier = MockNode("identifier")
            identifier.text = "validate_presence_of".encode('utf-8')  # Regular method

            # Create method calls with 50+ tokens
            call = MockNode("call", [
                identifier,
                MockNode("argument_list", [
                    MockNode("simple_symbol", [MockNode("identifier")])
                    for _ in range(30)  # 30 symbols * 2 nodes = 60+ tokens
                ])
            ])
            regular_calls.append(call)

        root = MockNode("class", regular_calls)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # SHOULD flag regular method calls as duplicates
        assert result["duplication_ratio"] > 50.0

    # ==================== C# Tests ====================

    def test_csharp_attributes_not_duplicates(self):
        """C# attributes ([JsonProperty], [Serializable]) should not be flagged.

        Attributes are metadata decorations, similar to Python decorators.
        """
        # Create 15 attribute declarations (C# pattern)
        attributes = [
            MockNode("attribute_list", [
                MockNode("attribute", [
                    MockNode("identifier"),  # Attribute name
                    MockNode("attribute_argument_list")  # Arguments
                ])
            ])
            for _ in range(15)
        ]

        root = MockNode("class_declaration", attributes)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag attributes as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_csharp_event_declarations_not_duplicates(self):
        """C# event declarations should not be flagged.

        Event pattern is boilerplate for pub/sub, not logic duplication.
        """
        # Create 8 event declarations
        events = [
            MockNode("event_declaration", [
                MockNode("identifier"),  # Event name
                MockNode("event_handler_type")
            ])
            for _ in range(8)
        ]

        root = MockNode("class_declaration", events)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag event declarations as duplicates
        assert result["duplication_ratio"] == 0.0

    # ==================== TypeScript/JavaScript Tests ====================

    def test_typescript_decorators_not_duplicates(self):
        """TypeScript decorators (@Component, @Injectable) should not be flagged.

        Framework decorators (Angular, NestJS) are metadata, not logic.
        """
        # Create 12 TypeScript decorator nodes
        decorators = [
            MockNode("decorator", [
                MockNode("call_expression", [
                    MockNode("identifier"),  # Decorator name
                    MockNode("arguments")
                ])
            ])
            for _ in range(12)
        ]

        root = MockNode("program", decorators)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag TypeScript decorators as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_jsx_elements_not_duplicates(self):
        """JSX elements should not be flagged as duplicates.

        React template code has repetitive structure but represents UI layout,
        not business logic duplication.
        """
        # Create 15 JSX elements (React pattern)
        jsx_elements = [
            MockNode("jsx_element", [
                MockNode("jsx_opening_element", [MockNode("identifier")]),
                MockNode("jsx_text"),
                MockNode("jsx_closing_element", [MockNode("identifier")])
            ])
            for _ in range(15)
        ]

        root = MockNode("program", jsx_elements)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag JSX elements as duplicates
        assert result["duplication_ratio"] == 0.0

    def test_jsx_self_closing_not_duplicates(self):
        """JSX self-closing elements should not be flagged."""
        # Create 10 self-closing JSX elements
        jsx_components = [
            MockNode("jsx_self_closing_element",
                [MockNode("identifier")] + [MockNode("jsx_attribute") for _ in range(3)]
            )
            for _ in range(10)
        ]

        root = MockNode("program", jsx_components)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag self-closing JSX as duplicates
        assert result["duplication_ratio"] == 0.0

    # ==================== Integration Tests ====================

    def test_mixed_languages_filtering(self):
        """Test that multiple language-specific filters work together.

        File might have Python magic methods + JSX + Ruby attr_accessor
        (unlikely in practice, but tests filter composition).
        """
        # Mix of filtered nodes from different languages
        mixed_nodes = []

        # Python magic method
        py_identifier = MockNode("identifier")
        py_identifier.text = b"__init__"
        mixed_nodes.append(MockNode("function_definition", [py_identifier]))

        # Ruby attr_accessor
        rb_identifier = MockNode("identifier")
        rb_identifier.text = b"attr_accessor"
        mixed_nodes.append(MockNode("call", [rb_identifier]))

        # TypeScript decorator
        mixed_nodes.append(MockNode("decorator"))

        # JSX element
        mixed_nodes.append(MockNode("jsx_element"))

        # C# attribute
        mixed_nodes.append(MockNode("attribute"))

        # Repeat pattern 10 times
        repeated = mixed_nodes * 10

        root = MockNode("module", repeated)
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=root,
            context=None
        )

        # Should NOT flag any of these as duplicates
        assert result["duplication_ratio"] == 0.0
