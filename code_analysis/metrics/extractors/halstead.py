"""
Halstead Complexity Metrics Extractor.

Calculates Halstead metrics, which measure program complexity based on
the count of operators and operands in the code.

Halstead metrics were introduced by Maurice H. Halstead in 1977 as part of
his software science. These metrics provide quantitative measures of program
complexity that can predict development time, effort, and error rates.

Metrics Calculated:
-------------------
1. **Vocabulary (n)**: The sum of unique operators (n1) and unique operands (n2)
   - Formula: n = n1 + n2
   - Higher vocabulary indicates more complex language constructs

2. **Length (N)**: The sum of total operators (N1) and total operands (N2)
   - Formula: N = N1 + N2
   - Represents the total implementation size

3. **Volume (V)**: The minimum number of bits needed to encode the program
   - Formula: V = N × log₂(n)
   - Represents the size of the implementation in bits
   - Larger volume indicates more information content

4. **Difficulty (D)**: How difficult the code is to write or understand
   - Formula: D = (n1/2) × (N2/n2)
   - Based on the number of unique operators and total operands
   - Higher difficulty indicates more complex code

5. **Effort (E)**: The estimated mental effort to implement or understand
   - Formula: E = D × V
   - Combines difficulty and volume to estimate overall complexity
   - Measured in elementary mental discriminations

Operators vs Operands:
---------------------
- **Operators**: Keywords, symbols, and function calls that perform operations
  Examples: +, -, *, /, if, for, while, =, ==, &&, ||, function calls

- **Operands**: Variables, constants, and literals that are operated upon
  Examples: variable names, numeric literals, string literals, identifiers

Reference:
----------
Halstead, M. H. (1977). Elements of Software Science.
Elsevier North-Holland, Inc., New York, NY, USA.
"""

import math
from typing import Any, Dict, List, Optional, Set

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class HalsteadExtractor:
    """
    Extracts Halstead complexity metrics from code using AST analysis.

    This extractor analyzes the Abstract Syntax Tree (AST) to accurately
    count operators and operands, avoiding the pitfalls of regex-based
    approaches used in the legacy system.

    Metrics calculated:
    - halstead_vocabulary: Total unique operators and operands (n1 + n2)
    - halstead_length: Total operators and operands (N1 + N2)
    - halstead_volume: Size of implementation in bits (N × log₂(n))
    - halstead_difficulty: How difficult to write/understand ((n1/2) × (N2/n2))
    - halstead_effort: Estimated effort to implement (D × V)

    The extractor uses Tree-sitter node types to accurately identify
    operators and operands across different programming languages.
    """

    name = "halstead"
    depends_on: List[str] = []

    # Operator node types by category
    # These are common across C#, Python, JavaScript, TypeScript, Ruby
    OPERATOR_NODE_TYPES = {
        # Arithmetic operators
        "binary_expression",
        "unary_expression",
        "update_expression",
        "augmented_assignment_expression",

        # Comparison operators
        "comparison_operator",
        "relational_expression",

        # Logical operators
        "boolean_expression",
        "logical_expression",
        "not_expression",

        # Assignment
        "assignment_expression",
        "compound_assignment",

        # Control flow keywords
        "if_statement",
        "else_clause",
        "elif_clause",
        "for_statement",
        "while_statement",
        "do_statement",
        "switch_statement",
        "case_statement",
        "break_statement",
        "continue_statement",
        "return_statement",
        "throw_statement",
        "try_statement",
        "catch_clause",
        "finally_clause",
        "except_clause",

        # Other operators
        "conditional_expression",  # Ternary operator
        "lambda",
        "lambda_expression",
        "arrow_function",
        "member_access_expression",
        "invocation_expression",
        "call_expression",
        "subscript_expression",
        "slice_expression",
        "await_expression",
        "yield_statement",
        "range_expression",
    }

    # Keyword operators (language keywords that act as operators)
    OPERATOR_KEYWORDS = {
        "if", "else", "elif", "for", "while", "do", "switch", "case",
        "break", "continue", "return", "throw", "try", "catch",
        "finally", "except", "await", "yield", "new", "delete",
        "typeof", "instanceof", "in", "is", "as", "not", "and", "or",
        "when", "unless", "until", "loop", "repeat", "rescue", "ensure",
    }

    # Operator symbols
    OPERATOR_SYMBOLS = {
        # Arithmetic
        "+", "-", "*", "/", "%", "**", "//",
        # Comparison
        "==", "!=", "<", ">", "<=", ">=", "===", "!==",
        # Logical
        "&&", "||", "!", "and", "or", "not",
        # Bitwise
        "&", "|", "^", "~", "<<", ">>", ">>>",
        # Assignment
        "=", "+=", "-=", "*=", "/=", "%=", "**=",
        "&=", "|=", "^=", "<<=", ">>=", ">>>=",
        "&&=", "||=", "??=",
        # Other
        "?", ":", "=>", "->", "??", "?.", "!.",
        "++", "--",
    }

    # Operand node types
    OPERAND_NODE_TYPES = {
        "identifier",
        "type_identifier",
        "predefined_type",
        "integer_literal",
        "float_literal",
        "string_literal",
        "character_literal",
        "boolean_literal",
        "null_literal",
        "true",
        "false",
        "null",
        "none",
        "nil",
        "this",
        "self",
        "super",
        "qualified_name",
    }

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate Halstead complexity metrics from code.

        This method traverses the AST to count operators and operands,
        then calculates the five Halstead metrics.

        Args:
            code: Source code string
            classes: Extracted class information (not used directly)
            functions: Extracted function information (not used directly)
            ast_root: AST root node from Tree-sitter parser
            context: Optional context dict (not used)

        Returns:
            Dictionary containing:
            - halstead_vocabulary: Unique operators + unique operands (n1 + n2)
            - halstead_length: Total operators + total operands (N1 + N2)
            - halstead_volume: Implementation size in bits
            - halstead_difficulty: Difficulty to write/understand
            - halstead_effort: Estimated implementation effort

        Example:
            >>> extractor = HalsteadExtractor()
            >>> result = extractor.extract(code, classes, functions, ast_root)
            >>> print(f"Volume: {result['halstead_volume']}")
            Volume: 142.45
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        if not ast_root:
            # Fallback: use simple text-based counting
            return self._calculate_from_text(code)

        # Collect operators and operands from AST
        operators: List[str] = []
        operands: List[str] = []

        self._traverse_ast(ast_root, operators, operands)

        # Calculate metrics
        return self._calculate_metrics(operators, operands)

    def _traverse_ast(
        self,
        node: Any,
        operators: List[str],
        operands: List[str],
    ) -> None:
        """
        Recursively traverse AST to collect operators and operands.

        Args:
            node: Current AST node
            operators: List to accumulate operators
            operands: List to accumulate operands
        """
        if not node:
            return

        node_type = node.type if hasattr(node, "type") else str(node)

        # Check if this node is an operator
        if node_type in self.OPERATOR_NODE_TYPES:
            # Get the operator representation
            operator_text = self._get_operator_text(node)
            if operator_text:
                operators.append(operator_text)

        # Check if this node is an operand
        elif node_type in self.OPERAND_NODE_TYPES:
            operand_text = self._get_node_text(node)
            if operand_text:
                operands.append(operand_text)

        # Traverse children
        if hasattr(node, "children"):
            for child in node.children:
                self._traverse_ast(child, operators, operands)

    def _get_operator_text(self, node: Any) -> Optional[str]:
        """
        Get the text representation of an operator node.

        Args:
            node: AST node representing an operator

        Returns:
            String representation of the operator, or None if not extractable
        """
        node_type = node.type if hasattr(node, "type") else str(node)

        # For simple operator nodes, use the type itself
        if node_type in ["if_statement", "for_statement", "while_statement"]:
            # Extract keyword
            keyword = node_type.replace("_statement", "").replace("_clause", "")
            return keyword

        # For expression nodes, try to find the operator symbol
        if "expression" in node_type or "operator" in node_type:
            # Look for operator symbol in children
            if hasattr(node, "children"):
                for child in node.children:
                    child_text = self._get_node_text(child)
                    if child_text in self.OPERATOR_SYMBOLS:
                        return child_text

        # Try to get text from the node itself
        text = self._get_node_text(node)
        if text in self.OPERATOR_KEYWORDS or text in self.OPERATOR_SYMBOLS:
            return text

        # Return the node type as fallback
        return node_type

    def _get_node_text(self, node: Any) -> str:
        """
        Extract text content from an AST node.

        Args:
            node: AST node

        Returns:
            Text content of the node
        """
        if hasattr(node, "text"):
            # Tree-sitter nodes have a text attribute (bytes)
            if isinstance(node.text, bytes):
                return node.text.decode("utf-8", errors="ignore")
            return str(node.text)

        return ""

    def _calculate_metrics(
        self,
        operators: List[str],
        operands: List[str],
    ) -> Dict[str, Any]:
        """
        Calculate Halstead metrics from collected operators and operands.

        Args:
            operators: List of all operators found
            operands: List of all operands found

        Returns:
            Dictionary with the five Halstead metrics
        """
        # Count unique and total
        n1 = len(set(operators))  # Unique operators
        n2 = len(set(operands))   # Unique operands
        N1 = len(operators)        # Total operators
        N2 = len(operands)         # Total operands

        # Calculate vocabulary and length
        vocabulary = n1 + n2
        length = N1 + N2

        # Calculate volume
        # V = N × log₂(n)
        if vocabulary == 0:
            volume = 0.0
        else:
            volume = length * math.log2(vocabulary)

        # Calculate difficulty
        # D = (n1/2) × (N2/n2)
        if n2 == 0 or n1 == 0:
            difficulty = 0.0
        else:
            difficulty = (n1 / 2) * (N2 / n2)

        # Calculate effort
        # E = D × V
        effort = difficulty * volume

        return {
            "halstead_vocabulary": vocabulary,
            "halstead_length": length,
            "halstead_volume": round(volume, 2),
            "halstead_difficulty": round(difficulty, 2),
            "halstead_effort": round(effort, 2),
        }

    def _calculate_from_text(self, code: str) -> Dict[str, Any]:
        """
        Fallback method to calculate Halstead metrics from text.

        This is used when AST is not available. It uses simple pattern
        matching to identify operators and operands, similar to the
        legacy implementation but more robust.

        Args:
            code: Source code string

        Returns:
            Dictionary with Halstead metrics
        """
        import re

        # Find operator keywords and symbols
        operators: List[str] = []

        # Match operator keywords (word boundaries)
        for keyword in self.OPERATOR_KEYWORDS:
            pattern = r"\b" + re.escape(keyword) + r"\b"
            operators.extend(re.findall(pattern, code))

        # Match operator symbols
        for symbol in sorted(self.OPERATOR_SYMBOLS, key=len, reverse=True):
            # Sort by length to match longer operators first (e.g., === before ==)
            escaped_symbol = re.escape(symbol)
            count = len(re.findall(escaped_symbol, code))
            operators.extend([symbol] * count)

        # Find operands (identifiers, literals)
        # Match identifiers
        identifier_pattern = r"\b[a-zA-Z_][a-zA-Z0-9_]*\b"
        identifiers = re.findall(identifier_pattern, code)

        # Filter out keywords (they are operators, not operands)
        operands = [
            id for id in identifiers
            if id not in self.OPERATOR_KEYWORDS
        ]

        # Match numeric literals
        numeric_pattern = r"\b\d+\.?\d*\b"
        operands.extend(re.findall(numeric_pattern, code))

        # Match string literals (basic patterns)
        string_pattern = r'"[^"]*"|\'[^\']*\'|`[^`]*`'
        operands.extend(re.findall(string_pattern, code))

        return self._calculate_metrics(operators, operands)
