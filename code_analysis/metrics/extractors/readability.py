"""
Code Readability Metrics Extractor.

Analyzes code readability through multiple dimensions: identifier quality,
comment quality, and string literal usage patterns.

Code readability directly impacts maintainability, onboarding, and collaboration.
This extractor measures specific, actionable aspects of code that make it more
or less readable:

Identifier Quality:
------------------
- Meaningful names vs. abbreviations/single letters
- Consistent naming conventions (snake_case, camelCase, PascalCase)
- Appropriate length (not too short, not too verbose)
- Avoidance of meaningless prefixes/suffixes (temp_, data_, etc.)

Comment Quality:
---------------
- TODO/FIXME ratio: High ratios indicate technical debt
- Commented-out code: Dead code that should be removed
- Comment usefulness: Explains "why" not "what"

String Literal Quality:
---------------------
- F-string usage in Python (preferred over % formatting and .format())
- Template literal usage in JavaScript/TypeScript (preferred over + concatenation)
- String interpolation vs. concatenation across languages

Recommended Thresholds:
----------------------
- identifier_quality_score: 70-100 (higher is better)
- todo_comment_ratio: <10% (lower is better)
- commented_code_lines: 0 (lower is better)
- fstring_usage_percent: >80% for Python (higher is better)

Metrics Calculated:
------------------
- identifier_quality_score: Composite score (0-100) based on naming quality
- todo_comment_ratio: Percentage of comments that are TODO/FIXME
- commented_code_lines: Total lines of commented-out code
- fstring_usage_percent: Percentage of string formatting using f-strings (Python)

These metrics provide concrete, measurable targets for improving code readability
and reducing technical debt.
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)
from code_analysis.utils.extractor_helpers import (
    create_empty_metrics_result,
    safe_divide,
)


class ReadabilityExtractor:
    """
    Extracts code readability metrics from source code.

    Analyzes multiple dimensions of code readability including identifier quality,
    comment quality, and string literal usage patterns. Provides actionable metrics
    for improving code maintainability.

    Metrics calculated:
    - identifier_quality_score: Composite score (0-100) of naming quality
    - todo_comment_ratio: Percentage of comments that are TODO/FIXME
    - commented_code_lines: Total lines of commented-out code
    - fstring_usage_percent: Percentage using modern string formatting (Python)
    - short_identifier_count: Count of identifiers < 4 chars (excluding loop vars)
    - long_identifier_count: Count of identifiers > 25 chars
    - total_identifiers_analyzed: Total count of identifiers analyzed

    Dependencies:
    - LocExtractor: Provides comment_lines for calculating ratios

    Usage Examples:
        >>> from code_analysis.metrics.extractors.readability import ReadabilityExtractor
        >>> from code_analysis.analyzers.python import PythonAnalyzer
        >>>
        >>> # Analyze Python code
        >>> code = '''
        ... class UserAccount:
        ...     def calculate_total_price(self, items):
        ...         total = sum(item.price for item in items)
        ...         return f"Total: ${total:.2f}"
        ... '''
        >>> analyzer = PythonAnalyzer("example.py", code)
        >>> classes = analyzer.extract_classes(analyzer.ast)
        >>> functions = analyzer.extract_functions(analyzer.ast)
        >>>
        >>> extractor = ReadabilityExtractor()
        >>> result = extractor.extract(code, classes, functions, analyzer.ast, {"language": "python"})
        >>> print(result["identifier_quality_score"])  # High score for good names
        95.0
        >>> print(result["fstring_usage_percent"])  # 100% f-strings
        100.0

    Language-Specific Behavior:
        - Python: Analyzes f-strings vs .format() vs % formatting
        - JavaScript/TypeScript: Analyzes template literals vs string concatenation
        - C#: Verifies PascalCase for classes, camelCase for methods
        - All languages: Identifier quality, comment quality

    Edge Cases Handled:
        - Empty files: Returns zeros for all metrics
        - No functions/classes: Analyzes module-level code where possible
        - Missing AST: Graceful degradation (string analysis unavailable)
        - Unknown language: Returns generic metrics without language-specific analysis
    """

    name = "readability"
    depends_on: List[str] = ["loc"]

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate code readability metrics.

        Analyzes code string and AST to measure readability across multiple
        dimensions: identifiers, comments, and string literals.

        Args:
            code: Source code string (used for comment and string analysis)
            classes: Extracted class information (used for identifier analysis)
            functions: Extracted function information (used for identifier analysis)
            ast_root: Tree-sitter AST root node (used for advanced analysis)
            context: Context dict from dependency metrics (contains comment_lines from LocExtractor)

        Returns:
            Dictionary containing:
            - identifier_quality_score: Composite identifier quality (0-100)
            - todo_comment_ratio: Percentage of TODO/FIXME comments (0-100)
            - commented_code_lines: Count of commented-out code lines
            - fstring_usage_percent: Percentage using f-strings (0-100, Python only)
              or template_literal_usage_percent (for JavaScript/TypeScript)
            - short_identifier_count: Count of identifiers < 4 chars
            - long_identifier_count: Count of identifiers > 25 chars
            - total_identifiers_analyzed: Total count of identifiers

        Example:
            >>> result = extractor.extract(code, classes, functions, ast_root, context)
            >>> print(result["identifier_quality_score"])
            78.5
            >>> print(result["todo_comment_ratio"])
            12.3
            >>> print(result["fstring_usage_percent"])
            85.0
            >>> print(result["total_identifiers_analyzed"])
            42
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        # Handle empty code (but still analyze classes/functions if provided)
        if not code.strip() and not classes and not functions:
            return create_empty_metrics_result([
                "identifier_quality_score",
                "todo_comment_ratio",
                "commented_code_lines",
                "fstring_usage_percent",
            ])

        # Detect language for language-specific analysis
        language = self._detect_language(functions, classes, context)

        # Calculate sub-metrics
        identifier_metrics = self._analyze_identifier_quality(ast_root, classes, functions)
        identifier_score = identifier_metrics["identifier_quality_score"]
        todo_ratio, commented_lines = self._analyze_comment_quality(code, context)
        string_metrics = self._analyze_string_literals(ast_root, language)

        # Extract fstring_usage_percent from string metrics (language-specific)
        fstring_percent = string_metrics.get("fstring_usage_percent", 0.0) or \
                         string_metrics.get("template_literal_usage_percent", 0.0)

        # Combine all metrics
        result = {
            "identifier_quality_score": round(identifier_score, 2),
            "todo_comment_ratio": round(todo_ratio, 2),
            "commented_code_lines": commented_lines,
            "fstring_usage_percent": round(fstring_percent, 2),
        }

        # Add detailed identifier metrics
        result["short_identifier_count"] = identifier_metrics["short_identifier_count"]
        result["long_identifier_count"] = identifier_metrics["long_identifier_count"]
        result["total_identifiers_analyzed"] = identifier_metrics["total_identifiers_analyzed"]

        return result

    def _detect_language(
        self,
        functions: List[FunctionInfo],
        classes: List[ClassInfo],
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Detect programming language from code patterns and metadata.

        Uses heuristics based on context, function signatures, and class patterns
        to identify the source language.

        Args:
            functions: Extracted function information
            classes: Extracted class information
            context: Optional context dict that may contain language info

        Returns:
            Language identifier: "python", "javascript", "typescript", "csharp", "ruby", "unknown"

        Example:
            >>> language = self._detect_language([func], [], {"language": "python"})
            >>> print(language)
            "python"
        """
        # Priority 1: Check context for explicit language
        if context and "language" in context:
            return str(context["language"])

        # Priority 2: Check function signatures
        for func in functions:
            signature = func.signature.lower() if func.signature else ""

            # Python indicators: "def " at start, "__init__"
            if "def " in signature or func.name == "__init__":
                return "python"

            # JavaScript/TypeScript indicators: "=>" arrow functions
            if "=>" in signature:
                # Check for TypeScript type annotations
                if ":" in signature and (":" in signature.split("=>")[0]):
                    return "typescript"
                return "javascript"

            # C# indicators: "public", "private", "void", "async Task"
            if any(keyword in signature for keyword in ["public ", "private ", "protected ", "internal ", "void "]):
                return "csharp"

        # Priority 3: Check class patterns (namespace indicators)
        for cls in classes:
            # C# uses namespaces
            if cls.namespace and "." in cls.namespace:
                return "csharp"

        # Default: unknown language
        return "unknown"

    def _analyze_identifier_quality(
        self,
        ast_root: Optional[Any],
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
    ) -> Dict[str, Any]:
        """
        Analyze quality of identifiers (class names, method names, variables, parameters).

        Evaluates naming based on:
        - Length appropriateness (not too short, not too verbose)
        - Naming convention compliance (PascalCase for classes, snake_case/camelCase for others)
        - Avoidance of common abbreviations
        - Context-appropriate exceptions (loop variables i, j, k)

        Scoring algorithm (0-100 scale):
        - Start at 100 points per identifier
        - Length penalties:
          * 1 char (not in loops): -5 points
          * 2-3 chars (not loops): -4 points
          * 4-20 chars: Perfect (0 penalty)
          * 21-30 chars: -2 points (too verbose)
          * 30+ chars: -4 points (extremely verbose)
        - Casing convention penalties:
          * Classes should be PascalCase (first char uppercase): -2 if violated
          * Functions/variables should be snake_case or camelCase (first char lowercase): -2 if violated
        - Abbreviation penalties:
          * Each common abbreviation: -1 point
          * Common abbreviations: usr, btn, txt, num, str, arr, obj, cfg, tmp, mgr, ctx, req, res, auth, db

        Args:
            ast_root: Tree-sitter AST root node (for variable extraction)
            classes: Extracted class information
            functions: Extracted function information

        Returns:
            Dictionary containing:
            - identifier_quality_score: Average score 0-100 (higher is better)
            - short_identifier_count: Count of identifiers < 4 chars (excluding loop vars)
            - long_identifier_count: Count of identifiers > 25 chars
            - total_identifiers_analyzed: Total identifier count

        Example:
            >>> metrics = self._analyze_identifier_quality(ast_root, classes, functions)
            >>> print(metrics["identifier_quality_score"])
            85.7
            >>> print(metrics["short_identifier_count"])
            3
        """
        # Common abbreviations to detect
        abbreviations = {
            'usr', 'btn', 'txt', 'num', 'str', 'arr', 'obj', 'cfg', 'tmp',
            'mgr', 'ctx', 'req', 'res', 'auth', 'db', 'proc', 'msg', 'pwd'
        }

        # Loop variable names that are acceptable
        loop_vars = {'i', 'j', 'k'}

        # Collect all identifiers with their context
        identifiers = []

        # Collect class names
        for cls in classes:
            identifiers.append((cls.name, "class", False))

        # Collect function/method names and parameters
        all_functions = list(functions)
        for cls in classes:
            all_functions.extend(cls.methods)

        for func in all_functions:
            identifiers.append((func.name, "function", False))

            # Collect parameters
            if func.parameters:
                for param in func.parameters:
                    # Skip special parameters
                    if param.name not in {'self', 'cls', 'this', '@'}:
                        identifiers.append((param.name, "variable", False))

        # Note: We intentionally DON'T collect all variables from AST as they dilute the score
        # and we already have parameters which are more meaningful identifiers
        # Variables from AST would include loop counters, temporary vars, etc. that
        # are acceptable even with short names in certain contexts

        # Handle empty case
        if not identifiers:
            return {
                "identifier_quality_score": 0.0,
                "short_identifier_count": 0,
                "long_identifier_count": 0,
                "total_identifiers_analyzed": 0,
            }

        # Score each identifier
        scores = []
        short_count = 0
        long_count = 0

        for name, context, in_loop in identifiers:
            # Start with base score based on length (categorical approach)
            length = len(name)
            is_loop_exception = in_loop and name in loop_vars

            # Base length score (categorical)
            if is_loop_exception:
                score = 100  # Loop variables i, j, k are acceptable
            elif length == 1:
                score = 20  # Very poor: single letter
                short_count += 1
            elif 2 <= length <= 3:
                score = 40  # Poor: too short
                short_count += 1
            elif 4 <= length <= 20:
                score = 100  # Perfect: ideal length
            elif 21 <= length <= 30:
                score = 85  # Good but verbose
                long_count += 1
            else:  # > 30
                score = 60  # Poor: extremely verbose
                long_count += 1

            # Casing convention penalty
            if context == "class":
                # Classes should be PascalCase (first char uppercase)
                if name and not name[0].isupper():
                    score -= 10
            else:
                # Functions/variables should be snake_case or camelCase (first char lowercase)
                # Allow special names like __init__
                if name and not name.startswith('_') and name[0].isupper():
                    score -= 10

            # Abbreviation detection (case-insensitive) - HEAVY penalty
            name_lower = name.lower()
            # Check if the entire name is an abbreviation
            if name_lower in abbreviations:
                score = min(score, 30)  # Cap at 30 for pure abbreviations
            # Check for abbreviations as parts (e.g., usr_name, btn_click, get_usr)
            name_parts = name_lower.split('_')
            abbrev_count = sum(1 for part in name_parts if part in abbreviations)
            if abbrev_count > 0:
                score -= (abbrev_count * 20)  # -20 per abbreviation part

            # Ensure score doesn't go below 0
            score = max(0, score)
            scores.append(score)

        # Calculate average score
        avg_score = sum(scores) / len(scores) if scores else 0.0

        return {
            "identifier_quality_score": round(avg_score, 2),
            "short_identifier_count": short_count,
            "long_identifier_count": long_count,
            "total_identifiers_analyzed": len(identifiers),
        }

    def _collect_identifiers_from_ast(self, ast_root: Any) -> List[tuple[str, str, bool]]:
        """
        Collect variable identifiers from AST with loop context.

        Args:
            ast_root: Tree-sitter AST root node

        Returns:
            List of (name, context, in_loop) tuples
        """
        identifiers = []
        seen = set()  # Deduplicate variables

        def traverse(node: Any, in_loop: bool = False) -> None:
            """Traverse AST recursively tracking loop context."""
            if node is None:
                return

            node_type = node.type if hasattr(node, 'type') else str(node)

            # Track when we enter a loop context
            is_loop_node = node_type in [
                "for_statement",
                "while_statement",
                "for_in_clause",  # Python list comprehension
                "while_clause",
            ]

            # Extract identifiers from variable assignments and usage
            # Only track actual variable names, not all identifiers
            if node_type == "identifier":
                # Get parent to determine if this is a variable name
                parent_type = node.parent.type if hasattr(node, 'parent') and node.parent else None

                # Track identifiers in assignments and loop variables
                is_variable = parent_type in [
                    "assignment",
                    "expression_statement",
                    "for_in_clause",
                    "typed_parameter",
                    "typed_default_parameter",
                ]

                if is_variable:
                    try:
                        name = node.text.decode("utf-8") if hasattr(node.text, 'decode') else str(node.text)
                        # Deduplicate and skip special names
                        if name and name not in seen and not name.startswith('_'):
                            seen.add(name)
                            identifiers.append((name, "variable", in_loop or is_loop_node))
                    except (AttributeError, UnicodeDecodeError):
                        pass

            # Recursively traverse children
            if hasattr(node, 'children'):
                for child in node.children:
                    traverse(child, in_loop=in_loop or is_loop_node)

        traverse(ast_root)
        return identifiers

    def _analyze_comment_quality(
        self,
        code: str,
        context: Optional[Dict[str, Any]]
    ) -> tuple[float, int]:
        """
        Analyze quality of comments in the code.

        Evaluates:
        - TODO/FIXME ratio: Percentage of comments that are action items
        - Commented-out code: Lines of code that are commented out (dead code)

        Args:
            code: Source code string
            context: Context dict containing comment_lines from LocExtractor

        Returns:
            Tuple of (todo_ratio, commented_code_lines):
            - todo_ratio: Percentage of comments that are TODO/FIXME (0-100)
            - commented_code_lines: Count of commented-out code lines

        Example:
            >>> todo_ratio, commented_lines = self._analyze_comment_quality(code, context)
            >>> print(f"TODO ratio: {todo_ratio}%, Commented code: {commented_lines} lines")
            TODO ratio: 15.2%, Commented code: 8 lines
        """

        # Extract all comments from code
        comments = self._extract_comments(code)

        if not comments:
            return 0.0, 0

        # Count TODO/FIXME markers
        todo_keywords = ['TODO', 'FIXME', 'HACK', 'XXX', 'BUG', 'NOTE']
        todo_count = 0
        for comment in comments:
            # Case-insensitive search for TODO markers
            comment_upper = comment.upper()
            if any(keyword in comment_upper for keyword in todo_keywords):
                todo_count += 1

        # Calculate TODO ratio
        total_comments = len(comments)
        todo_ratio = safe_divide(todo_count * 100, total_comments)

        # Detect commented-out code
        commented_code_lines = sum(1 for comment in comments if self._looks_like_code(comment))

        return todo_ratio, commented_code_lines

    def _extract_comments(self, code: str) -> List[str]:
        """
        Extract all comment text from code.

        Handles single-line and multi-line comments for multiple languages:
        - Python: #, triple-quote strings
        - JavaScript/TypeScript: //, /* */
        - C#: //, /* */, ///

        Args:
            code: Source code string

        Returns:
            List of comment text strings (without comment markers)
        """
        comments = []
        in_multiline = False
        multiline_marker = None

        for line in code.split('\n'):
            stripped = line.strip()

            # Handle multi-line comments (Python docstrings)
            if not in_multiline:
                triple_double = '"""'
                triple_single = "'" * 3
                if stripped.startswith(triple_double) or stripped.startswith(triple_single):
                    multiline_marker = stripped[:3]
                    # Check if it's a single-line docstring
                    if stripped.count(multiline_marker) >= 2 and len(stripped) > 6:
                        # Single-line docstring
                        comments.append(stripped[3:-3].strip())
                        continue
                    else:
                        # Start of multi-line docstring
                        in_multiline = True
                        # Get content after opening quotes
                        content = stripped[3:].strip()
                        if content:
                            comments.append(content)
                        continue
                elif triple_double in stripped or triple_single in stripped:
                    # Handle docstring in middle of line
                    for marker in [triple_double, triple_single]:
                        if marker in stripped:
                            parts = stripped.split(marker)
                            if len(parts) >= 3:
                                # Single-line docstring embedded
                                comments.append(parts[1].strip())
                            break
                    continue
            else:
                # Inside multi-line comment
                if multiline_marker and multiline_marker in stripped:
                    # End of multi-line comment
                    in_multiline = False
                    # Get content before closing quotes
                    end_idx = stripped.find(multiline_marker)
                    content = stripped[:end_idx].strip()
                    if content:
                        comments.append(content)
                    multiline_marker = None
                    continue
                else:
                    # Middle of multi-line comment
                    if stripped:
                        comments.append(stripped)
                    continue

            # Handle C-style block comments (/* */)
            if '/*' in stripped:
                if '*/' in stripped:
                    # Single-line block comment
                    start = stripped.find('/*')
                    end = stripped.find('*/')
                    comment_text = stripped[start+2:end].strip()
                    if comment_text:
                        comments.append(comment_text)
                else:
                    # Start of multi-line block comment
                    in_multiline = True
                    multiline_marker = '*/'
                    start = stripped.find('/*')
                    comment_text = stripped[start+2:].strip()
                    if comment_text:
                        comments.append(comment_text)
                continue

            if in_multiline and multiline_marker == '*/':
                # Inside C-style block comment
                if '*/' in stripped:
                    in_multiline = False
                    end = stripped.find('*/')
                    comment_text = stripped[:end].strip()
                    if comment_text and comment_text != '*':
                        comments.append(comment_text)
                    multiline_marker = None
                else:
                    # Strip leading asterisks
                    comment_text = stripped.lstrip('*').strip()
                    if comment_text:
                        comments.append(comment_text)
                continue

            # Single-line comments
            if stripped.startswith('#'):
                comment_text = stripped[1:].strip()
                if comment_text:
                    comments.append(comment_text)
            elif stripped.startswith('///'):
                comment_text = stripped[3:].strip()
                if comment_text:
                    comments.append(comment_text)
            elif stripped.startswith('//'):
                comment_text = stripped[2:].strip()
                if comment_text:
                    comments.append(comment_text)

        return comments

    def _looks_like_code(self, comment_text: str) -> bool:
        """
        Determine if a comment contains commented-out code.

        Uses heuristics to detect code patterns like function definitions,
        assignments, control structures, etc.

        Args:
            comment_text: The comment text (without comment markers)

        Returns:
            True if the comment appears to contain code, False otherwise
        """
        import re

        # Skip empty or very short comments
        if not comment_text or len(comment_text.strip()) < 3:
            return False

        # Skip obvious documentation phrases
        doc_indicators = [
            'this function', 'this method', 'this class',
            'calculate', 'return', 'parameter', 'argument',
            'note:', 'important:', 'warning:', 'see also',
            'example:', 'usage:', 'description:',
            'the following', 'as follows', 'to do this',
        ]
        text_lower = comment_text.lower()
        # If it contains doc indicators AND doesn't have strong code patterns, it's probably not code
        has_doc_indicator = any(indicator in text_lower for indicator in doc_indicators)

        # Code patterns to detect
        code_patterns = [
            # Function/method definitions
            r'^\s*(def|function|class|interface|enum|struct)\s+\w+',
            # Import statements
            r'^\s*(import|from|require|include|using)\s+',
            # Control structures
            r'^\s*(if|for|while|switch|case|try|catch|finally|with)\s*[\(\:]',
            # Assignments with typical code values
            r'\w+\s*=\s*[\"\'\d\[\{\(]',
            r'\w+\s*=\s*(True|False|None|null|undefined|new\s)',
            # Function calls
            r'\w+\([^\)]*\)\s*[;:]?\s*$',
            # Return statements
            r'^\s*return\s+',
            # Variable declarations
            r'^\s*(const|let|var|public|private|protected|static)\s+\w+',
            # Property access
            r'\w+\.\w+(\(|\s*=)',
            # Method chaining
            r'\)\s*\.\s*\w+\(',
        ]

        for pattern in code_patterns:
            if re.search(pattern, comment_text, re.IGNORECASE):
                # If it has doc indicators, require stronger code evidence
                if has_doc_indicator:
                    # Check for multiple code patterns
                    matches = sum(1 for p in code_patterns if re.search(p, comment_text, re.IGNORECASE))
                    return matches >= 2
                return True

        return False

    def _analyze_string_literals(
        self,
        ast_root: Optional[Any],
        language: str,
    ) -> Dict[str, Any]:
        """
        Analyze string literal usage patterns.

        Evaluates use of modern string formatting:
        - Python: f-strings vs .format() vs % formatting
        - JavaScript/TypeScript: template literals vs + concatenation

        Args:
            ast_root: Optional AST root for advanced analysis
            language: Programming language

        Returns:
            Dictionary with language-specific metrics:
            - Python: fstring_usage_percent, legacy_string_formatting, format_call_count, total_formatted_strings
            - JavaScript/TypeScript: template_literal_usage_percent, string_concatenation_count, total_formatted_strings
            - Other: empty dict

        Example:
            >>> metrics = self._analyze_string_literals(ast_root, "python")
            >>> print(metrics["fstring_usage_percent"])
            87.5
        """
        if not ast_root:
            return {}

        if language == "python":
            return self._analyze_python_strings(ast_root)
        elif language in ("javascript", "typescript"):
            return self._analyze_javascript_strings(ast_root)
        else:
            return {}

    def _analyze_python_strings(self, ast_root: Any) -> Dict[str, Any]:
        """
        Analyze Python string formatting patterns.

        Counts f-strings, .format() calls, and % formatting.

        Args:
            ast_root: Python AST root node

        Returns:
            Dict with fstring_usage_percent, legacy_string_formatting, format_call_count, total_formatted_strings
        """
        fstrings = self._count_fstrings(ast_root)
        format_calls = self._count_format_calls(ast_root)
        percent_formatting = self._count_percent_formatting(ast_root)

        total_formatted = fstrings + format_calls + percent_formatting

        if total_formatted == 0:
            fstring_percent = 0.0
        else:
            fstring_percent = (fstrings / total_formatted) * 100

        return {
            "fstring_usage_percent": fstring_percent,
            "legacy_string_formatting": percent_formatting,
            "format_call_count": format_calls,
            "total_formatted_strings": total_formatted,
        }

    def _analyze_javascript_strings(self, ast_root: Any) -> Dict[str, Any]:
        """
        Analyze JavaScript/TypeScript string formatting patterns.

        Counts template literals and string concatenation.

        Args:
            ast_root: JavaScript/TypeScript AST root node

        Returns:
            Dict with template_literal_usage_percent, string_concatenation_count, total_formatted_strings
        """
        template_literals = self._count_template_literals(ast_root)
        concatenations = self._count_string_concatenation(ast_root)

        total_formatted = template_literals + concatenations

        if total_formatted == 0:
            template_percent = 0.0
        else:
            template_percent = (template_literals / total_formatted) * 100

        return {
            "template_literal_usage_percent": template_percent,
            "string_concatenation_count": concatenations,
            "total_formatted_strings": total_formatted,
        }

    def _count_fstrings(self, ast_root: Any) -> int:
        """
        Count f-strings in Python AST.

        F-strings are represented as string nodes with interpolation children.

        Args:
            ast_root: Python AST root node

        Returns:
            Count of f-strings
        """
        def traverse(node: Any) -> int:
            count = 0
            if not node:
                return count

            node_type = getattr(node, "type", "")

            # F-strings are strings with interpolation children
            if node_type == "string":
                children = getattr(node, "children", [])
                if any(getattr(child, "type", "") == "interpolation" for child in children):
                    count += 1

            # Recurse on children
            for child in getattr(node, "children", []):
                count += traverse(child)

            return count

        return traverse(ast_root)

    def _count_format_calls(self, ast_root: Any) -> int:
        """
        Count .format() method calls in Python AST.

        Args:
            ast_root: Python AST root node

        Returns:
            Count of .format() calls
        """
        def traverse(node: Any) -> int:
            count = 0
            if not node:
                return count

            node_type = getattr(node, "type", "")

            # Look for call nodes
            if node_type == "call":
                # Check if it's a .format() call
                children = getattr(node, "children", [])
                for child in children:
                    if getattr(child, "type", "") == "attribute":
                        # Check for "format" identifier
                        attr_children = getattr(child, "children", [])
                        for attr_child in attr_children:
                            if getattr(attr_child, "type", "") == "identifier":
                                text = getattr(attr_child, "text", b"")
                                if isinstance(text, bytes):
                                    text = text.decode("utf-8")
                                if text == "format":
                                    count += 1
                                    break

            # Recurse on children
            for child in getattr(node, "children", []):
                count += traverse(child)

            return count

        return traverse(ast_root)

    def _count_percent_formatting(self, ast_root: Any) -> int:
        """
        Count % formatting operations in Python AST.

        Args:
            ast_root: Python AST root node

        Returns:
            Count of % formatting operations
        """
        def traverse(node: Any) -> int:
            count = 0
            if not node:
                return count

            node_type = getattr(node, "type", "")

            # Look for binary_operator with % operator
            if node_type == "binary_operator":
                children = getattr(node, "children", [])
                # Check if left operand is a string and operator is %
                has_string = False
                has_percent = False

                for child in children:
                    child_type = getattr(child, "type", "")
                    if child_type == "string":
                        has_string = True
                    elif child_type == "%":
                        has_percent = True
                    # Also check text for % operator
                    text = getattr(child, "text", b"")
                    if isinstance(text, bytes):
                        text = text.decode("utf-8")
                    if text == "%":
                        has_percent = True

                if has_string and has_percent:
                    count += 1

            # Recurse on children
            for child in getattr(node, "children", []):
                count += traverse(child)

            return count

        return traverse(ast_root)

    def _count_template_literals(self, ast_root: Any) -> int:
        """
        Count template literals in JavaScript/TypeScript AST.

        Template literals are represented as template_string nodes.

        Args:
            ast_root: JavaScript/TypeScript AST root node

        Returns:
            Count of template literals
        """
        def traverse(node: Any) -> int:
            count = 0
            if not node:
                return count

            node_type = getattr(node, "type", "")

            # Template literals are template_string nodes
            if node_type == "template_string":
                count += 1

            # Recurse on children
            for child in getattr(node, "children", []):
                count += traverse(child)

            return count

        return traverse(ast_root)

    def _count_string_concatenation(self, ast_root: Any) -> int:
        """
        Count string concatenation operations in JavaScript/TypeScript AST.

        Args:
            ast_root: JavaScript/TypeScript AST root node

        Returns:
            Count of string concatenation operations
        """
        def traverse(node: Any) -> int:
            count = 0
            if not node:
                return count

            node_type = getattr(node, "type", "")

            # Look for binary_expression with + operator and string operands
            if node_type == "binary_expression":
                children = getattr(node, "children", [])
                has_string = False
                has_plus = False

                for child in children:
                    child_type = getattr(child, "type", "")
                    # Check for string literal
                    if child_type == "string":
                        has_string = True
                    # Check for + operator
                    elif child_type == "+":
                        has_plus = True
                    # Also check text for + operator
                    text = getattr(child, "text", b"")
                    if isinstance(text, bytes):
                        text = text.decode("utf-8")
                    if text == "+":
                        has_plus = True

                if has_string and has_plus:
                    count += 1

            # Recurse on children
            for child in getattr(node, "children", []):
                count += traverse(child)

            return count

        return traverse(ast_root)
