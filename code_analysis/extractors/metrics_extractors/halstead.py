"""
Halstead Metrics
---------------
A suite of software metrics that measure the complexity of code based on operators and operands.

- Vocabulary: Number of unique operators and operands.
- Length: Total number of operators and operands.
- Volume: Size of the implementation (in bits).
- Difficulty: How difficult the code is to write or understand.
- Effort: Estimated effort required to implement or maintain the code.

Halstead metrics help software engineers quantify code complexity,
estimate maintainability, and identify potentially error-prone modules.
"""

import math
import re


def calculate_halstead_metrics(code: str):
    """Halstead metrics (see Halstead, 1977; Elements of Software Science)."""
    operators = re.findall(
        r"\b(if|for|while|case|catch|&&|\|\||\?|\+|-|\*|/|=|==|!=|<=|>=|<|>|!|%|\^|~|&|\||\+=|-=|\*=|/=|%=|\^=|&=|\|=)\b",
        code,
    )
    operands = re.findall(r"\b[a-zA-Z_][a-zA-Z0-9_]*\b", code)
    n1 = len(set(operators))
    n2 = len(set(operands))
    N1 = len(operators)
    N2 = len(operands)
    vocabulary = n1 + n2
    length = N1 + N2
    volume = length * (0 if vocabulary == 0 else (math.log2(vocabulary)))
    difficulty = (n1 / 2) * (N2 / n2) if n2 != 0 else 0
    effort = difficulty * volume
    return {
        "halstead_vocabulary": vocabulary,
        "halstead_length": length,
        "halstead_volume": round(volume, 2),
        "halstead_difficulty": round(difficulty, 2),
        "halstead_effort": round(effort, 2),
    }
