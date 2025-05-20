"""
Code Duplication Metric
----------------------
Measures the amount of repeated code (clones) in a codebase, using a simple statement-based heuristic.

High code duplication increases maintenance cost, risk of bugs, and makes refactoring harder. Identifying and reducing duplication is key to improving code quality and maintainability.
"""
import re


def calculate_duplication_metrics(code: str):
    """
    Code duplication/clone detection: Measures repeated code blocks (simple line-based heuristic).
    See: Roy & Cordy, 2007.
    """
    # Extract all function call statements (e.g., 'bar();')
    call_pattern = re.compile(r"(\w+\s*\([^)]*\);)")
    statements = call_pattern.findall(code)
    statement_counts = {}
    for statement in statements:
        statement = statement.strip()
        statement_counts[statement] = statement_counts.get(statement, 0) + 1
    duplicated_statements = sum(
        count for count in statement_counts.values() if count > 1
    )
    duplication_ratio = duplicated_statements / len(statements) if statements else 0
    return {
        "duplicated_lines": duplicated_statements,
        "duplication_ratio": round(duplication_ratio, 3),
    }
