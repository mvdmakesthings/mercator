"""
Code Churn Metric
-----------------
Measures the amount of code change over time (lines added, modified, or deleted).

High code churn can indicate unstable or frequently changing code, 
which may be more prone to bugs and harder to maintain. Tracking 
churn helps engineers identify risky areas and focus testing or 
refactoring efforts.
"""

def calculate_code_churn_metrics(code: str, previous_code: str = None):
    """
    Code Churn Metric
    -----------------
    Measures the amount of code change over time (lines added, modified, or deleted).
    If previous_code is None, returns the number of non-empty lines in code.
    If previous_code is provided, returns the number of lines in code that are not in previous_code (added lines).
    Returns both 'code_churn' and 'lines_added' for compatibility with tests.
    """
    code_lines = set(line.strip() for line in code.splitlines() if line.strip())
    if previous_code is None or not isinstance(previous_code, str):
        churn = len(code_lines)
        lines_added = churn
    else:
        prev_lines = set(line.strip() for line in previous_code.splitlines() if line.strip())
        lines_added = len(code_lines - prev_lines)
        churn = lines_added
    return {"code_churn": churn, "lines_added": lines_added}
