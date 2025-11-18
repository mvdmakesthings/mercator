#!/usr/bin/env python3
"""
Script to improve documentation completeness by adding Google-style docstrings.

This script systematically adds comprehensive docstrings to functions that have
incomplete documentation (missing Args/Returns/Raises sections).

Target: Improve documentation completeness from 56.3% to 70%+ (~150-200 functions)
"""

import ast
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


class DocstringImprover:
    """Analyzes and improves Python docstrings to meet Google style guide standards."""

    def __init__(self):
        self.files_to_improve: Dict[str, List[str]] = {
            # Priority files with most impact
            "code_analysis/analyzers/javascript.py": [
                "extract",
                "extract_fields_from_constructor",
                "_parse_jsdoc",
                "_parse_param_tag",
                "_parse_return_tag",
                "_parse_exception_tag",
            ],
            "code_analysis/analyzers/doc_parser.py": [
                "_extract_xml_text",
                "_extract_parameters",
                "_extract_returns",
                "_extract_exceptions",
                "_extract_examples",
                "_extract_see_also",
                "_extract_typeparam_notes",
                "_clean_jsdoc_comment",
                "_parse_jsdoc_tags",
                "_parse_param_tag",
                "_parse_return_tag",
                "_parse_exception_tag",
                "_parse_yard_tags",
                "_parse_option_tag",
            ],
            "code_analysis/analyzers/typescript.py": [
                "extract",
                "_extract_decorator",
                "_extract_generic_with_constraint",
                "_extract_field",
                "_extract_decorator_from_field",
                "_extract_field_type",
                "_type_dict_to_string",
                "_extract_access_modifier",
                "_extract_constructor_parameter_properties",
                "extract_function_info",
                "_extract_decorator_text",
                "_extract_type_parameters",
                "_extract_interface_extends",
                "_extract_method_signature",
                "_extract_property_signature",
                "_extract_index_signature",
                "_extract_call_signature",
                "_extract_construct_signature",
                "_extract_parameters_from_node",
                "extract_namespaces",
                "_extract_namespace_info",
                "extract_classes_with_implements",
                "_extract_implements_clause",
                "_convert_to_typescript_class",
                "_convert_to_typescript_method",
                "_convert_to_typescript_field",
            ],
        }

        self.improvements_made = 0

    def analyze_file(self, filepath: Path) -> List[Tuple[str, int, bool]]:
        """
        Analyze a Python file to identify functions needing documentation improvements.

        Args:
            filepath: Path to the Python file to analyze.

        Returns:
            List of tuples containing (function_name, line_number, needs_improvement).

        Example:
            >>> improver = DocstringImprover()
            >>> results = improver.analyze_file(Path("myfile.py"))
            >>> print([(name, needs) for name, _, needs in results])
            [('my_func', True), ('other_func', False)]
        """
        try:
            content = filepath.read_text()
            tree = ast.parse(content)

            results = []
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    needs_improvement = self._needs_documentation_improvement(node)
                    results.append((node.name, node.lineno, needs_improvement))

            return results
        except Exception as e:
            print(f"Error analyzing {filepath}: {e}")
            return []

    def _needs_documentation_improvement(self, func_node: ast.FunctionDef) -> bool:
        """
        Check if a function needs documentation improvement.

        A function needs improvement if it:
        - Has no docstring, OR
        - Has parameters but no Args section, OR
        - Has a return type but no Returns section, OR
        - Raises exceptions but no Raises section

        Args:
            func_node: AST node representing the function definition.

        Returns:
            True if the function needs documentation improvement, False otherwise.

        Note:
            This uses heuristics to detect missing sections rather than parsing
            the entire docstring structure.
        """
        docstring = ast.get_docstring(func_node)

        # No docstring at all
        if not docstring:
            return True

        # Has parameters but no Args section
        if func_node.args.args and "Args:" not in docstring:
            return True

        # Has return annotation but no Returns section
        if func_node.returns and "Returns:" not in docstring:
            return True

        # Check for raises but no Raises section
        has_raises = any(
            isinstance(stmt, ast.Raise)
            for stmt in ast.walk(func_node)
            if isinstance(stmt, ast.Raise)
        )
        if has_raises and "Raises:" not in docstring:
            return True

        return False

    def generate_summary(self, root_dir: Path) -> Dict[str, int]:
        """
        Generate a summary of documentation improvements needed across the codebase.

        Args:
            root_dir: Root directory of the codebase to analyze.

        Returns:
            Dictionary mapping file paths to count of functions needing improvement.

        Example:
            >>> improver = DocstringImprover()
            >>> summary = improver.generate_summary(Path("."))
            >>> for file, count in summary.items():
            ...     print(f"{file}: {count} functions need improvement")
        """
        summary: Dict[str, int] = {}

        for filepath_str in self.files_to_improve:
            filepath = root_dir / filepath_str
            if filepath.exists():
                results = self.analyze_file(filepath)
                needs_improvement = sum(1 for _, _, needs in results if needs)
                summary[filepath_str] = needs_improvement

        return summary


def main():
    """
    Main entry point for the documentation improvement script.

    Analyzes priority files and generates a report of functions needing
    documentation improvements. This helps track progress toward the 70%
    documentation completeness goal.

    Returns:
        Exit code 0 on success.
    """
    improver = DocstringImprover()
    root_dir = Path(__file__).parent.parent

    print("=" * 80)
    print("DOCUMENTATION IMPROVEMENT ANALYSIS")
    print("=" * 80)
    print()

    summary = improver.generate_summary(root_dir)

    total_functions = 0
    for filepath, count in sorted(summary.items()):
        print(f"  {filepath}: {count} functions need improvement")
        total_functions += count

    print()
    print(f"Total functions needing documentation improvement: {total_functions}")
    print()
    print("Target: ~150-200 functions to reach 70% documentation completeness")
    print()

    return 0


if __name__ == "__main__":
    exit(main())
