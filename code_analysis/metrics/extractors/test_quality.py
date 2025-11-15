"""
Test Quality Metrics Extractor.

This module analyzes test code to assess test quality and coverage through
various heuristics and patterns. It identifies test files, counts test functions,
measures assertion usage, and detects common test smells.

Test quality metrics help teams:
- Ensure tests are comprehensive and well-structured
- Identify weak tests (no assertions, empty catch blocks)
- Detect test anti-patterns (sleeps, excessive conditionals)
- Track assertion density for thoroughness

Language-specific detection:
- Python: pytest, unittest, assert statements, self.assert*
- JavaScript/TypeScript: jest, mocha, expect(), assert()
- Ruby: rspec, minitest, expect(), assert
- C#: NUnit, xUnit, MSTest, Assert.*

Metrics calculated:
- test_count: Total number of test functions/methods
- avg_assertions_per_test: Average assertions per test (higher = more thorough)
- tests_without_assertions: Count of tests with no assertions
- test_smells: Dictionary of detected test anti-patterns
- test_coverage_ratio: Ratio of test files to total files (calculated at aggregation)

Test Smells Detected:
- empty_catch_blocks: Try/catch with no handling in tests
- sleep_statements: time.sleep(), setTimeout() that make tests slow
- conditional_logic: if/else in tests (tests should be deterministic)
- tests_without_assertions: Tests that don't verify anything
- too_many_assertions: Tests with >5 assertions (should be split)

Recommended thresholds:
- avg_assertions_per_test: 2-5 (sweet spot for thorough but focused tests)
- tests_without_assertions: 0 (all tests should verify something)
- test_smells total: <10% of total tests
"""

from typing import Any, Dict, List, Optional, Set
import re

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.extractor_helpers import (
    safe_divide,
    create_empty_metrics_result,
)


class TestQualityExtractor:
    """
    Extracts test quality metrics from test code.

    Analyzes test files to measure test quality through assertion counting,
    test smell detection, and test coverage patterns.

    Metrics calculated:
    - test_count: Total number of test functions
    - avg_assertions_per_test: Average assertions per test
    - tests_without_assertions: Count of tests with no assertions
    - tests_with_excessive_assertions: Count of tests with >5 assertions
    - test_smells: Dict of smell type -> count
    - is_test_file: Boolean indicating if file is a test file

    Dependencies:
    - loc: Uses line count to calculate test ratios
    """

    name = "test_quality"
    depends_on: List[str] = ["loc"]

    # Test file name patterns
    TEST_FILE_PATTERNS = [
        r"test_.*\.py$",  # Python: test_foo.py
        r".*_test\.py$",  # Python: foo_test.py
        r".*\.test\.(js|ts|tsx)$",  # JS/TS: foo.test.js
        r".*\.spec\.(js|ts|tsx)$",  # JS/TS: foo.spec.ts
        r".*_spec\.rb$",  # Ruby: foo_spec.rb
        r"test.*\.rb$",  # Ruby: test_foo.rb
        r".*Test\.cs$",  # C#: FooTest.cs
        r".*Tests\.cs$",  # C#: FooTests.cs
    ]

    # Test framework import patterns
    TEST_IMPORT_PATTERNS = [
        # Python
        r"import\s+pytest",
        r"from\s+pytest",
        r"import\s+unittest",
        r"from\s+unittest",
        r"import\s+nose",
        r"from\s+nose",
        # JavaScript/TypeScript
        r"from\s+['\"]jest['\"]",
        r"require\(['\"]jest['\"]\)",
        r"from\s+['\"]mocha['\"]",
        r"require\(['\"]mocha['\"]\)",
        r"from\s+['\"]@testing-library",
        r"from\s+['\"]vitest['\"]",
        # Ruby
        r"require\s+['\"]rspec['\"]",
        r"require\s+['\"]minitest['\"]",
        r"require\s+['\"]test/unit['\"]",
        # C#
        r"using\s+NUnit\.Framework",
        r"using\s+Xunit",
        r"using\s+Microsoft\.VisualStudio\.TestTools\.UnitTesting",
    ]

    # Test function/method naming patterns
    TEST_FUNCTION_PATTERNS = [
        r"^test_",  # Python/Ruby: test_something
        r"^it\s+['\"]",  # JS/Ruby (RSpec): it "should do something"
        r"^describe\s+['\"]",  # JS/Ruby (RSpec): describe "Something"
        r"^\[Test\]",  # C#: [Test] attribute
        r"^\[Fact\]",  # C#: [Fact] attribute
        r"^\[Theory\]",  # C#: [Theory] attribute
        r"^\[TestMethod\]",  # C#: [TestMethod] attribute
    ]

    # Assertion patterns by language
    ASSERTION_PATTERNS = {
        "python": [
            r"\bassert\s+",  # Python: assert x == y
            r"self\.assert\w+\(",  # unittest: self.assertEqual()
            r"self\.fail\(",  # unittest: self.fail()
            r"pytest\.\w+\(",  # pytest: pytest.raises()
            r"@pytest\.mark\.",  # pytest markers
        ],
        "javascript": [
            r"\bexpect\(",  # jest/chai: expect(x).toBe(y)
            r"\bassert\(",  # node assert: assert(x)
            r"\.should\.",  # should.js: x.should.equal(y)
            r"\.toBe\(",  # jest matchers
            r"\.toEqual\(",
            r"\.toHaveBeenCalled\(",
            r"\.toThrow\(",
        ],
        "typescript": [
            r"\bexpect\(",
            r"\bassert\(",
            r"\.should\.",
            r"\.toBe\(",
            r"\.toEqual\(",
            r"\.toHaveBeenCalled\(",
            r"\.toThrow\(",
        ],
        "ruby": [
            r"\bexpect\(",  # RSpec: expect(x).to eq(y)
            r"\bassert\w*\(",  # Minitest: assert_equal()
            r"\.should\s+",  # RSpec: x.should eq(y)
            r"\.to\s+eq\(",  # RSpec: expect(x).to eq(y)
            r"\.to\s+be\w*\(",  # RSpec: expect(x).to be_truthy
        ],
        "csharp": [
            r"Assert\.\w+\(",  # NUnit/MSTest: Assert.AreEqual()
            r"Assert\.(True|False|Null|NotNull)\(",  # xUnit
            r"\.Should\(\)\.",  # FluentAssertions: x.Should().Be(y)
        ],
    }

    # Sleep/wait patterns (test smell)
    SLEEP_PATTERNS = [
        r"time\.sleep\(",  # Python
        r"Thread\.Sleep\(",  # C#
        r"sleep\(",  # Ruby
        r"setTimeout\(",  # JavaScript
        r"await\s+new\s+Promise.*setTimeout",  # JS/TS async sleep
        r"Thread\.currentThread\(\)\.sleep\(",  # Java (bonus)
    ]

    # Empty catch block patterns
    EMPTY_CATCH_PATTERNS = [
        r"except.*:\s*pass",  # Python: except: pass
        r"catch\s*\(\w+\)\s*\{\s*\}",  # JS/C#: catch (e) {}
        r"rescue.*\s+end",  # Ruby: rescue ... end (need to check if empty)
    ]

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate test quality metrics.

        Detects test files, counts test functions, measures assertion usage,
        and identifies test smells.

        Args:
            code: Source code string
            classes: Extracted class information
            functions: Extracted function information
            ast_root: Optional AST root node (used for advanced analysis)
            context: Optional context dict (may contain file_path, language)

        Returns:
            Dictionary containing:
            - test_count: Number of test functions
            - avg_assertions_per_test: Average assertions per test
            - tests_without_assertions: Count of tests with no assertions
            - tests_with_excessive_assertions: Count of tests with >5 assertions
            - test_smells: Dict of smell type -> count
            - is_test_file: Boolean indicating test file
        """
        # Check if this is a test file
        is_test_file = self._is_test_file(code, context)

        # If not a test file, return empty metrics
        if not is_test_file:
            result = create_empty_metrics_result([
                "test_count",
                "avg_assertions_per_test",
                "tests_without_assertions",
                "tests_with_excessive_assertions",
                "test_smells",
            ])
            result["is_test_file"] = False
            return result

        # Detect language from context or code
        language = self._detect_language(code, context)

        # Find all test functions
        test_functions = self._find_test_functions(functions, classes, code)

        if not test_functions:
            # Test file but no test functions found
            result = create_empty_metrics_result([
                "test_count",
                "avg_assertions_per_test",
                "tests_without_assertions",
                "tests_with_excessive_assertions",
                "test_smells",
            ])
            result["is_test_file"] = True
            return result

        # Analyze each test function
        test_count = len(test_functions)
        total_assertions = 0
        tests_without_assertions = 0
        tests_with_excessive_assertions = 0
        test_smells: Dict[str, int] = {
            "empty_catch_blocks": 0,
            "sleep_statements": 0,
            "conditional_logic": 0,
            "tests_without_assertions": 0,
            "too_many_assertions": 0,
        }

        for test_func in test_functions:
            # Count assertions in this test
            assertion_count = self._count_assertions(test_func, language, code)
            total_assertions += assertion_count

            if assertion_count == 0:
                tests_without_assertions += 1
                test_smells["tests_without_assertions"] += 1
            elif assertion_count > 5:
                tests_with_excessive_assertions += 1
                test_smells["too_many_assertions"] += 1

            # Detect test smells in this function
            test_smells["empty_catch_blocks"] += self._count_empty_catches(test_func, code)
            test_smells["sleep_statements"] += self._count_sleep_statements(test_func, code)
            test_smells["conditional_logic"] += self._count_conditional_logic(test_func, ast_root)

        # Calculate averages
        avg_assertions = round(safe_divide(total_assertions, test_count), 2)

        return {
            "test_count": test_count,
            "avg_assertions_per_test": avg_assertions,
            "tests_without_assertions": tests_without_assertions,
            "tests_with_excessive_assertions": tests_with_excessive_assertions,
            "test_smells": test_smells,
            "is_test_file": True,
        }

    def _is_test_file(self, code: str, context: Optional[Dict[str, Any]]) -> bool:
        """
        Determine if a file is a test file.

        Uses filename patterns and import detection heuristics.

        Args:
            code: Source code string
            context: Optional context with file_path

        Returns:
            True if file is detected as a test file
        """
        # Check filename pattern
        if context and "file_path" in context:
            file_path = context["file_path"]
            for pattern in self.TEST_FILE_PATTERNS:
                if re.search(pattern, file_path, re.IGNORECASE):
                    return True

        # Check for test framework imports
        for pattern in self.TEST_IMPORT_PATTERNS:
            if re.search(pattern, code, re.MULTILINE):
                return True

        return False

    def _detect_language(self, code: str, context: Optional[Dict[str, Any]]) -> str:
        """
        Detect programming language from context or code.

        Args:
            code: Source code string
            context: Optional context with language info

        Returns:
            Language identifier (python, javascript, typescript, ruby, csharp)
        """
        # Use context if available
        if context and "language" in context:
            return context["language"]

        # Detect from file extension in context
        if context and "file_path" in context:
            file_path = context["file_path"]
            if file_path.endswith(".py"):
                return "python"
            elif file_path.endswith((".js", ".jsx")):
                return "javascript"
            elif file_path.endswith((".ts", ".tsx")):
                return "typescript"
            elif file_path.endswith(".rb"):
                return "ruby"
            elif file_path.endswith(".cs"):
                return "csharp"

        # Fallback: detect from code patterns
        if re.search(r"def\s+\w+\(", code):
            return "python"
        elif re.search(r"function\s+\w+\(|const\s+\w+\s*=\s*\(", code):
            return "javascript"
        elif re.search(r":\s*\w+\s*=>|interface\s+\w+", code):
            return "typescript"
        elif re.search(r"def\s+\w+$", code, re.MULTILINE):
            return "ruby"
        elif re.search(r"(public|private|protected)\s+(static\s+)?\w+\s+\w+\(", code):
            return "csharp"

        return "python"  # Default fallback

    def _find_test_functions(
        self,
        functions: List[FunctionInfo],
        classes: List[ClassInfo],
        code: str,
    ) -> List[FunctionInfo]:
        """
        Find all test functions in the code.

        Args:
            functions: Standalone functions
            classes: Classes with methods
            code: Source code string

        Returns:
            List of FunctionInfo objects that are test functions
        """
        test_functions = []

        # Check standalone functions
        for func in functions:
            if self._is_test_function(func.name, func.signature or ""):
                test_functions.append(func)

        # Check class methods
        for cls in classes:
            for method in cls.methods:
                if self._is_test_function(method.name, method.signature or ""):
                    test_functions.append(method)

        return test_functions

    def _is_test_function(self, name: str, signature: str) -> bool:
        """
        Check if a function/method is a test.

        Args:
            name: Function name
            signature: Function signature

        Returns:
            True if function is a test
        """
        # Check name patterns
        for pattern in self.TEST_FUNCTION_PATTERNS:
            if re.search(pattern, name) or re.search(pattern, signature):
                return True

        return False

    def _count_assertions(
        self,
        func: FunctionInfo,
        language: str,
        code: str,
    ) -> int:
        """
        Count assertion statements in a test function.

        Args:
            func: FunctionInfo object
            language: Programming language
            code: Full source code

        Returns:
            Number of assertions found
        """
        # Get function body from code (simplified - uses line range if available)
        func_code = self._extract_function_code(func, code)

        # Get assertion patterns for language
        patterns = self.ASSERTION_PATTERNS.get(language, self.ASSERTION_PATTERNS["python"])

        assertion_count = 0
        for pattern in patterns:
            matches = re.findall(pattern, func_code)
            assertion_count += len(matches)

        return assertion_count

    def _extract_function_code(self, func: FunctionInfo, code: str) -> str:
        """
        Extract function code from full source.

        Args:
            func: FunctionInfo object
            code: Full source code

        Returns:
            Function code string
        """
        # If function has line range in metrics, use it
        if func.metrics and "line_start" in func.metrics and "line_end" in func.metrics:
            lines = code.splitlines()
            start = func.metrics["line_start"] - 1  # 0-indexed
            end = func.metrics["line_end"]
            return "\n".join(lines[start:end])

        # Fallback: search for function in code
        # Look for function definition
        func_pattern = rf"(def|function|it|describe)\s+{re.escape(func.name)}"
        match = re.search(func_pattern, code)
        if match:
            # Simple heuristic: get next 50 lines after function definition
            start_idx = match.start()
            remaining_code = code[start_idx:]
            lines = remaining_code.splitlines()[:50]  # Reasonable default
            return "\n".join(lines)

        # Last resort: return signature
        return func.signature or ""

    def _count_empty_catches(self, func: FunctionInfo, code: str) -> int:
        """
        Count empty catch/except blocks in a test.

        Args:
            func: FunctionInfo object
            code: Full source code

        Returns:
            Number of empty catch blocks
        """
        func_code = self._extract_function_code(func, code)
        count = 0

        for pattern in self.EMPTY_CATCH_PATTERNS:
            matches = re.findall(pattern, func_code)
            count += len(matches)

        return count

    def _count_sleep_statements(self, func: FunctionInfo, code: str) -> int:
        """
        Count sleep/wait statements in a test.

        Args:
            func: FunctionInfo object
            code: Full source code

        Returns:
            Number of sleep statements
        """
        func_code = self._extract_function_code(func, code)
        count = 0

        for pattern in self.SLEEP_PATTERNS:
            matches = re.findall(pattern, func_code)
            count += len(matches)

        return count

    def _count_conditional_logic(
        self,
        func: FunctionInfo,
        ast_root: Optional[Any],
    ) -> int:
        """
        Count conditional logic (if/else) in a test using AST.

        Args:
            func: FunctionInfo object
            ast_root: AST root node

        Returns:
            Number of conditional statements
        """
        if not ast_root:
            return 0

        # Find the function node in AST
        func_node = self._find_function_node(func, ast_root)
        if not func_node:
            return 0

        # Count if/else/switch statements in function
        conditional_count = 0

        def count_conditionals(node: Any) -> None:
            nonlocal conditional_count
            if not hasattr(node, "type"):
                return

            if node.type in {
                "if_statement",
                "if_expression",
                "switch_statement",
                "case_statement",
                "conditional_expression",
                "ternary_expression",
            }:
                conditional_count += 1

            # Traverse children
            if hasattr(node, "children"):
                for child in node.children:
                    count_conditionals(child)

        count_conditionals(func_node)
        return conditional_count

    def _find_function_node(self, func: FunctionInfo, ast_root: Any) -> Optional[Any]:
        """
        Find the AST node for a specific function.

        Args:
            func: FunctionInfo object
            ast_root: AST root node

        Returns:
            AST node for function, or None if not found
        """
        if not ast_root or not hasattr(ast_root, "type"):
            return None

        # Search for function definition nodes
        METHOD_NODE_TYPES = {
            "function_definition",
            "method_declaration",
            "function_declaration",
            "method_definition",
            "function",
            "method",
        }

        def search_node(node: Any) -> Optional[Any]:
            if not hasattr(node, "type"):
                return None

            # Check if this is a method node
            if node.type in METHOD_NODE_TYPES:
                # Try to extract name from node
                node_name = self._get_node_name(node)
                if node_name == func.name:
                    return node

            # Search children
            if hasattr(node, "children"):
                for child in node.children:
                    result = search_node(child)
                    if result:
                        return result

            return None

        return search_node(ast_root)

    def _get_node_name(self, node: Any) -> str:
        """
        Extract function/method name from AST node.

        Args:
            node: AST node

        Returns:
            Function name or empty string
        """
        if not hasattr(node, "children"):
            return ""

        # Look for identifier child
        for child in node.children:
            if hasattr(child, "type") and child.type in {"identifier", "property_identifier"}:
                if hasattr(child, "text"):
                    text = child.text
                    if isinstance(text, bytes):
                        return text.decode("utf-8")
                    return str(text)

        return ""
