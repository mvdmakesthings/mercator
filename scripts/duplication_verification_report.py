#!/usr/bin/env python3
"""
Duplication Verification Report Generator.

This script re-analyzes files identified as having high duplication and generates
a detailed markdown report showing:
- Which code blocks are duplicated
- Where they appear (line numbers)
- How many times they're duplicated
- Actual code snippets for manual verification

Usage:
    python3 scripts/duplication_verification_report.py [--threshold 20] [--output DUPLICATION_VERIFICATION.md]
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from dataclasses import dataclass

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from code_analysis.language_detection import detect_language
from code_analysis.analyzers.ast_parser import get_ast_parser


@dataclass
class DuplicateLocation:
    """Single occurrence of a duplicate code block."""
    start_line: int
    end_line: int
    code_snippet: str


@dataclass
class DuplicateGroup:
    """Group of duplicate code locations (same code appearing multiple times)."""
    hash_value: int
    size_tokens: int
    size_lines: int
    occurrences: List[DuplicateLocation]

    @property
    def occurrence_count(self) -> int:
        return len(self.occurrences)


class EnhancedDuplicationAnalyzer:
    """
    Enhanced duplication analyzer that captures detailed location information.

    Similar to the core DuplicationExtractor but preserves AST node references
    to extract line numbers and code snippets.
    """

    MIN_CLONE_TOKENS = 30
    TOKENS_PER_LINE = 3

    def __init__(self, code: str, ast_root: Any):
        """Initialize analyzer with source code and AST."""
        self.code = code
        self.code_lines = code.splitlines()
        self.ast_root = ast_root

    def analyze(self) -> List[DuplicateGroup]:
        """
        Analyze code for duplicates and return detailed duplicate groups.

        Returns:
            List of DuplicateGroup objects with location and code information
        """
        # Step 1: Tokenize with node references
        tokens = self._tokenize_with_nodes(self.ast_root)

        if len(tokens) < self.MIN_CLONE_TOKENS:
            return []

        # Step 2: Detect clones using rolling hash
        clone_positions = self._detect_clones(tokens)

        # Step 3: Convert to duplicate groups with locations
        duplicate_groups = self._create_duplicate_groups(tokens, clone_positions)

        # Step 4: Sort by occurrence count (most duplicated first)
        duplicate_groups.sort(key=lambda g: g.occurrence_count, reverse=True)

        return duplicate_groups

    def _tokenize_with_nodes(self, root: Any) -> List[Tuple[str, str, Any]]:
        """
        Traverse AST and extract normalized tokens WITH node references.

        Returns:
            List of (token_type, normalized_value, ast_node) tuples
        """
        tokens: List[Tuple[str, str, Any]] = []

        # Node types to ignore
        IGNORE_TYPES = {
            "comment",
            "line_comment",
            "block_comment",
            "single_line_comment",
            "multi_line_comment",
        }

        # Node types representing identifiers
        IDENTIFIER_TYPES = {
            "identifier",
            "type_identifier",
            "field_identifier",
            "variable_name",
            "property_identifier",
        }

        # Node types representing literals
        LITERAL_TYPES = {
            "integer_literal",
            "float_literal",
            "string_literal",
            "boolean_literal",
            "character_literal",
            "null_literal",
            "number",
            "string",
            "true",
            "false",
            "null",
            "nil",
        }

        def traverse(node: Any) -> None:
            """Recursively traverse AST and collect tokens with node references."""
            if not node:
                return

            node_type = node.type

            # Skip comments and whitespace
            if node_type in IGNORE_TYPES:
                return

            # Normalize identifiers and literals, preserve node reference
            if node_type in IDENTIFIER_TYPES:
                tokens.append(("ID", "ID", node))
            elif node_type in LITERAL_TYPES:
                tokens.append(("LIT", "LIT", node))
            else:
                tokens.append((node_type, node_type, node))

            # Traverse children
            if hasattr(node, "children"):
                for child in node.children:
                    traverse(child)

        traverse(root)
        return tokens

    def _detect_clones(
        self, tokens: List[Tuple[str, str, Any]]
    ) -> Dict[int, List[int]]:
        """
        Use rolling hash to find duplicate sequences.

        Returns:
            Dictionary mapping hash -> list of starting positions
        """
        if len(tokens) < self.MIN_CLONE_TOKENS:
            return {}

        hash_map: Dict[int, List[int]] = {}

        # Slide window over token sequence
        for i in range(len(tokens) - self.MIN_CLONE_TOKENS + 1):
            # Extract window of tokens (without node reference for hashing)
            window = [(t[0], t[1]) for t in tokens[i : i + self.MIN_CLONE_TOKENS]]

            # Compute hash
            window_hash = hash(tuple(window))

            # Track position
            if window_hash in hash_map:
                hash_map[window_hash].append(i)
            else:
                hash_map[window_hash] = [i]

        # Return only duplicates (2+ occurrences)
        return {h: pos for h, pos in hash_map.items() if len(pos) >= 2}

    def _create_duplicate_groups(
        self,
        tokens: List[Tuple[str, str, Any]],
        clone_positions: Dict[int, List[int]]
    ) -> List[DuplicateGroup]:
        """
        Convert clone positions to DuplicateGroup objects with locations.

        Args:
            tokens: Tokenized AST with node references
            clone_positions: Dictionary of hash -> positions

        Returns:
            List of DuplicateGroup objects
        """
        duplicate_groups = []

        for hash_value, positions in clone_positions.items():
            occurrences = []

            for start_pos in positions:
                # Get nodes in this clone sequence
                sequence_nodes = [
                    tokens[start_pos + i][2]
                    for i in range(min(self.MIN_CLONE_TOKENS, len(tokens) - start_pos))
                ]

                # Extract line range
                start_line = min(n.start_point[0] for n in sequence_nodes if n) + 1  # 1-indexed
                end_line = max(n.end_point[0] for n in sequence_nodes if n) + 1

                # Extract code snippet
                code_snippet = self._extract_code_snippet(start_line, end_line)

                occurrences.append(DuplicateLocation(
                    start_line=start_line,
                    end_line=end_line,
                    code_snippet=code_snippet
                ))

            # Estimate line count
            avg_line_count = sum(occ.end_line - occ.start_line + 1 for occ in occurrences) // len(occurrences)

            duplicate_groups.append(DuplicateGroup(
                hash_value=hash_value,
                size_tokens=self.MIN_CLONE_TOKENS,
                size_lines=avg_line_count,
                occurrences=occurrences
            ))

        return duplicate_groups

    def _extract_code_snippet(self, start_line: int, end_line: int) -> str:
        """
        Extract code snippet from source code.

        Args:
            start_line: Starting line number (1-indexed)
            end_line: Ending line number (1-indexed)

        Returns:
            Code snippet as string
        """
        # Convert to 0-indexed
        start_idx = max(0, start_line - 1)
        end_idx = min(len(self.code_lines), end_line)

        return "\n".join(self.code_lines[start_idx:end_idx])


def load_analysis_summary(summary_path: Path) -> Dict[str, Any]:
    """Load analysis summary JSON file."""
    with open(summary_path, 'r') as f:
        return json.load(f)


def analyze_file_duplication(filepath: Path) -> Optional[List[DuplicateGroup]]:
    """
    Analyze a single file for duplicates with detailed location tracking.

    Args:
        filepath: Path to source file

    Returns:
        List of DuplicateGroup objects, or None if analysis fails
    """
    try:
        # Read source code
        code = filepath.read_text(encoding='utf-8')

        # Detect language and get parser
        language = detect_language(str(filepath))
        if not language:
            return None

        ast_parser = get_ast_parser(language)
        if not ast_parser or not ast_parser.parser:
            return None

        # Parse code
        tree = ast_parser.parser.parse(bytes(code, 'utf8'))
        ast_root = tree.root_node

        # Analyze for duplicates
        analyzer = EnhancedDuplicationAnalyzer(code, ast_root)
        return analyzer.analyze()

    except Exception as e:
        print(f"Error analyzing {filepath}: {e}")
        return None


def generate_markdown_report(
    file_results: List[Tuple[str, float, List[DuplicateGroup]]],
    output_path: Path
) -> None:
    """
    Generate comprehensive markdown report.

    Args:
        file_results: List of (filepath, duplication_ratio, duplicate_groups) tuples
        output_path: Path to output markdown file
    """
    lines = []

    # Header
    lines.append("# Code Duplication Verification Report")
    lines.append("")
    lines.append(f"**Generated:** {Path.cwd()}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Summary
    total_files = len(file_results)
    total_duplicate_groups = sum(len(groups) for _, _, groups in file_results)
    avg_duplication = sum(ratio for _, ratio, _ in file_results) / total_files if total_files > 0 else 0

    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **Total Files Analyzed:** {total_files}")
    lines.append(f"- **Total Duplicate Groups:** {total_duplicate_groups}")
    lines.append(f"- **Average Duplication Ratio:** {avg_duplication:.2f}%")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Files sorted by duplication ratio
    lines.append("## Files Sorted by Duplication Ratio")
    lines.append("")

    for idx, (filepath, duplication_ratio, duplicate_groups) in enumerate(file_results, 1):
        # File header
        filename = Path(filepath).name
        lines.append(f"### {idx}. {filename} ({duplication_ratio:.1f}% duplication)")
        lines.append("")
        lines.append(f"**Path:** `{filepath}`")
        lines.append(f"**Duplicate Groups:** {len(duplicate_groups)}")
        lines.append("")

        if not duplicate_groups:
            lines.append("*No duplicate groups found (file too small or no duplicates detected)*")
            lines.append("")
            continue

        # Duplicate groups
        for group_idx, group in enumerate(duplicate_groups[:5], 1):  # Show top 5 groups per file
            lines.append(f"#### Duplicate Group #{group_idx}")
            lines.append("")
            lines.append(f"- **Occurrences:** {group.occurrence_count} times")
            lines.append(f"- **Size:** ~{group.size_lines} lines ({group.size_tokens} tokens)")
            lines.append("")

            # Show all occurrences
            for occ_idx, occurrence in enumerate(group.occurrences, 1):
                lines.append(f"**Location {occ_idx}:** Lines {occurrence.start_line}-{occurrence.end_line}")
                lines.append("")
                lines.append("```python")
                # Truncate very long snippets
                snippet = occurrence.code_snippet
                if len(snippet) > 1000:
                    snippet = snippet[:1000] + "\n... (truncated)"
                lines.append(snippet)
                lines.append("```")
                lines.append("")

            lines.append("---")
            lines.append("")

        if len(duplicate_groups) > 5:
            lines.append(f"*... and {len(duplicate_groups) - 5} more duplicate groups*")
            lines.append("")

        lines.append("")

    # Write to file
    output_path.write_text("\n".join(lines), encoding='utf-8')
    print(f"✓ Report written to: {output_path}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Generate detailed duplication verification report"
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=20.0,
        help="Minimum duplication ratio to include (default: 20%%)"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("DUPLICATION_VERIFICATION.md"),
        help="Output markdown file path"
    )
    parser.add_argument(
        "--summary",
        type=Path,
        default=Path("code_analysis/analysis_output/summary.json"),
        help="Path to analysis summary JSON"
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=20,
        help="Only analyze top N files with highest duplication (default: 20)"
    )

    args = parser.parse_args()

    # Load analysis summary
    if not args.summary.exists():
        print(f"Error: Summary file not found: {args.summary}")
        print("Run analysis first: uv run analyze code_analysis")
        sys.exit(1)

    print(f"Loading analysis summary from {args.summary}...")
    summary = load_analysis_summary(args.summary)

    # Extract file results
    results = summary.get("results", [])

    # Filter files by duplication threshold and sort
    files_to_analyze = []
    for result in results:
        filepath = result.get("filepath", "")
        metrics = result.get("metrics", {})
        duplication_ratio = metrics.get("duplication_ratio", 0.0)
        if duplication_ratio >= args.threshold:
            files_to_analyze.append((filepath, duplication_ratio))

    # Sort by duplication ratio (highest first)
    files_to_analyze.sort(key=lambda x: x[1], reverse=True)

    # Limit to top N
    files_to_analyze = files_to_analyze[:args.top_n]

    print(f"Found {len(files_to_analyze)} files with ≥{args.threshold}% duplication")
    print(f"Analyzing top {len(files_to_analyze)} files...")
    print("")

    # Analyze each file
    file_results = []
    for filepath, duplication_ratio in files_to_analyze:
        print(f"  Analyzing {Path(filepath).name}... ({duplication_ratio:.1f}%)")

        file_path = Path(filepath)
        if not file_path.exists():
            print(f"    Warning: File not found, skipping")
            continue

        duplicate_groups = analyze_file_duplication(file_path)
        if duplicate_groups is not None:
            file_results.append((filepath, duplication_ratio, duplicate_groups))
            print(f"    Found {len(duplicate_groups)} duplicate groups")
        else:
            print(f"    Analysis failed")

    print("")
    print(f"Successfully analyzed {len(file_results)} files")
    print("")

    # Generate report
    print("Generating markdown report...")
    generate_markdown_report(file_results, args.output)

    print("")
    print("✓ Duplication verification report generated successfully!")
    print(f"  Output: {args.output}")
    print(f"  Files analyzed: {len(file_results)}")
    print(f"  Total duplicate groups: {sum(len(groups) for _, _, groups in file_results)}")


if __name__ == "__main__":
    main()
