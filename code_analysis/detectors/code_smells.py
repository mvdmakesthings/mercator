"""
Detect common code smells in source code.
"""

def detect_code_smells(code: str):
    """
    Detect code smells in the given code.
    Returns a list of code smell descriptions for C#.
    """
    smells = []
    if code.count("class ") > 10:
        smells.append("Too many classes in one file")
    if any(len(line) > 120 for line in code.splitlines()):
        smells.append("Long line detected (>120 chars)")
    if code.count("public static void Main") == 0 and code.count("static void Main") == 0:
        smells.append("No entry point (Main method) found")
    if "// TODO" in code:
        smells.append("TODO comments present")
    # Add more C#-specific code smell heuristics as needed
    return smells
