"""
Base code smell detector class with shared utilities.

This module provides the abstract base class for language-specific code smell detectors,
along with common detection utilities and patterns.
"""

from __future__ import annotations

import logging
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, List, Optional, Set

from tree_sitter import Node

logger = logging.getLogger(__name__)


@dataclass
class CodeSmell:
    """Represents a detected code smell with description and optional line number."""
    description: str
    line_number: Optional[int] = None

    def __str__(self) -> str:
        if self.line_number is not None:
            return f"Line {self.line_number}: {self.description}"
        return self.description


class CodeSmellDetector(ABC):
    """Base class for language-specific code smell detectors."""

    # Configurable settings (can be overridden by subclasses or instance attributes)
    LINE_LENGTH_LIMIT = 120
    CHECK_ENTRY_POINTS = True  # Set to False to skip entry point checks globally

    def __init__(self) -> None:
        self._cached_lines: Optional[List[str]] = None
        self._cached_code: Optional[str] = None
        self._cached_ast: Optional[Node] = None
        self._parser: Optional[Any] = None

    @property
    def lines(self) -> Optional[List[str]]:
        """Get cached lines of code."""
        return self._cached_lines

    def _prepare_code(self, code: str) -> None:
        """
        Prepare and cache code for analysis.

        Args:
            code: Source code string to prepare
        """
        if code != self._cached_code:
            self._cached_lines = code.splitlines()
            self._cached_code = code
            self._cached_ast = None  # Invalidate cached AST

    def _get_ast(self, code: str, language: str) -> Optional[Node]:
        """
        Parse code and return the AST root node.

        Uses lazy initialization and caching.

        Args:
            code: Source code to parse
            language: Programming language identifier

        Returns:
            AST root node or None if parsing fails
        """
        if self._cached_ast is None or code != self._cached_code:
            try:
                from code_analysis.analyzers.ast_parser import get_ast_parser
                if self._parser is None:
                    self._parser = get_ast_parser(language)
                self._cached_ast = self._parser.parse(code)
            except (ImportError, ValueError, OSError, RuntimeError) as e:
                # Specific exceptions from AST parsing:
                # - ImportError: Tree-sitter parser not installed for language
                # - ValueError: Invalid language or unsupported syntax
                # - OSError: File system errors loading parser libraries
                # - RuntimeError: Parser initialization or parsing failures
                # Graceful degradation: fall back to string-based smell detection
                logger.debug(f"AST parsing failed for {language}: {e}")
                return None
        return self._cached_ast  # type: ignore[no-any-return]

    def _find_nodes_by_type(self, node: Node, node_types: Set[str], results: Optional[List[Node]] = None) -> List[Node]:
        """
        Recursively find all nodes of specified types in the AST.

        Args:
            node: The root node to search from
            node_types: Set of node type strings to find
            results: Accumulator list (used for recursion)

        Returns:
            List of matching nodes
        """
        if results is None:
            results = []

        if node.type in node_types:
            results.append(node)

        for child in node.children:
            self._find_nodes_by_type(child, node_types, results)

        return results

    def _should_check_entry_point(self, file_path: Optional[str]) -> bool:
        """
        Determine if entry point check should be performed for this file.

        Entry point checks are skipped for library modules. They should only be
        performed for:
        - Files in scripts/, bin/, or tools/ directories
        - Files with executable shebang (#!/usr/bin/env...)
        - Explicitly marked as scripts

        Args:
            file_path: Optional file path to analyze

        Returns:
            True if entry point check should be performed, False otherwise
        """
        if not self.CHECK_ENTRY_POINTS:
            return False

        if not file_path:
            # No path provided - skip entry point check (conservative approach)
            return False

        # Normalize path separators for cross-platform compatibility
        path_lower = file_path.lower().replace('\\', '/')

        # Check if file is in a scripts/bin/tools directory
        script_indicators = ['/scripts/', '/bin/', '/tools/', '/cli/']
        if any(indicator in path_lower for indicator in script_indicators):
            return True

        # Check if filename suggests it's a script (e.g., main.py, cli.py, __main__.py)
        script_names = ['main.py', 'cli.py', '__main__.py', 'run.py', 'app.py']
        if any(path_lower.endswith(name) for name in script_names):
            return True

        # Otherwise, assume it's a library module and skip entry point check
        return False

    def _detect_dangerous_calls(
        self,
        code: str,
        language: str,
        call_node_types: Set[str],
        dangerous_names: Set[str],
        message_template: str = "Use of {name}() (security risk)"
    ) -> List[CodeSmell]:
        """
        Generic dangerous call detector for all languages.

        Args:
            code: Source code to analyze
            language: Language name for AST parsing
            call_node_types: Set of node types representing function calls
            dangerous_names: Set of dangerous function names to detect
            message_template: Template for error message (use {name} placeholder)

        Returns:
            List of CodeSmell objects for detected dangerous calls
        """
        smells: List[CodeSmell] = []
        ast_root = self._get_ast(code, language)
        if not ast_root:
            return smells

        # Find all call nodes
        call_nodes = self._find_nodes_by_type(ast_root, call_node_types)

        for call_node in call_nodes:
            if not call_node.children:
                continue

            # Extract function name from call node
            func_name = None
            for child in call_node.children:
                if child.type == "identifier":
                    func_name = code[child.start_byte:child.end_byte]
                    break

            # Check if it's a dangerous call
            if func_name in dangerous_names:
                line_num = call_node.start_point[0] + 1
                message = message_template.format(name=func_name)
                smells.append(CodeSmell(message, line_num))

        return smells

    def _is_in_string_or_comment(self, line_number: int) -> bool:
        """
        Heuristic check if a line is inside a multi-line string/docstring or comment.

        This is a simple heuristic that tracks triple quotes. It's not perfect but
        catches most common cases like docstrings.

        Args:
            line_number: 1-based line number to check

        Returns:
            True if the line appears to be inside a string/docstring/comment
        """
        if not self.lines or line_number < 1 or line_number > len(self.lines):
            return False

        in_triple_quote = False
        quote_char = None  # Track which quote type we're in (""" or ''')

        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()

            # Check for triple quotes
            if '"""' in stripped:
                if not in_triple_quote:
                    in_triple_quote = True
                    quote_char = '"""'
                elif quote_char == '"""':
                    in_triple_quote = False
                    quote_char = None

            if "'''" in stripped:
                if not in_triple_quote:
                    in_triple_quote = True
                    quote_char = "'''"
                elif quote_char == "'''":
                    in_triple_quote = False
                    quote_char = None

            # If we've reached the target line, return whether we're in a string
            if i == line_number:
                return in_triple_quote

        return False

    def _check_line_patterns(
        self,
        patterns: List[tuple] | None = None,
        skip_strings: bool = True
    ) -> List[CodeSmell]:
        """
        Check lines for specific patterns and report code smells.

        Args:
            patterns: List of tuples (pattern, message, is_regex, strip_before_check)
                - pattern: String or regex pattern to match
                - message: Error message to report
                - is_regex: If True, pattern is regex; if False, literal substring match
                - strip_before_check: If True, strip line before checking (optional, default False)
            skip_strings: If True, skip lines that appear to be in strings/docstrings (default True)

        Returns:
            List of CodeSmell objects for detected patterns

        Example:
            >>> patterns = [
            ...     (r'\\bgoto\\b', "Use of 'goto' statement", True, False),
            ...     ("#region", "Use of #region (code smell)", False, False)
            ... ]
            >>> smells = self._check_line_patterns(patterns)
        """
        if patterns is None:
            patterns = []

        smells = []

        for i, line in enumerate(self.lines or [], 1):
            # Skip lines in strings/docstrings if requested
            if skip_strings and self._is_in_string_or_comment(i):
                continue

            for pattern_tuple in patterns:
                # Unpack tuple with default for optional 4th element
                pattern = pattern_tuple[0]
                message = pattern_tuple[1]
                is_regex = pattern_tuple[2]
                strip_before_check = pattern_tuple[3] if len(pattern_tuple) > 3 else False

                check_line = line.strip() if strip_before_check else line

                if is_regex:
                    # Use regex matching
                    if re.search(pattern, check_line):
                        smells.append(CodeSmell(message, i))
                else:
                    # Use literal substring matching
                    if pattern in check_line:
                        smells.append(CodeSmell(message, i))

        return smells

    def _count_entities(
        self,
        code: str,
        pattern: str,
        threshold: int,
        entity_name: str
    ) -> List[CodeSmell]:
        """
        Count entities (classes, functions, methods) and warn if over threshold.

        Args:
            code: Source code to analyze
            pattern: Regex pattern to match entities (should use MULTILINE flag)
            threshold: Maximum allowed count
            entity_name: Human-readable entity name for error message (e.g., "classes", "functions")

        Returns:
            List containing single CodeSmell if threshold exceeded, empty list otherwise

        Example:
            >>> smells = self._count_entities(code, r"^class ", 10, "classes")
        """
        count = len(re.findall(pattern, code, re.MULTILINE))
        if count > threshold:
            return [CodeSmell(f"Too many {entity_name} in one file")]
        return []

    @abstractmethod
    def detect_language_specific_smells(self, code: str, file_path: Optional[str] = None) -> List[CodeSmell]:
        """
        Detect language-specific code smells.

        Args:
            code: Source code to analyze
            file_path: Optional file path (used to determine if entry point check is needed)
        """
        pass

    def detect_common_smells(self, code: str) -> List[CodeSmell]:
        """Detect smells common to all languages."""
        self._prepare_code(code)
        smells = []

        # Check line length (configurable)
        for i, line in enumerate(self.lines or [], 1):
            if len(line) > self.LINE_LENGTH_LIMIT:
                smells.append(CodeSmell(f"Long line detected (>{self.LINE_LENGTH_LIMIT} chars)", i))

        # Check for TODOs using shared pattern checking
        common_patterns = [
            ("TODO", "TODO comment present", False, False),
        ]
        smells.extend(self._check_line_patterns(common_patterns))

        return smells

    def detect_smells(self, code: str, file_path: Optional[str] = None) -> List[CodeSmell]:
        """
        Main method to detect all code smells.

        Args:
            code: Source code to analyze
            file_path: Optional file path (used to determine if entry point check is needed)
        """
        if not code:
            return []

        self._prepare_code(code)
        smells = self.detect_common_smells(code)
        smells.extend(self.detect_language_specific_smells(code, file_path))
        return smells
