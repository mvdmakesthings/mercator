# JavaScript Modern Patterns Test Fixtures

This directory contains comprehensive test fixtures for detecting modern JavaScript patterns.

## Files Overview

### 1. arrow_functions.js (58 lines)
Tests arrow function detection vs traditional functions.

**Patterns:**
- Basic arrow functions (single expression)
- Arrow functions with parameters
- Multi-line arrow functions with block bodies
- Async arrow functions
- Traditional function declarations (comparison)
- Traditional function expressions (comparison)

**Expected Metrics:**
- arrow_function_usage: 4
- traditional_function_count: 2
- Total functions: 6

### 2. const_let_usage.js (77 lines)
Tests modern variable declaration patterns.

**Patterns:**
- `const` declarations for immutable bindings
- `let` declarations for mutable variables
- `var` declarations (legacy pattern)
- Modern scoping in loops and blocks

**Expected Metrics:**
- const_declarations: 8
- let_declarations: 4
- var_declarations: 3
- const_let_ratio: 80% (12/15)

### 3. async_await.js (96 lines)
Tests asynchronous code patterns.

**Patterns:**
- Async function declarations
- Async arrow functions
- Multiple await expressions
- Error handling with try/catch
- Promise.all for parallel execution
- Legacy Promise.then() chains (comparison)
- Async IIFE

**Expected Metrics:**
- async_function_count: 5
- await_expression_count: 6
- async_await_usage: 11
- promise_then_usage: 1 (legacy)

### 4. destructuring.js (108 lines)
Tests destructuring patterns for objects and arrays.

**Patterns:**
- Object destructuring in variable declarations
- Object destructuring with renaming and defaults
- Nested object destructuring
- Array destructuring
- Array destructuring with rest operator
- Array destructuring with skipping
- Destructuring in function parameters
- Destructuring in loops

**Expected Metrics:**
- object_destructuring_count: 5
- array_destructuring_count: 4
- destructuring_usage: 9

### 5. optional_chaining.js (115 lines)
Tests safe navigation operators.

**Patterns:**
- Optional chaining for property access (`?.`)
- Optional chaining for method calls
- Optional chaining with array indexing
- Nullish coalescing operator (`??`)
- Combined usage of `?.` and `??`
- Safe navigation in complex expressions

**Expected Metrics:**
- optional_chaining_count: 6
- nullish_coalescing_count: 3
- safe_navigation_usage: 9

### 6. spread_operator.js (154 lines)
Tests spread syntax in various contexts.

**Patterns:**
- Array spread for merging and cloning
- Object spread for merging and cloning
- Spread in function calls
- Rest parameters in function declarations
- Conditional property spreading
- Immutable state updates with spread

**Expected Metrics:**
- array_spread_count: 4
- object_spread_count: 3
- function_spread_count: 2 (rest parameters)
- spread_operator_usage: 9

### 7. complex_example.js (262 lines)
Comprehensive example combining all modern patterns.

**Patterns:**
- All modern JavaScript syntax features
- Realistic API client implementation
- Modern state management (immutable patterns)
- Event emitter pattern
- Retry logic with exponential backoff
- Error handling with async/await
- Data transformation pipelines

**Expected Metrics:**
- arrow_function_usage: 8+
- const_let_ratio: 95%+
- async_await_usage: 6+
- destructuring_usage: 6+
- optional_chaining: 4+
- spread_operator: 5+
- modernization_score: 75-85 (high)

## Pattern Detection Summary

| Pattern | Total Instances | Files |
|---------|----------------|-------|
| Arrow Functions | 16+ | All |
| Const/Let | 30+ | All |
| Async/Await | 15+ | async_await.js, complex_example.js |
| Destructuring | 20+ | destructuring.js, complex_example.js |
| Optional Chaining | 10+ | optional_chaining.js, complex_example.js |
| Spread Operator | 15+ | spread_operator.js, complex_example.js |

## Usage in Tests

These fixtures should be used to validate the ModernPatternsExtractor:

```python
def test_arrow_functions():
    analyzer = JavaScriptAnalyzer(path, code)
    metrics = ModernPatternsExtractor().extract(analyzer)
    assert metrics["arrow_function_usage"] == 4

def test_const_let_ratio():
    analyzer = JavaScriptAnalyzer(path, code)
    metrics = ModernPatternsExtractor().extract(analyzer)
    assert metrics["const_let_ratio"] >= 80.0
```

## Pattern AST Node Types

For reference, Tree-sitter node types to detect:

- Arrow functions: `arrow_function`
- Const: `lexical_declaration` with `const`
- Let: `lexical_declaration` with `let`
- Var: `variable_declaration` with `var`
- Async: `async` modifier on function declarations
- Await: `await_expression`
- Destructuring: `object_pattern`, `array_pattern`
- Optional chaining: `optional_chain`
- Nullish coalescing: `??` binary operator
- Spread: `spread_element`
