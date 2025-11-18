#!/usr/bin/env python3
"""
Script to refactor common AST traversal patterns to use TreeWalker utilities.
This reduces code duplication across analyzers.
"""
import re
import sys
from pathlib import Path


def refactor_child_iteration(content: str) -> tuple[str, int]:
    """
    Refactor: for child in self.get_node_children(node):
              child_type = self.get_node_type(child)

    To: for child, child_type in TreeWalker.iterate_children_with_type(node, self.get_node_type):

    Returns:
        Tuple of (refactored_content, number_of_replacements)
    """
    # Pattern 1: Two-line pattern with get_node_type on next line
    pattern1 = re.compile(
        r'for (\w+) in self\.get_node_children\((\w+)\):\s*\n\s+(\w+) = self\.get_node_type\(\1\)',
        re.MULTILINE
    )

    def replace1(match):
        child_var = match.group(1)
        node_var = match.group(2)
        type_var = match.group(3)
        return f'for {child_var}, {type_var} in TreeWalker.iterate_children_with_type({node_var}, self.get_node_type):'

    content, count1 = pattern1.subn(replace1, content)

    # Pattern 2: Inline pattern where get_node_type called in loop body
    pattern2 = re.compile(
        r'for (\w+) in self\.get_node_children\((\w+)\):',
        re.MULTILINE
    )

    # Only replace if followed by get_node_type within 3 lines
    lines = content.split('\n')
    modified_lines = []
    i = 0
    count2 = 0

    while i < len(lines):
        line = lines[i]
        match = pattern2.search(line)

        if match:
            child_var = match.group(1)
            node_var = match.group(2)

            # Check next few lines for get_node_type pattern
            found_type = False
            type_var = None
            check_range = min(i + 5, len(lines))

            for j in range(i + 1, check_range):
                next_line = lines[j]
                # Look for: child_type = self.get_node_type(child)
                type_match = re.search(rf'(\w+)\s*=\s*self\.get_node_type\({child_var}\)', next_line)
                if type_match:
                    type_var = type_match.group(1)
                    found_type = True
                    # Remove this line
                    lines[j] = ''
                    break

            if found_type and type_var:
                # Replace the for loop line
                indent = len(line) - len(line.lstrip())
                new_line = ' ' * indent + f'for {child_var}, {type_var} in TreeWalker.iterate_children_with_type({node_var}, self.get_node_type):'
                modified_lines.append(new_line)
                count2 += 1
            else:
                modified_lines.append(line)
        else:
            if line:  # Skip empty lines we created
                modified_lines.append(line)

        i += 1

    if count2 > 0:
        content = '\n'.join(modified_lines)

    return content, count1 + count2


def add_treewalker_import(content: str) -> str:
    """Add TreeWalker to imports if not already present."""
    if 'TreeWalker' in content:
        return content

    # Find the utils import line
    pattern = r'(from code_analysis\.analyzers\.utils import \([^)]+)\)'
    match = re.search(pattern, content, re.MULTILINE | re.DOTALL)

    if match:
        imports_section = match.group(1)
        if 'TreeWalker' not in imports_section:
            # Add TreeWalker to the import
            new_imports = imports_section.rstrip() + ',\n    TreeWalker,\n)'
            content = content.replace(match.group(0), new_imports)
    else:
        # Try single-line import
        pattern2 = r'from code_analysis\.analyzers\.utils import ([^\n]+)'
        match2 = re.search(pattern2, content)
        if match2:
            imports = match2.group(1).strip()
            if 'TreeWalker' not in imports:
                new_imports = f"from code_analysis.analyzers.utils import {imports}, TreeWalker"
                content = content.replace(match2.group(0), new_imports)

    return content


def refactor_file(filepath: Path) -> tuple[bool, int]:
    """
    Refactor a single file.

    Returns:
        Tuple of (file_was_modified, number_of_replacements)
    """
    print(f"Processing {filepath.name}...")

    with open(filepath) as f:
        original_content = f.read()

    # Apply refactorings
    content, replacements = refactor_child_iteration(original_content)

    if replacements > 0:
        # Add import
        content = add_treewalker_import(content)

        # Write back
        with open(filepath, 'w') as f:
            f.write(content)

        print(f"  ✓ Refactored {replacements} patterns in {filepath.name}")
        return True, replacements
    else:
        print(f"  - No patterns found in {filepath.name}")
        return False, 0


def main():
    """Main refactoring script."""
    base_dir = Path(__file__).parent.parent
    analyzers_dir = base_dir / 'code_analysis' / 'analyzers'

    analyzer_files = [
        analyzers_dir / 'javascript.py',
        analyzers_dir / 'csharp.py',
        analyzers_dir / 'python.py',
        analyzers_dir / 'ruby.py',
    ]

    total_modifications = 0
    total_files = 0

    print("Refactoring AST traversal patterns...")
    print("=" * 60)

    for filepath in analyzer_files:
        if filepath.exists():
            modified, count = refactor_file(filepath)
            if modified:
                total_files += 1
                total_modifications += count

    print("=" * 60)
    print(f"Summary: Refactored {total_modifications} patterns across {total_files} files")

    return 0 if total_modifications > 0 else 1


if __name__ == '__main__':
    sys.exit(main())
