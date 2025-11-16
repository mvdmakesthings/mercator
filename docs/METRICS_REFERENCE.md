# Metrics Reference Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Understanding Metrics](#understanding-metrics)
3. [Quick Reference Table](#quick-reference-table)
4. [Detailed Metric Documentation](#detailed-metric-documentation)
   - [Complexity Metrics](#complexity-metrics)
   - [Size Metrics](#size-metrics)
   - [Documentation Metrics](#documentation-metrics)
   - [Type Safety Metrics](#type-safety-metrics)
   - [Maintainability Metrics](#maintainability-metrics)
   - [Design Metrics - Coupling](#design-metrics---coupling)
   - [Design Metrics - Cohesion](#design-metrics---cohesion)
   - [Design Metrics - Inheritance](#design-metrics---inheritance)
   - [Design Metrics - API Surface](#design-metrics---api-surface)
   - [Design Metrics - Other](#design-metrics---other)
   - [Halstead Complexity Metrics](#halstead-complexity-metrics)
   - [Quality Metrics - Dead Code](#quality-metrics---dead-code)
   - [Quality Metrics - Duplication](#quality-metrics---duplication)
   - [Quality Metrics - Readability](#quality-metrics---readability)
   - [Quality Metrics - Modern Patterns (Python)](#quality-metrics---modern-patterns-python)
   - [Quality Metrics - Modern Patterns (JavaScript/TypeScript)](#quality-metrics---modern-patterns-javascripttypescript)
   - [Quality Metrics - Modern Patterns (Ruby)](#quality-metrics---modern-patterns-ruby)
   - [Quality Metrics - Modernization Score](#quality-metrics---modernization-score)
   - [Quality Metrics - Dependencies](#quality-metrics---dependencies)
   - [Quality Metrics - Secrets Detection](#quality-metrics---secrets-detection)
   - [Quality Metrics - Test Quality](#quality-metrics---test-quality)
   - [Quality Metrics - SQALE Technical Debt](#quality-metrics---sqale-technical-debt)
   - [Quality Metrics - Behavioral/Git Metrics](#quality-metrics---behavioralgit-metrics)
   - [Quality Metrics - Security (SAST)](#quality-metrics---security-sast)
5. [Special Topics](#special-topics)
6. [Configuration Examples](#configuration-examples)

---

## Introduction

### Purpose of This Reference

This reference guide documents all 111 metrics calculated by Mercator, a code analysis toolkit that helps development teams understand code quality, maintainability, and technical debt. Each metric provides actionable insights into your codebase, enabling data-driven decisions about refactoring priorities and quality improvements.

### How to Use This Document

- **Quick Reference**: Use the [Quick Reference Table](#quick-reference-table) to scan all metrics at a glance
- **Detailed Documentation**: Read metric-specific sections for formulas, thresholds, and action items
- **Configuration**: See [Configuration Examples](#configuration-examples) to customize thresholds for your project
- **Special Topics**: Understand nuances like [Maintainability Index for Python](#maintainability-index-for-modern-python) and [Dead Code False Positives](#dead-code-false-positives-in-registry-patterns)

### Understanding Metric Thresholds and Severity Levels

Mercator evaluates each metric against configurable thresholds defined in `metricsConfig.json`. Four severity levels indicate how far a metric deviates from ideal values:

- **Good**: Within ideal range (no warning)
- **Warning**: Outside ideal range but acceptable
- **High**: Significantly degraded, needs attention
- **Critical**: Severe quality issue, immediate action required

For detailed threshold customization, see the [Configuration Guide](CONFIGURATION_GUIDE.md).

---

## Quick Reference Table

### Complexity Metrics (8)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `avg_cyclomatic_complexity` | 1-10 | Average McCabe cyclomatic complexity across all methods |
| `max_cyclomatic_complexity` | 1-15 | Highest cyclomatic complexity value in any single method |
| `avg_cognitive_complexity` | 1-10 | Average cognitive complexity (SonarSource standard) across methods |
| `max_cognitive_complexity` | 1-15 | Highest cognitive complexity in any single method |
| `high_cognitive_functions_count` | 0 | Number of functions with cognitive complexity >15 |
| `avg_nesting_depth` | 0-3 | Average nesting depth of code blocks |
| `max_nesting_depth` | 0-4 | Maximum nesting depth in the codebase |
| `cyclomatic_complexity_per_class` | 1-50 | Total cyclomatic complexity summed across all classes |

### Size Metrics (9)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `loc` | 200-400 | Total lines of code (all lines including comments) |
| `sloc` | 150-350 | Source lines of code (excluding comments and blanks) |
| `total_lines` | 100-8000 | Total lines in codebase (code + comments + blanks) |
| `blank_lines` | 20-100 | Total blank lines (indicates readability) |
| `comment_lines` | 20-100 | Total comment lines |
| `avg_method_length` | 5-20 | Average lines per method |
| `max_method_length` | 1-30 | Length of longest method |
| `min_method_length` | 2-5 | Length of shortest meaningful method |
| `method_length_per_class` | 50-200 | Total method lines per class |

### Documentation Metrics (3)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `documentation_coverage` | 80-100% | Percentage of classes/functions with documentation |
| `documentation_completeness` | 70-100% | Percentage with complete structured docs (params, returns) |
| `undocumented_public_items` | 0-10 | Count of public APIs without documentation |

### Type Safety Metrics (4)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `type_coverage_overall` | 80-100% | Overall type coverage (params + returns) |
| `type_coverage_params` | 80-100% | Percentage of parameters with type hints |
| `type_coverage_returns` | 80-100% | Percentage of functions with return type annotations |
| `any_type_usage` | 0-5 | Count of Any/any/unknown type usage (escape hatches) |

### Maintainability Metrics (2)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `maintainability_index` | 50-100 | Composite maintainability score (higher is better) |
| `comment_density` | 20-40% | Percentage of lines that are comments |

### Design Metrics - Coupling (6)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `avg_cbo` | 0-5 | Average coupling between objects across classes |
| `max_cbo` | 0-15 | Highest CBO value in any class |
| `avg_fan_in` | 0-5 | Average number of calls to methods |
| `max_fan_in` | 0-10 | Maximum calls to any single method |
| `avg_fan_out` | 0-5 | Average number of calls from methods |
| `max_fan_out` | 0-10 | Maximum calls from any single method |

### Design Metrics - Cohesion (2)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `avg_lcom` | 0-0.5 | Average lack of cohesion of methods (lower is better) |
| `max_lcom` | 0-0.7 | Highest LCOM value in any class |

### Design Metrics - Inheritance (3)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `max_inheritance_depth` | 2-4 | Maximum inheritance depth in codebase |
| `avg_children` | 0-5 | Average immediate subclasses per class |
| `max_children` | 0-10 | Maximum immediate subclasses of any class |

### Design Metrics - API Surface (2)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `api_surface_area_per_class` | 0-10 | Average public methods/fields/properties per class |
| `total_api_surface_area` | 10-100 | Total public methods/fields/properties in codebase |

### Design Metrics - Other (2)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `avg_rfc` | 0-20 | Average response for class (methods executed per message) |
| `max_rfc` | 0-50 | Highest RFC value in any class |

### Halstead Complexity Metrics (5)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `halstead_vocabulary` | 20-100 | Number of unique operators and operands |
| `halstead_length` | 50-300 | Total operators and operands |
| `halstead_volume` | 0-1000 | Size of implementation in bits |
| `halstead_difficulty` | 0-50 | Difficulty of understanding/writing code |
| `halstead_effort` | 0-50000 | Estimated effort to implement/maintain |

### Quality Metrics - Dead Code (2)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `dead_methods` | 0-10 | Count of methods never called |
| `percent_dead_methods` | 0-5% | Percentage of methods never called |

### Quality Metrics - Duplication (2)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `duplication_ratio` | 0-5% | Percentage of duplicated code |
| `duplicated_lines` | 0-50 | Total duplicated lines |

### Quality Metrics - Readability (3)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `identifier_quality_score` | 70-100 | Identifier naming quality score |
| `todo_comment_ratio` | 0-10% | Percentage of TODO/FIXME/HACK comments |
| `commented_code_lines` | 0 | Lines containing commented-out code |

### Quality Metrics - Modern Patterns (Python) (7)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `fstring_usage_percent` | 80-100% | Percentage using f-strings (modern formatting) |
| `async_functions` | 0+ | Count of async/await functions |
| `dataclass_usage` | 0+ | Count of @dataclass decorators |
| `pattern_matching` | 0+ | Count of match/case statements (Python 3.10+) |
| `walrus_operator` | 0+ | Count of walrus operator (:=) usage |
| `context_managers` | 0+ | Count of with statements |
| `total_comprehensions` | 0+ | List/dict/set comprehensions count |

### Quality Metrics - Modern Patterns (JavaScript/TypeScript) (6)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `arrow_function_usage` | 0+ | Count of arrow function expressions (=>) |
| `const_let_ratio` | 80-100% | Percentage using const/let vs var |
| `async_await_usage` | 0+ | Count of async functions and await expressions |
| `destructuring_usage` | 0+ | Count of object/array destructuring patterns |
| `optional_chaining` | 0+ | Count of optional chaining (?.) usage |
| `spread_operator` | 0+ | Count of spread operator (...) usage |

### Quality Metrics - Modern Patterns (Ruby) (4)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `safe_navigation` | 0+ | Count of safe navigation (&.) operator |
| `symbol_to_proc` | 0+ | Count of symbol-to-proc (&:) usage |
| `keyword_args` | 0+ | Count of keyword argument parameters |
| `endless_methods` | 0+ | Count of endless method definitions (Ruby 3.0+) |

### Quality Metrics - Modernization Score (1)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `modernization_score` | 70-100 | Weighted score for modern language feature adoption |

### Quality Metrics - Dependencies (10)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `total_dependencies` | 0-100 | Total package dependencies across ecosystems |
| `outdated_dependencies` | 0 | Dependencies behind latest version |
| `vulnerable_dependencies` | 0 | Dependencies with known CVEs |
| `critical_vulnerabilities` | 0 | Critical severity vulnerabilities (CVSS 9.0-10.0) |
| `high_vulnerabilities` | 0 | High severity vulnerabilities (CVSS 7.0-8.9) |
| `medium_vulnerabilities` | 0-5 | Medium severity vulnerabilities (CVSS 4.0-6.9) |
| `low_vulnerabilities` | 0-10 | Low severity vulnerabilities (CVSS 0.1-3.9) |
| `dependency_health_score` | 80-100 | Composite dependency health score |
| `python_dependencies` | 0+ | Python (PyPI) package count |
| `javascript_dependencies` | 0+ | JavaScript/TypeScript (npm) package count |
| `ruby_dependencies` | 0+ | Ruby (RubyGems) package count |

### Quality Metrics - Secrets Detection (4)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `total_secrets_found` | 0 | Hardcoded secrets detected (API keys, passwords, tokens) |
| `critical_secrets` | 0 | Critical secrets (AWS keys, private keys) |
| `high_confidence_secrets` | 0 | Secrets with >70% detection confidence |
| `avg_secret_entropy` | 0-4.0 | Average Shannon entropy of secrets |
| `high_entropy_secrets` | 0 | Secrets with entropy >4.0 (cryptographic material) |

### Quality Metrics - Test Quality (6)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `test_count` | 0+ | Total test functions in test files |
| `avg_assertions_per_test` | 2-5 | Average assertions per test |
| `tests_without_assertions` | 0 | Tests with no assertions (ineffective) |
| `tests_with_excessive_assertions` | 0 | Tests with >5 assertions (should split) |
| `test_empty_catch` | 0 | Tests with empty exception handlers |
| `test_sleep_statements` | 0 | Tests using sleep/wait (flaky tests) |
| `test_conditional_logic` | 0 | Tests with if/else statements |

### Quality Metrics - SQALE Technical Debt (2)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `sqale_debt_minutes` | 0-60 | Total technical debt in remediation minutes |
| `sqale_debt_ratio` | 0-5% | Debt as percentage of development cost |

### Quality Metrics - Behavioral/Git Metrics (6)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `file_churn_6months` | 0-20 | Commits to file in last 6 months |
| `contributor_count` | 2-5 | Unique contributors who modified file |
| `file_age_days` | 0-1825 | File age since first commit |
| `commits_last_30days` | 0-5 | Commits in last 30 days |
| `hotspot_score` | 0-30 | Complexity × churn score (0-100) |
| `temporal_coupling_pairs` | 0-5 | File pairs changing together frequently |
| `code_churn` | 0-10% | Percentage of code changed recently |
| `lines_added` | 0-200 | Lines added in time period |

### Quality Metrics - Security (SAST) (7)

| Metric | Ideal Range | Description |
|--------|-------------|-------------|
| `total_security_findings` | 0 | Total SAST vulnerabilities detected |
| `critical_findings` | 0 | Critical security findings (immediate fix) |
| `high_severity_findings` | 0 | High severity findings (fix before release) |
| `medium_severity_findings` | 0-5 | Medium severity findings |
| `low_severity_findings` | 0-10 | Low severity findings |
| `high_confidence_findings` | 0 | High confidence findings (low false positive rate) |
| `security_score` | 80-100 | Composite security score (0-100) |

---

## Detailed Metric Documentation

## Complexity Metrics

Complexity metrics measure how difficult code is to understand, test, and maintain. High complexity increases the likelihood of bugs and makes code harder to modify safely.

### avg_cyclomatic_complexity

**Definition**: The average McCabe cyclomatic complexity across all methods in the codebase.

**Formula**:
```
Cyclomatic Complexity (M) = E - N + 2P
Where:
  E = number of edges in control flow graph
  N = number of nodes
  P = number of connected components (typically 1)

Simplified for single method: M = decision_points + 1

Avg = Σ(method_complexity) / total_methods
```

**Ideal Range**: 1-10
**Thresholds**: Warning ≥10, High ≥20, Critical ≥50

**Why It Matters**: Cyclomatic complexity directly correlates with:
- **Testing effort**: Each decision point requires test coverage (minimum tests = complexity)
- **Bug probability**: Studies show defect density increases exponentially above complexity 10
- **Maintenance cost**: Complex methods take longer to understand and modify safely

**Action Items**:
- **If avg >10**: Identify high-complexity methods with `max_cyclomatic_complexity` metric
- **If avg >20**: Systematic refactoring needed—break down complex methods using Extract Method pattern
- **If avg >50**: Critical technical debt—prioritize refactoring before adding features

**Example**:
```python
# Bad: Cyclomatic Complexity = 8
def process_order(order, user, discount_code):
    if order.total > 100:
        if user.is_premium:
            if discount_code:
                if discount_code.is_valid():
                    return apply_premium_discount(order)
                else:
                    return apply_standard_discount(order)
            else:
                return apply_premium_pricing(order)
        elif user.is_standard:
            return apply_standard_pricing(order)
    return order

# Good: Cyclomatic Complexity = 2 (refactored into smaller methods)
def process_order(order, user, discount_code):
    if not meets_minimum_order(order):
        return order
    return apply_user_pricing(order, user, discount_code)

def apply_user_pricing(order, user, discount_code):
    if user.is_premium:
        return apply_premium_pricing(order, discount_code)
    return apply_standard_pricing(order)
```

---

### max_cyclomatic_complexity

**Definition**: The highest cyclomatic complexity value found in any single method.

**Ideal Range**: 1-15
**Thresholds**: Warning ≥15, High ≥25, Critical ≥40

**Why It Matters**: Even if average complexity is acceptable, a single highly complex method can:
- Become a bottleneck for team velocity (hard to understand and modify)
- Harbor latent bugs (impossible to test all paths)
- Create knowledge silos (only original author understands it)

**Action Items**:
- **If max >15**: Review method immediately—likely doing too much
- **If max >25**: Refactor urgently—method is untestable
- **If max >40**: Emergency refactoring—rewrite from scratch may be faster than understanding

**Example**:
A method with complexity 40 has at least 40 independent execution paths. Achieving full branch coverage requires 40+ test cases. This is a clear sign the method needs decomposition.

---

### avg_cognitive_complexity

**Definition**: The average cognitive complexity across all methods, based on the SonarSource standard. Unlike cyclomatic complexity, cognitive complexity accounts for nesting depth and structural clarity.

**Formula**:
```
Cognitive Complexity increments for:
- Each break in linear flow (if, while, for, catch, etc.) +1
- Nested structures: +1 per nesting level
- Recursion: +1

Does NOT increment for:
- else, elif, else if (not adding complexity)
- switch/case statements (linear decision)
```

**Ideal Range**: 1-10
**Thresholds**: Warning ≥15, High ≥25, Critical ≥50

**Why It Matters**: Cognitive complexity better predicts **human comprehension difficulty** than cyclomatic complexity:
- Accounts for psychological impact of nesting (deeply nested code is harder to reason about)
- Recognizes that not all control flow has equal mental burden
- More accurately identifies "hard to understand" code vs "hard to test" code

**Action Items**:
- **If avg >15**: Code readability concerns—add explanatory comments and refactor nested logic
- **If avg >25**: Serious comprehension issues—break methods into smaller, named units
- **If avg >50**: Critical—new team members will struggle, onboarding time increases

**Example**:
```javascript
// Cognitive Complexity = 7 (high nesting penalty)
function getWords(number) {  // +1
  if (number == 1) {  // +1
    return "one";
  } else if (number == 2) {  // +1
    return "a couple";
  } else if (number == 3) {  // +1
    return "a few";
  } else {  // +0 (no penalty for else)
    return "lots";
  }
}

// Refactored: Cognitive Complexity = 0 (dictionary lookup, no branching)
const WORD_MAP = {1: "one", 2: "a couple", 3: "a few"};
function getWords(number) {
  return WORD_MAP[number] || "lots";
}
```

**Cross-Reference**: Compare with `avg_cyclomatic_complexity` to identify methods that are complex to test vs complex to understand.

---

### max_cognitive_complexity

**Definition**: The highest cognitive complexity value in any single method.

**Ideal Range**: 1-15
**Thresholds**: Warning ≥25, High ≥40, Critical ≥60

**Why It Matters**: Functions exceeding cognitive complexity 15 (SonarQube's threshold) are:
- Difficult for developers to maintain
- Prone to bugs during modification
- Bottlenecks for code review (reviewers struggle to validate logic)

**Action Items**:
- **If max >25**: Priority refactoring candidate—simplify control flow and reduce nesting
- **If max >40**: Critical refactoring—extract nested blocks into named helper methods
- **If max >60**: Emergency—method is unmaintainable, rewrite required

---

### high_cognitive_functions_count

**Definition**: Count of functions with cognitive complexity exceeding 15 (SonarQube's recommended threshold).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥3, Critical ≥5

**Why It Matters**: This metric identifies **refactoring priorities**. Each function above the threshold represents:
- Immediate technical debt
- Increased defect risk
- Reduced team velocity (hard to modify)

**Action Items**:
- **If count >0**: Create refactoring tickets for each function
- **If count >3**: Implement refactoring sprints before adding features
- **If count >5**: Code quality crisis—stop feature development, focus on remediation

**Example Use Case**: In a Sprint Planning meeting, use this metric to allocate refactoring capacity:
```
high_cognitive_functions_count: 8
→ Allocate 2-3 story points per function
→ Target: Reduce count to 0 over next 2 sprints
```

---

### avg_nesting_depth

**Definition**: The average nesting depth of code blocks (if statements, loops, try-catch, etc.).

**Ideal Range**: 0-3
**Thresholds**: Warning ≥3, High ≥5, Critical ≥8

**Why It Matters**: Deep nesting creates "arrow code" or "pyramid of doom":
- Harder to follow execution flow
- Difficult to reason about all combinations
- Increases cognitive load exponentially (each level multiplies complexity)

**Action Items**:
- **If avg >3**: Use guard clauses (early returns) to reduce nesting
- **If avg >5**: Extract nested blocks into separate methods
- **If avg >8**: Rewrite using inversion of control or strategy pattern

**Example**:
```python
# Bad: Nesting depth = 4
def process_payment(user, amount):
    if user.is_authenticated:
        if user.has_sufficient_funds(amount):
            if user.account_is_active:
                if not user.is_blocked:
                    return charge_account(user, amount)
    return None

# Good: Nesting depth = 1 (guard clauses)
def process_payment(user, amount):
    if not user.is_authenticated:
        return None
    if not user.has_sufficient_funds(amount):
        return None
    if not user.account_is_active:
        return None
    if user.is_blocked:
        return None
    return charge_account(user, amount)
```

---

### max_nesting_depth

**Definition**: The maximum nesting depth found anywhere in the codebase.

**Ideal Range**: 0-4
**Thresholds**: Warning ≥4, High ≥6, Critical ≥10

**Why It Matters**: Even a single deeply nested block can:
- Signal complex business logic that needs decomposition
- Create maintenance nightmares (hard to debug)
- Indicate missing abstractions

**Action Items**:
- **If max >4**: Review the deepest method—likely needs extraction
- **If max >6**: Urgent refactoring—apply Compose Method pattern
- **If max >10**: Critical—method is incomprehensible, complete rewrite needed

---

### cyclomatic_complexity_per_class

**Definition**: Total cyclomatic complexity summed across all methods in each class.

**Ideal Range**: 1-50
**Thresholds**: Warning ≥50, High ≥75, Critical ≥100

**Why It Matters**: High total complexity per class indicates:
- Class is doing too much (violates Single Responsibility Principle)
- Difficult to test in isolation
- Candidate for decomposition into smaller classes

**Action Items**:
- **If total >50**: Review class responsibilities—likely doing too much
- **If total >75**: Refactor into multiple classes using Extract Class pattern
- **If total >100**: Critical—class is a "god object", needs major redesign

**Example**:
```
Class OrderProcessor:
  - total complexity: 120
  - methods: 15
  - avg complexity: 8

Action: Split into OrderValidator, PaymentProcessor, NotificationService
Result: 3 classes with avg complexity ~40 each
```

---

## Size Metrics

Size metrics measure code volume. While not inherently bad, excessive size correlates with complexity and maintainability issues.

### loc

**Definition**: Total lines of code, including all code, comments, and blank lines.

**Ideal Range**: 200-400 per file
**Thresholds**: Warning ≥400, High ≥600, Critical ≥1000

**Why It Matters**: Large files are:
- Harder to navigate and understand
- More likely to violate Single Responsibility Principle
- Difficult to review in pull requests

**Action Items**:
- **If >400**: Consider splitting into modules
- **If >600**: High priority for decomposition
- **If >1000**: Immediate action—file is unmanageable

---

### sloc

**Definition**: Source lines of code, excluding comments and blank lines (actual executable/declarative code).

**Ideal Range**: 150-350 per file
**Thresholds**: Warning ≥350, High ≥500, Critical ≥800

**Why It Matters**: SLOC is a better indicator of **actual code volume** than LOC:
- More accurate measure of implementation size
- Correlates with defect density
- Used in effort estimation

**Action Items**:
- **If >350**: Review for refactoring opportunities
- **If >500**: Break into smaller modules
- **If >800**: Critical—file needs major decomposition

**Example**:
```
File: order_processor.py
LOC: 1200
SLOC: 850
Comment lines: 200
Blank lines: 150

Action: SLOC >800 (critical) → Split into 3 modules:
  - order_validation.py (SLOC: 250)
  - payment_processing.py (SLOC: 300)
  - order_fulfillment.py (SLOC: 300)
```

---

### total_lines

**Definition**: Total lines across the entire codebase (code + comments + blanks).

**Ideal Range**: 100-8000 for small-medium projects
**Thresholds**: Warning ≥3000, High ≥5000, Critical ≥8000

**Why It Matters**: Tracks codebase growth over time:
- Rapid growth may indicate lack of abstraction
- Useful for capacity planning (review time, testing effort)
- Industry rule of thumb: 10-20 defects per 1000 lines

**Action Items**:
- Track trend over time (should grow sub-linearly with features)
- If growing faster than feature count, investigate code duplication
- Use with `duplication_ratio` to identify copy-paste issues

---

### blank_lines

**Definition**: Total blank lines in the codebase.

**Ideal Range**: 20-100 (higher is better for readability)
**Thresholds**: Warning <10, High <5, Critical <0 (inverse—lower is worse)

**Why It Matters**: Blank lines improve readability by:
- Separating logical sections
- Creating visual breathing room
- Making code scannable

**Action Items**:
- **If <10%**: Code is too dense—add blank lines between logical blocks
- Follow language conventions (e.g., PEP 8 for Python: 2 blanks between functions)

**Example**:
```python
# Bad: No blank lines (15% of file)
def calculate_total(items):
    total = 0
    for item in items:
        total += item.price
    return total
def apply_discount(total, discount):
    return total * (1 - discount)

# Good: Strategic blank lines (25% of file)
def calculate_total(items):
    total = 0

    for item in items:
        total += item.price

    return total


def apply_discount(total, discount):
    return total * (1 - discount)
```

---

### comment_lines

**Definition**: Total lines containing comments.

**Ideal Range**: 20-100 (higher is better)
**Thresholds**: Warning <10, High <5, Critical <0 (inverse)

**Why It Matters**: Comments explain **why**, not **what**:
- Document design decisions
- Explain non-obvious algorithms
- Provide context for future maintainers

**Action Items**:
- **If <10**: Add comments explaining complex logic and design decisions
- Focus on high-complexity methods (see `avg_cognitive_complexity`)
- Avoid obvious comments—good naming reduces comment needs

**Cross-Reference**: Use `comment_density` (percentage) for normalized comparison across files.

---

### avg_method_length

**Definition**: Average number of lines per method.

**Ideal Range**: 5-20 lines
**Thresholds**: Warning ≥20, High ≥30, Critical ≥50

**Why It Matters**: Short methods are:
- Easier to understand at a glance
- More reusable
- Simpler to test
- Aligned with Single Responsibility Principle

**Action Items**:
- **If avg >20**: Review longest methods using `max_method_length`
- **If avg >30**: Systematic refactoring—apply Extract Method pattern
- **If avg >50**: Critical—methods are doing too much

**Example**:
```ruby
# Bad: 45 lines (does too much)
def process_order(order)
  # Validate order (15 lines)
  # Calculate pricing (10 lines)
  # Apply discounts (8 lines)
  # Charge payment (12 lines)
end

# Good: 8 lines each (single responsibility)
def process_order(order)
  validate_order(order)
  pricing = calculate_pricing(order)
  discounted = apply_discounts(pricing)
  charge_payment(order, discounted)
end
```

---

### max_method_length

**Definition**: Length in lines of the longest method in the codebase.

**Ideal Range**: 1-30 lines
**Thresholds**: Warning ≥30, High ≥50, Critical ≥100

**Why It Matters**: Extremely long methods are:
- Impossible to understand without scrolling
- Difficult to test comprehensively
- Likely violating multiple design principles

**Action Items**:
- **If >30**: Refactor long method—break into smaller units
- **If >50**: Priority refactoring—method is unmaintainable
- **If >100**: Emergency—rewrite from scratch

**Rule of Thumb**: If a method doesn't fit on one screen (typically 30-50 lines), it's too long.

---

### min_method_length

**Definition**: Length in lines of the shortest meaningful method.

**Ideal Range**: 2-5 lines
**Thresholds**: Warning ≤1, High ≤0 (may indicate trivial methods)

**Why It Matters**: Extremely short methods can indicate:
- Over-abstraction (unnecessary indirection)
- Trivial delegation (adds no value)
- BUT: Can be appropriate for well-named, semantic clarity

**Action Items**:
- Review 1-line methods—ensure they add semantic value
- Acceptable for: facade patterns, semantic naming, API simplification
- Remove if trivial delegation with no abstraction benefit

**Example**:
```python
# Questionable: 1 line, adds no value
def get_total(self):
    return self.total

# Good: 1 line, adds semantic clarity
def is_eligible_for_discount(self):
    return self.total > 100 and self.user.is_premium
```

---

### method_length_per_class

**Definition**: Total lines of all methods in a class.

**Ideal Range**: 50-200 lines
**Thresholds**: Warning ≥200, High ≥300, Critical ≥500

**Why It Matters**: High method line totals indicate:
- Class is doing too much (violates SRP)
- Difficult to test in isolation
- Candidate for decomposition

**Action Items**:
- **If >200**: Review class responsibilities
- **If >300**: Refactor using Extract Class pattern
- **If >500**: Critical—class is a god object, needs redesign

---

## Documentation Metrics

Documentation metrics measure how well code is explained through comments, docstrings, and structured documentation.

### documentation_coverage

**Definition**: Percentage of classes and functions that have any form of documentation.

**Formula**:
```
documentation_coverage = (documented_items / total_items) × 100

Where documented_items = classes + functions with doc comments
```

**Ideal Range**: 80-100%
**Thresholds**: Warning <70%, High <50%, Critical <30%

**Why It Matters**: Documentation is essential for:
- **Onboarding**: New team members understand code faster
- **Maintenance**: Future developers (including your future self) understand intent
- **API usability**: Public APIs are unusable without documentation

**Action Items**:
- **If <70%**: Prioritize documenting public APIs and complex methods
- **If <50%**: Implement documentation standards and code review enforcement
- **If <30%**: Critical—documentation debt is blocking team effectiveness

**Example**:
```python
# Undocumented (doesn't count toward coverage)
def calculate_discount(total, user_type):
    if user_type == "premium":
        return total * 0.15
    return total * 0.05

# Documented (counts toward coverage)
def calculate_discount(total, user_type):
    """Calculate discount based on user type.

    Args:
        total: Order total amount
        user_type: Type of user ('premium' or 'standard')

    Returns:
        Discount amount as decimal (0.15 = 15%)
    """
    if user_type == "premium":
        return total * 0.15
    return total * 0.05
```

**Cross-Reference**: Use with `documentation_completeness` to assess documentation quality.

---

### documentation_completeness

**Definition**: Percentage of documented items that have **complete** structured documentation (parameters, return values, exceptions).

**Formula**:
```
documentation_completeness = (complete_docs / documented_items) × 100

Where complete_docs = items with StructuredDocumentation (params + returns)
```

**Ideal Range**: 70-100%
**Thresholds**: Warning <60%, High <40%, Critical <20%

**Why It Matters**: Incomplete documentation is almost as bad as no documentation:
- Misleads developers (missing parameter docs)
- Creates maintenance burden (undocumented exceptions)
- Reduces API usability

**Action Items**:
- **If <60%**: Add parameter and return type documentation to existing docs
- **If <40%**: Establish documentation templates (e.g., JSDoc, Google-style docstrings)
- **If <20%**: Critical—enforce complete docs in code review

**Example**:
```javascript
// Incomplete: Has description but missing param/return docs (doesn't count)
/**
 * Processes user payment
 */
function processPayment(user, amount) { }

// Complete: Has description, params, and returns (counts toward completeness)
/**
 * Processes user payment
 * @param {Object} user - The user object
 * @param {number} amount - Payment amount in dollars
 * @returns {Object} Payment confirmation with transaction ID
 * @throws {InsufficientFundsError} If user balance is too low
 */
function processPayment(user, amount) { }
```

---

### undocumented_public_items

**Definition**: Count of public classes and methods without documentation.

**Ideal Range**: 0-10
**Thresholds**: Warning ≥20, High ≥50, Critical ≥100

**Why It Matters**: Public APIs are contracts with users/consumers:
- Undocumented public APIs are unusable without reading source code
- Breaks encapsulation (forces users to understand implementation)
- Increases support burden (users ask questions instead of reading docs)

**Action Items**:
- **If >0**: Document all public APIs immediately (highest priority)
- Use language conventions (public methods in Python, exported functions in JS)
- Consider making undocumented items private if not part of public API

**Example**:
```python
# Bad: Public method without docs
class OrderProcessor:
    def process_order(self, order):
        """Process an order."""  # Too vague
        pass

# Good: Public method with complete docs
class OrderProcessor:
    def process_order(self, order):
        """Process an order and charge the customer.

        Args:
            order (Order): Order object with items and customer info

        Returns:
            OrderConfirmation: Confirmation with transaction ID

        Raises:
            PaymentError: If payment processing fails
            InvalidOrderError: If order validation fails
        """
        pass
```

---

## Type Safety Metrics

Type safety metrics (primarily for Python, TypeScript, and other gradually-typed languages) measure the use of type hints/annotations.

### type_coverage_overall

**Definition**: Overall type coverage percentage combining parameter and return type annotations.

**Formula**:
```
type_coverage_overall = (typed_params + typed_returns) / (total_params + total_functions) × 100
```

**Ideal Range**: 80-100%
**Thresholds**: Warning <60%, High <40%, Critical <20%

**Why It Matters**: Type hints provide:
- **IDE support**: Autocomplete, refactoring tools
- **Static analysis**: Catch bugs before runtime (mypy, TypeScript compiler)
- **Documentation**: Types serve as inline documentation
- **Refactoring confidence**: Safe to change code with type checking

**Action Items**:
- **If <60%**: Gradually add type hints to new code and modified functions
- **If <40%**: Run mypy/pyright in CI to enforce types on new code
- **If <20%**: Critical—consider TypeScript migration (JS) or strict typing policy

**Example**:
```python
# No type coverage (0%)
def calculate_total(items, discount):
    return sum(item.price for item in items) * (1 - discount)

# Full type coverage (100%)
def calculate_total(items: List[Item], discount: float) -> float:
    return sum(item.price for item in items) * (1 - discount)
```

---

### type_coverage_params

**Definition**: Percentage of function parameters with type hints.

**Ideal Range**: 80-100%
**Thresholds**: Warning <60%, High <40%, Critical <20%

**Why It Matters**: Parameter types are the **input contract**:
- Prevent invalid arguments (caught at development time)
- Enable IDE autocomplete for callers
- Document expected data structures

**Action Items**:
- **If <60%**: Add types to all new function parameters
- **If <40%**: Retrofit types to frequently-called functions
- **If <20%**: Critical—adopt gradual typing strategy

---

### type_coverage_returns

**Definition**: Percentage of functions with return type annotations.

**Ideal Range**: 80-100%
**Thresholds**: Warning <60%, High <40%, Critical <20%

**Why It Matters**: Return types are the **output contract**:
- Document what callers can expect
- Enable type checking of return statements
- Improve refactoring safety (compiler checks all call sites)

**Action Items**:
- **If <60%**: Add return types to public APIs first
- **If <40%**: Enforce return types in code review
- **If <20%**: Critical—no type safety benefits realized

---

### any_type_usage

**Definition**: Count of `Any` (Python), `any` (TypeScript), or `unknown` type usage—escape hatches that bypass type checking.

**Ideal Range**: 0-5
**Thresholds**: Warning ≥10, High ≥20, Critical ≥50

**Why It Matters**: `Any` defeats the purpose of type checking:
- Disables static analysis for that variable
- Creates "type safety holes" (bugs can slip through)
- Often indicates poorly understood types

**Action Items**:
- **If >0**: Review each `Any` usage—replace with concrete types or generics
- **If >10**: Conduct type system training for team
- **If >20**: Critical—type system is ineffective

**Example**:
```python
# Bad: Any defeats type checking
def process_data(data: Any) -> Any:
    return data.transform()  # No autocomplete, no type checking

# Good: Specific types enable checking
def process_data(data: DataFrame) -> ProcessedData:
    return data.transform()
```

---

## Maintainability Metrics

Maintainability metrics predict how easy code is to modify and maintain over time.

### maintainability_index

**Definition**: Composite index (0-100) estimating code maintainability based on Halstead metrics, cyclomatic complexity, and lines of code. Higher is better.

**Formula** (Oman & Hagemeister, 1992):
```
MI = 171 - 5.2 × ln(Halstead_Volume) - 0.23 × Cyclomatic_Complexity - 16.2 × ln(LOC)
MI_normalized = (MI / 171) × 100  # Scale to 0-100
```

**Ideal Range**: 50-100
**Thresholds**: Warning <35, High <25, Critical <15

**⚠️ Important for Python/Modern Code**: The original formula (1992) was designed for C and Pascal. Modern Python code with type hints and descriptive names naturally scores **lower** due to:
- Type hints increase Halstead vocabulary
- Descriptive naming increases operand count
- Rich standard library imports increase vocabulary

**Adjusted Thresholds for Python**:
- **Good**: 35-100 (healthy modern Python)
- **Warning**: 25-35 (room for improvement)
- **High**: 15-25 (needs attention)
- **Critical**: <15 (truly problematic)

**Why It Matters**: MI correlates with:
- Maintenance effort (lower MI = higher cost)
- Defect probability
- Developer comprehension time

**Action Items**:
- **If <35**: Review high-complexity methods (see `avg_cyclomatic_complexity`)
- **If <25**: Refactor long methods (see `avg_method_length`)
- **If <15**: Critical—rewrite method from scratch
- **Track trends**: MI should improve or stay stable over time

**Example**:
```python
# Low MI (~18): Long, complex, many unique tokens
def process_order_with_validation_and_payment_and_notifications(
    order: Optional[Union[StandardOrder, PremiumOrder, EnterpriseOrder]],
    user: Optional[User],
    payment_method: Optional[Union[CreditCard, PayPal, BankTransfer]],
    discount_code: Optional[str],
    notification_preferences: Dict[str, bool]
) -> Tuple[Optional[OrderConfirmation], List[ValidationError]]:
    # 50 lines of nested if statements and calculations
    pass

# Higher MI (~55): Shorter, simpler, fewer tokens
def process_order(order: Order, user: User) -> OrderConfirmation:
    validate_order(order)
    payment = charge_user(user, order.total)
    notify_user(user, order)
    return create_confirmation(order, payment)
```

**Cross-Reference**: See [Maintainability Index for Modern Python](#maintainability-index-for-modern-python) in Special Topics.

---

### comment_density

**Definition**: Percentage of lines that are comments.

**Formula**:
```
comment_density = (comment_lines / total_lines) × 100
```

**Ideal Range**: 20-40%
**Thresholds**: Warning <15% or >45%, High <10% or >50%, Critical <0% or >60%

**Why It Matters**: Balance is key:
- **Too low (<15%)**: Insufficient explanation, especially for complex logic
- **Too high (>45%)**: Over-commenting, noise, possibly obsolete comments

**Action Items**:
- **If <15%**: Add comments explaining WHY, not WHAT (focus on non-obvious logic)
- **If >45%**: Review comments—remove obvious ones, update outdated ones
- **Sweet spot**: 25-35% for most codebases

**Example**:
```python
# Bad: Over-commenting (comment density ~60%)
# This function calculates the total
def calculate_total(items):
    # Initialize total to zero
    total = 0
    # Loop through all items
    for item in items:
        # Add item price to total
        total += item.price
    # Return the total
    return total

# Good: Strategic commenting (comment density ~25%)
def calculate_total(items):
    """Calculate order total including all items.

    Note: Does not apply discounts or taxes.
    """
    return sum(item.price for item in items)
```

---

## Design Metrics - Coupling

Coupling metrics measure dependencies between classes/modules. High coupling reduces modularity and reusability.

### avg_cbo

**Definition**: Average Coupling Between Objects (CBO) across all classes. CBO counts the number of other classes a class depends on (efferent coupling) plus classes that depend on it (afferent coupling).

**Formula**:
```
CBO(class) = |classes_used_by_class| + |classes_using_this_class|
avg_cbo = Σ(CBO) / total_classes
```

**Ideal Range**: 0-5
**Thresholds**: Warning ≥5, High ≥10, Critical ≥15

**Why It Matters**: High coupling creates:
- **Ripple effects**: Changes cascade across classes
- **Testing difficulty**: Can't test class in isolation (need mocks)
- **Reduced reusability**: Class depends on too many others

**Action Items**:
- **If avg >5**: Review dependencies—use Dependency Inversion Principle (depend on abstractions)
- **If avg >10**: Refactor to reduce coupling—introduce interfaces/protocols
- **If avg >15**: Critical—classes are tightly tangled, needs architectural redesign

**Example**:
```python
# High CBO (~12): Directly depends on many concrete classes
class OrderProcessor:
    def __init__(self):
        self.db = PostgresDatabase()
        self.payment = StripePayment()
        self.email = SendGridEmail()
        self.sms = TwilioSMS()
        self.analytics = GoogleAnalytics()
        self.cache = RedisCache()
        # ... 6 more dependencies

# Low CBO (~3): Depends on abstractions
class OrderProcessor:
    def __init__(self, db: Database, payment: PaymentGateway, notifier: Notifier):
        self.db = db
        self.payment = payment
        self.notifier = notifier
```

**Cross-Reference**: Use with `avg_fan_out` to identify highly coupled methods.

---

### max_cbo

**Definition**: Highest CBO value found in any single class.

**Ideal Range**: 0-15
**Thresholds**: Warning ≥15, High ≥20, Critical ≥30

**Why It Matters**: A single highly coupled class can:
- Become a bottleneck (changes here affect entire system)
- Indicate "god class" anti-pattern
- Make testing nearly impossible (too many dependencies)

**Action Items**:
- **If >15**: Review class immediately—likely violating SRP
- **If >20**: Urgent refactoring—break into smaller, focused classes
- **If >30**: Emergency—class is a god object, complete redesign needed

---

### avg_fan_in

**Definition**: Average number of calls **to** methods across the codebase (incoming calls).

**Ideal Range**: 0-5
**Thresholds**: Warning ≥5, High ≥8, Critical ≥12

**Why It Matters**: High fan-in indicates:
- **Utility methods**: Widely used, potentially good (if truly reusable)
- **Bottlenecks**: Changes here impact many callers
- **High coupling**: Many classes depend on this method

**Action Items**:
- Review high fan-in methods—ensure they're stable
- Consider making high fan-in methods part of stable API
- If fan-in is high due to duplication, extract to shared utility

---

### max_fan_in

**Definition**: Maximum number of calls to any single method.

**Ideal Range**: 0-10
**Thresholds**: Warning ≥10, High ≥15, Critical ≥25

**Why It Matters**: Extremely high fan-in creates:
- **Change risk**: Modifying this method breaks many callers
- **Testing burden**: Must verify all call sites after changes
- **Architectural dependency**: Method is central to system (good if intentional)

**Action Items**:
- **If >10**: Ensure method is well-tested and documented
- **If >15**: Freeze interface—changes here are risky
- **If >25**: Critical dependency—consider versioning or facade pattern

---

### avg_fan_out

**Definition**: Average number of calls **from** methods (outgoing calls).

**Ideal Range**: 0-5
**Thresholds**: Warning ≥5, High ≥8, Critical ≥12

**Why It Matters**: High fan-out indicates:
- Method is doing too much (calling many helpers)
- Complex orchestration logic
- Potential violation of SRP

**Action Items**:
- **If avg >5**: Review high fan-out methods—consider breaking down
- **If avg >8**: Apply Facade or Command pattern to simplify
- **If avg >12**: Critical—methods are orchestrating too much

---

### max_fan_out

**Definition**: Maximum number of calls from any single method.

**Ideal Range**: 0-10
**Thresholds**: Warning ≥10, High ≥15, Critical ≥25

**Why It Matters**: Extremely high fan-out signals:
- God method (doing too many things)
- Difficult to test (many dependencies to mock)
- Violation of SRP

**Action Items**:
- **If >10**: Refactor method—extract logical groups into helpers
- **If >15**: Urgent—method is unmaintainable
- **If >25**: Critical—rewrite using strategy or chain of responsibility pattern

---

## Design Metrics - Cohesion

Cohesion metrics measure how closely related the responsibilities within a class are. High cohesion is desirable.

### avg_lcom

**Definition**: Average Lack of Cohesion of Methods (LCOM) across all classes. LCOM measures how well methods within a class work with the same instance variables.

**Formula** (Chidamber & Kemerer):
```
LCOM = |P| - |Q|, if |P| > |Q|, else 0

Where:
  P = pairs of methods with NO shared instance variables
  Q = pairs of methods with at least ONE shared instance variable

Normalized: LCOM = (|P| - |Q|) / (|P| + |Q|)  # Ranges 0-1
```

**Ideal Range**: 0-0.5 (lower is better)
**Thresholds**: Warning ≥0.5, High ≥0.75, Critical ≥1

**Why It Matters**: High LCOM indicates:
- Class has multiple unrelated responsibilities (violates SRP)
- Methods don't collaborate (class is a bag of functions)
- Should be split into multiple classes

**Action Items**:
- **If avg >0.5**: Review classes for SRP violations
- **If avg >0.75**: Extract classes—group related methods and instance variables
- **If avg >1**: Critical—classes are incoherent collections, needs redesign

**Example**:
```python
# High LCOM (~0.9): Methods don't share instance variables
class UserManager:
    def __init__(self):
        self.db = Database()
        self.email_client = EmailClient()
        self.analytics = Analytics()

    def create_user(self, name, email):
        # Uses only self.db
        self.db.insert(name, email)

    def send_welcome_email(self, email):
        # Uses only self.email_client
        self.email_client.send(email, "Welcome!")

    def track_signup(self, user_id):
        # Uses only self.analytics
        self.analytics.track(user_id, "signup")

# Low LCOM (~0.1): Methods collaborate on shared data
class User:
    def __init__(self, name, email):
        self.name = name
        self.email = email
        self.created_at = datetime.now()

    def get_display_name(self):
        # Uses self.name
        return self.name.title()

    def get_account_age_days(self):
        # Uses self.created_at
        return (datetime.now() - self.created_at).days
```

**Recommended Refactoring**: Split `UserManager` into `UserRepository`, `EmailService`, `AnalyticsService`.

---

### max_lcom

**Definition**: Highest LCOM value in any single class.

**Ideal Range**: 0-0.7
**Thresholds**: Warning ≥0.7, High ≥0.85, Critical ≥1

**Why It Matters**: A single incoherent class indicates:
- "Utility class" anti-pattern (bag of unrelated functions)
- Should be split or converted to module functions

**Action Items**:
- **If >0.7**: Review class immediately—split into cohesive units
- **If >0.85**: Urgent refactoring—class has no reason to exist
- **If >1**: Critical—rename to `*Utils` and acknowledge it's not OO, or refactor

---

## Design Metrics - Inheritance

Inheritance metrics measure class hierarchy depth and breadth.

### max_inheritance_depth

**Definition**: Maximum depth of inheritance hierarchy (number of levels from base class to deepest subclass).

**Ideal Range**: 2-4
**Thresholds**: Warning ≥6, High ≥8, Critical ≥10

**Why It Matters**: Deep hierarchies create:
- **Complexity**: Behavior spread across many levels
- **Fragility**: Base class changes affect all descendants
- **Comprehension difficulty**: Need to understand entire chain

**Action Items**:
- **If >6**: Flatten hierarchy—use composition over inheritance
- **If >8**: Critical—hierarchy is unmaintainable
- Prefer delegation and interfaces over deep inheritance

**Example**:
```
# Deep hierarchy (depth = 7) - BAD
Object → Animal → Mammal → Carnivore → Feline → BigCat → Lion

# Shallow hierarchy (depth = 2) - GOOD
Object → Animal → Lion (with traits: Carnivore, Feline, BigCat)
```

**Rule of Thumb**: Favor composition. If depth >5, consider strategy or decorator pattern.

---

### avg_children

**Definition**: Average number of immediate subclasses per class.

**Ideal Range**: 0-5
**Thresholds**: Warning ≥5, High ≥8, Critical ≥12

**Why It Matters**: Many subclasses can indicate:
- **Good**: Well-designed abstraction (e.g., Strategy pattern)
- **Bad**: Unstable base class (changes affect many children)

**Action Items**:
- Review classes with many children—ensure base class is stable
- Consider interface segregation if children don't use all base methods

---

### max_children

**Definition**: Maximum number of immediate subclasses of any class.

**Ideal Range**: 0-10
**Thresholds**: Warning ≥10, High ≥15, Critical ≥20

**Why It Matters**: Extremely broad inheritance indicates:
- Base class is central abstraction (ensure stability)
- OR: Poor abstraction (children override too much)

**Action Items**:
- **If >10**: Review base class—ensure it's truly stable
- **If >15**: Consider splitting into multiple abstractions
- **If >20**: Critical—base class is doing too much

---

## Design Metrics - API Surface

API surface metrics measure the public interface exposed by classes.

### api_surface_area_per_class

**Definition**: Average number of public methods, fields, and properties per class.

**Ideal Range**: 0-10
**Thresholds**: Warning ≥10, High ≥15, Critical ≥25

**Why It Matters**: Large API surfaces are:
- Harder to learn and use
- More difficult to maintain (every public member is a contract)
- Increase coupling (more ways to use the class incorrectly)

**Action Items**:
- **If avg >10**: Review public members—make non-essential ones private
- **If avg >15**: Apply Interface Segregation Principle—split into focused interfaces
- **If avg >25**: Critical—class is a god object

**Example**:
```typescript
// Large API surface (25+ public methods) - BAD
class UserManager {
  public createUser() {}
  public updateUser() {}
  public deleteUser() {}
  public getUserById() {}
  public getUsersByName() {}
  public activateUser() {}
  public deactivateUser() {}
  public resetPassword() {}
  public sendWelcomeEmail() {}
  public sendPasswordResetEmail() {}
  public trackUserActivity() {}
  // ... 14 more public methods
}

// Focused API surface (3-5 methods per class) - GOOD
class UserRepository {
  public create() {}
  public update() {}
  public delete() {}
  public findById() {}
}

class UserService {
  public activate() {}
  public deactivate() {}
  public resetPassword() {}
}
```

---

### total_api_surface_area

**Definition**: Total number of public methods, fields, and properties across entire codebase.

**Ideal Range**: 10-100 (depends on codebase size)
**Thresholds**: Warning ≥100, High ≥150, Critical ≥250

**Why It Matters**: Tracks API complexity growth:
- Large APIs are hard to learn
- More public members = more to test and document
- Refactoring becomes riskier (more public contracts to honor)

**Action Items**:
- Track trend over time (should grow sub-linearly with code size)
- Regularly review public APIs—demote unused ones to internal

---

## Design Metrics - Other

### avg_rfc

**Definition**: Average Response for a Class (RFC)—the number of methods that can be executed in response to a message received by an object of that class.

**Formula**:
```
RFC(class) = |methods_in_class| + |distinct_external_methods_called|
```

**Ideal Range**: 0-20
**Thresholds**: Warning ≥20, High ≥35, Critical ≥50

**Why It Matters**: High RFC indicates:
- Complex behavior (many execution paths)
- Difficult to test (many methods to mock)
- High coupling to other classes

**Action Items**:
- **If avg >20**: Review classes for complexity—simplify method interactions
- **If avg >35**: Refactor—apply Facade pattern to reduce external calls
- **If avg >50**: Critical—class is overly complex, needs redesign

**Example**:
```python
class OrderProcessor:
    # RFC = 15 (3 own methods + 12 external calls)
    def process(self):
        self.validate()  # Own method
        self.calculate_total()  # Own method
        self.finalize()  # Own method

        # External calls
        user_service.get_user()
        inventory.check_stock()
        pricing.calculate()
        tax_service.calculate_tax()
        payment.charge()
        shipping.create_label()
        notification.send_email()
        notification.send_sms()
        analytics.track_order()
        audit.log_transaction()
        cache.invalidate()
        queue.enqueue_fulfillment()
```

**Recommended**: RFC >20 suggests too many responsibilities—decompose class.

---

### max_rfc

**Definition**: Highest RFC value found in any class.

**Ideal Range**: 0-50
**Thresholds**: Warning ≥50, High ≥75, Critical ≥100

**Why It Matters**: Extremely high RFC indicates:
- God class (does everything)
- Difficult to understand and test
- Central orchestrator (may be appropriate for some patterns)

**Action Items**:
- **If >50**: Review class—likely needs decomposition
- **If >75**: Urgent refactoring—extract responsibilities
- **If >100**: Critical—class is unmanageable

---

## Halstead Complexity Metrics

Halstead metrics (1977) measure complexity based on operators and operands in code. Useful for estimating cognitive load and implementation effort.

### halstead_vocabulary

**Definition**: Number of unique operators (n1) plus unique operands (n2).

**Formula**:
```
vocabulary (n) = n1 + n2

Where:
  n1 = distinct operators (+, -, if, while, etc.)
  n2 = distinct operands (variables, constants, literals)
```

**Ideal Range**: 20-100
**Thresholds**: Warning ≥100, High ≥150, Critical ≥200

**Why It Matters**: High vocabulary indicates:
- Complex implementation (many concepts)
- Rich domain model (not necessarily bad)
- Potential for confusion (too many terms)

**Action Items**:
- Review for unnecessary complexity
- Ensure consistent naming (avoid synonyms)

---

### halstead_length

**Definition**: Total number of operator occurrences (N1) plus operand occurrences (N2).

**Formula**:
```
length (N) = N1 + N2

Where:
  N1 = total operators (including repeats)
  N2 = total operands (including repeats)
```

**Ideal Range**: 50-300
**Thresholds**: Warning ≥300, High ≥500, Critical ≥1000

**Why It Matters**: High length indicates:
- Long implementation (correlates with LOC)
- More code to read and understand

---

### halstead_volume

**Definition**: Size of the implementation in bits (information content).

**Formula**:
```
volume (V) = N × log₂(n)

Where:
  N = length (N1 + N2)
  n = vocabulary (n1 + n2)
```

**Ideal Range**: 0-1000
**Thresholds**: Warning ≥1000, High ≥5000, Critical ≥10000

**Why It Matters**: Volume represents:
- Minimum number of bits to encode program
- Cognitive load to understand implementation
- Proportional to implementation size

**Action Items**:
- High volume suggests refactoring opportunities
- Break into smaller modules

---

### halstead_difficulty

**Definition**: How difficult the code is to write or understand.

**Formula**:
```
difficulty (D) = (n1/2) × (N2/n2)

Where:
  n1 = distinct operators
  N2 = total operands
  n2 = distinct operands
```

**Ideal Range**: 0-50
**Thresholds**: Warning ≥50, High ≥75, Critical ≥100

**Why It Matters**: High difficulty indicates:
- Code is hard to write correctly
- Many operand reuses (complex logic)
- Maintenance burden

**Action Items**:
- Simplify operator usage
- Reduce operand reuse (introduce helper variables)

---

### halstead_effort

**Definition**: Estimated mental effort required to implement or maintain the code.

**Formula**:
```
effort (E) = difficulty × volume
E = D × V
```

**Ideal Range**: 0-50000
**Thresholds**: Warning ≥50000, High ≥100000, Critical ≥200000

**Why It Matters**: Effort correlates with:
- Time to implement
- Likelihood of bugs
- Maintenance cost

**Action Items**:
- High effort suggests complex implementation
- Consider alternative algorithms or architectures

**Derived Metrics**:
```
Time to program (T) = E / 18 seconds
Delivered bugs (B) = V / 3000
```

---

## Quality Metrics - Dead Code

Dead code metrics identify unused code that should be removed.

### dead_methods

**Definition**: Total number of methods that are never called anywhere in the codebase.

**Ideal Range**: 0-10
**Thresholds**: Warning ≥1, High ≥5, Critical ≥10

**Why It Matters**: Dead code creates:
- Maintenance burden (developers read/maintain unused code)
- Confusion (is this intentionally unused?)
- Security risk (unused code may have vulnerabilities)

**Action Items**:
- **If >0**: Review each method—delete if truly unused
- Check for: entry points (main, tests), reflection, plugins, external APIs
- See [Dead Code False Positives](#dead-code-false-positives-in-registry-patterns) for registry patterns

**Example**:
```python
# Dead method (never called)
def calculate_old_pricing(items):
    # This was replaced by calculate_pricing_v2
    return sum(item.price * 0.9 for item in items)

# Action: Delete or mark as deprecated
```

**⚠️ False Positives**: Registry patterns, plugin systems, and abstract methods may appear as dead code. See Special Topics.

---

### percent_dead_methods

**Definition**: Percentage of methods in the codebase that are never called.

**Formula**:
```
percent_dead_methods = (dead_methods / total_methods) × 100
```

**Ideal Range**: 0-5%
**Thresholds**: Warning ≥1%, High ≥5%, Critical ≥10%

**Why It Matters**: Normalized metric for comparison across projects:
- 5% dead code = significant waste
- 10% dead code = critical technical debt

**Action Items**:
- **If >1%**: Clean up unused methods
- **If >5%**: Systematic cleanup sprint
- **If >10%**: Critical—codebase is bloated, needs refactoring

---

## Quality Metrics - Duplication

Duplication metrics identify copy-pasted code.

### duplication_ratio

**Definition**: Percentage of code that is duplicated.

**Formula**:
```
duplication_ratio = (duplicated_lines / total_lines) × 100
```

**Ideal Range**: 0-5%
**Thresholds**: Warning ≥5%, High ≥10%, Critical ≥20%

**Why It Matters**: Code duplication creates:
- **Maintenance burden**: Bugs must be fixed in multiple places
- **Inconsistency**: Copies diverge over time
- **Bloat**: Codebase grows unnecessarily

**Action Items**:
- **If >5%**: Extract duplicated code into shared functions/classes
- **If >10%**: Systematic deduplication sprint
- **If >20%**: Critical—apply DRY principle aggressively

**Example**:
```python
# Duplicated code (appears 3 times)
if user.is_premium and user.account_age > 365:
    discount = 0.15
else:
    discount = 0.05

# Refactored: Extract to function
def get_user_discount(user):
    if user.is_premium and user.account_age > 365:
        return 0.15
    return 0.05
```

---

### duplicated_lines

**Definition**: Total number of lines that are duplicated.

**Ideal Range**: 0-50
**Thresholds**: Warning ≥50, High ≥100, Critical ≥200

**Why It Matters**: Absolute count of duplication burden.

**Action Items**:
- Use tools like `jscpd`, `pylint`, or Mercator's duplication detection
- Prioritize largest duplication blocks first (higher ROI)

---

## Quality Metrics - Readability

Readability metrics assess code clarity and naming quality.

### identifier_quality_score

**Definition**: Composite score (0-100) measuring identifier naming quality based on:
- Meaningfulness (not single letters or abbreviations)
- Length appropriateness (not too short or too long)
- Convention consistency (camelCase, snake_case, etc.)

**Ideal Range**: 70-100
**Thresholds**: Warning <60, High <50, Critical <40

**Why It Matters**: Good naming is fundamental to code readability:
- Self-documenting code (reduces comment needs)
- Faster comprehension for new developers
- Fewer bugs (clear intent reduces misunderstandings)

**Action Items**:
- **If <60**: Review naming conventions—rename cryptic identifiers
- **If <50**: Systematic renaming—establish naming guidelines
- **If <40**: Critical—code is unreadable, major refactoring needed

**Example**:
```python
# Poor naming (score ~35)
def calc(x, y, z):
    tmp = x * y
    res = tmp - z
    return res

# Good naming (score ~85)
def calculate_discounted_total(subtotal, tax_rate, discount_amount):
    total_with_tax = subtotal * tax_rate
    final_total = total_with_tax - discount_amount
    return final_total
```

---

### todo_comment_ratio

**Definition**: Percentage of comments that are TODO/FIXME/HACK markers.

**Formula**:
```
todo_comment_ratio = (todo_comments / total_comments) × 100
```

**Ideal Range**: 0-10%
**Thresholds**: Warning ≥15%, High ≥25%, Critical ≥40%

**Why It Matters**: TODO comments indicate:
- Unfinished work
- Technical debt
- Deferred decisions

**Action Items**:
- **If >15%**: Convert TODOs to tickets/issues
- **If >25%**: Prioritize completing deferred work
- **If >40%**: Critical—too much unfinished work, affects quality

**Best Practice**: TODO comments should include:
```python
# TODO(username): Brief description [JIRA-123]
# FIXME(username): Bug description, workaround explanation
```

---

### commented_code_lines

**Definition**: Total lines containing commented-out code (dead code that should be removed).

**Ideal Range**: 0
**Thresholds**: Warning ≥5, High ≥10, Critical ≥20

**Why It Matters**: Commented code is:
- Confusing (is it coming back? why commented?)
- Obsolete (version control preserves history)
- Maintenance burden (readers wonder if it's important)

**Action Items**:
- **If >0**: Delete all commented code (use git history if needed)
- Rely on version control for code history

**Example**:
```javascript
// Bad: Commented-out code
function calculateTotal(items) {
  // Old implementation
  // return items.reduce((sum, item) => sum + item.price, 0);

  // New implementation
  return items.reduce((sum, item) => sum + item.price * 1.1, 0);
}

// Good: Clean code with commit message
function calculateTotal(items) {
  // Apply 10% markup (changed in commit abc123)
  return items.reduce((sum, item) => sum + item.price * 1.1, 0);
}
```

---

## Quality Metrics - Modern Patterns (Python)

Python modern pattern metrics measure adoption of Python 3.6+ features that improve code clarity and performance.

### fstring_usage_percent

**Definition**: Percentage of string formatting using f-strings vs old-style (%, .format()).

**Formula**:
```
fstring_usage_percent = (fstring_count / total_string_formatting) × 100
```

**Ideal Range**: 80-100%
**Thresholds**: Warning <60%, High <40%, Critical <20%

**Why It Matters**: F-strings (Python 3.6+) are:
- More readable (inline expressions)
- Faster (optimized at bytecode level)
- Less error-prone (type-safe)

**Action Items**:
- **If <60%**: Migrate string formatting to f-strings in new code
- **If <40%**: Systematic migration sprint
- **If <20%**: Update team guidelines—enforce f-strings in reviews

**Example**:
```python
# Old style (0% f-string usage)
message = "User %s has %d points" % (username, points)
message = "User {} has {} points".format(username, points)

# Modern (100% f-string usage)
message = f"User {username} has {points} points"
message = f"Total: ${amount:.2f}"  # With formatting
```

---

### async_functions

**Definition**: Count of async/await functions (Python 3.5+).

**Ideal Range**: 0+ (informational, not a threshold metric)

**Why It Matters**: Async functions enable:
- Concurrent I/O operations (improves performance)
- Modern web frameworks (FastAPI, aiohttp)
- Scalability for I/O-bound workloads

**Action Items**:
- Use async for I/O-bound operations (network, database, file I/O)
- Avoid async for CPU-bound work (use multiprocessing instead)

---

### dataclass_usage

**Definition**: Count of `@dataclass` decorators (Python 3.7+).

**Ideal Range**: 0+ (informational)

**Why It Matters**: Dataclasses reduce boilerplate:
- Auto-generate `__init__`, `__repr__`, `__eq__`
- Type hints integrated
- Immutability option (`frozen=True`)

**Action Items**:
- Use dataclasses for data containers (replace manual `__init__`)
- Prefer dataclasses over plain dicts for structured data

**Example**:
```python
# Without dataclass (15 lines)
class User:
    def __init__(self, name, email, age):
        self.name = name
        self.email = email
        self.age = age

    def __repr__(self):
        return f"User(name={self.name}, email={self.email}, age={self.age})"

    def __eq__(self, other):
        return (self.name == other.name and
                self.email == other.email and
                self.age == other.age)

# With dataclass (4 lines)
from dataclasses import dataclass

@dataclass
class User:
    name: str
    email: str
    age: int
```

---

### pattern_matching

**Definition**: Count of `match/case` statements (Python 3.10+).

**Ideal Range**: 0+ (informational)

**Why It Matters**: Pattern matching enables:
- Structural pattern matching (clearer than if/elif chains)
- Type-safe destructuring
- More expressive code

**Action Items**:
- Use match/case for complex conditionals with structured data
- Prefer match over long if/elif chains

**Example**:
```python
# Old style (if/elif chain)
if isinstance(shape, Circle):
    area = 3.14 * shape.radius ** 2
elif isinstance(shape, Rectangle):
    area = shape.width * shape.height
elif isinstance(shape, Triangle):
    area = 0.5 * shape.base * shape.height

# Modern (pattern matching)
match shape:
    case Circle(radius=r):
        area = 3.14 * r ** 2
    case Rectangle(width=w, height=h):
        area = w * h
    case Triangle(base=b, height=h):
        area = 0.5 * b * h
```

---

### walrus_operator

**Definition**: Count of walrus operator (`:=`) usage (Python 3.8+).

**Ideal Range**: 0+ (informational)

**Why It Matters**: Walrus operator enables:
- Assignment in expressions (reduces code duplication)
- More concise code

**Action Items**:
- Use walrus operator to avoid repeated computation
- Don't overuse (can reduce readability)

**Example**:
```python
# Without walrus
result = expensive_computation()
if result > 0:
    print(f"Result: {result}")

# With walrus (avoid recomputation)
if (result := expensive_computation()) > 0:
    print(f"Result: {result}")
```

---

### context_managers

**Definition**: Count of `with` statements.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Context managers ensure:
- Proper resource cleanup (files, locks, connections)
- Exception safety (cleanup even if error occurs)
- More readable than try/finally

**Action Items**:
- Use `with` for all resource management (files, locks, connections)
- Create custom context managers for common patterns

---

### total_comprehensions

**Definition**: Total count of list/dict/set comprehensions and generator expressions.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Comprehensions are:
- More Pythonic (idiomatic)
- Faster than loops (optimized)
- More concise

**Action Items**:
- Prefer comprehensions over loops for simple transformations
- Avoid nested comprehensions (hard to read)

---

## Quality Metrics - Modern Patterns (JavaScript/TypeScript)

JavaScript/TypeScript modern pattern metrics measure adoption of ES6+ features.

### arrow_function_usage

**Definition**: Count of arrow function expressions (`=>`).

**Ideal Range**: 0+ (informational)

**Why It Matters**: Arrow functions are:
- More concise syntax
- Lexical `this` binding (fewer bugs)
- Ideal for callbacks and functional programming

---

### const_let_ratio

**Definition**: Percentage of variable declarations using `const`/`let` vs `var`.

**Formula**:
```
const_let_ratio = (const_count + let_count) / (const_count + let_count + var_count) × 100
```

**Ideal Range**: 80-100%
**Thresholds**: Warning <75%, High <60%, Critical <40%

**Why It Matters**: `const`/`let` (ES6+) provide:
- Block scoping (fewer bugs)
- Immutability (`const`)
- More predictable behavior

**Action Items**:
- **If <75%**: Migrate `var` to `const`/`let`
- **If <60%**: Systematic migration
- **If <40%**: Critical—update coding standards

---

### async_await_usage

**Definition**: Count of async functions and await expressions.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Async/await improves:
- Readability vs promise chains
- Error handling (try/catch)
- Modern async patterns

---

### destructuring_usage

**Definition**: Count of object and array destructuring patterns.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Destructuring enables:
- Concise variable extraction
- Clearer intent
- Fewer intermediate variables

**Example**:
```javascript
// Without destructuring
const name = user.name;
const email = user.email;
const [first, second] = items[0], items[1];

// With destructuring
const {name, email} = user;
const [first, second] = items;
```

---

### optional_chaining

**Definition**: Count of optional chaining (`?.`) operator usage.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Optional chaining prevents:
- Null/undefined errors
- Verbose null checks
- Clearer safe navigation

**Example**:
```javascript
// Without optional chaining
const city = user && user.address && user.address.city;

// With optional chaining
const city = user?.address?.city;
```

---

### spread_operator

**Definition**: Count of spread operator (`...`) usage.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Spread operator enables:
- Immutable updates
- Array/object merging
- Cleaner function calls

---

## Quality Metrics - Modern Patterns (Ruby)

Ruby modern pattern metrics measure adoption of Ruby 2.3+ features.

### safe_navigation

**Definition**: Count of safe navigation (`&.`) operator usage (Ruby 2.3+).

**Ideal Range**: 0+ (informational)

**Why It Matters**: Safe navigation prevents:
- Nil errors
- Verbose nil checks

**Example**:
```ruby
# Without safe navigation
city = user && user.address && user.address.city

# With safe navigation
city = user&.address&.city
```

---

### symbol_to_proc

**Definition**: Count of symbol-to-proc (`&:`) usage.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Symbol-to-proc is:
- More concise
- Idiomatic Ruby
- Faster

**Example**:
```ruby
# Without symbol-to-proc
users.map { |u| u.name }

# With symbol-to-proc
users.map(&:name)
```

---

### keyword_args

**Definition**: Count of keyword argument parameters.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Keyword arguments improve:
- Readability at call sites
- API stability (position-independent)
- Self-documenting code

---

### endless_methods

**Definition**: Count of endless method definitions (Ruby 3.0+).

**Ideal Range**: 0+ (informational)

**Why It Matters**: Endless methods reduce boilerplate for simple methods.

**Example**:
```ruby
# Traditional
def full_name
  "#{first_name} #{last_name}"
end

# Endless (Ruby 3.0+)
def full_name = "#{first_name} #{last_name}"
```

---

## Quality Metrics - Modernization Score

### modernization_score

**Definition**: Weighted score (0-100) measuring adoption of modern language features across Python, JavaScript/TypeScript, and Ruby.

**Formula** (language-specific):
```
Python:
  score = weighted_sum(
    fstring_usage_percent,
    async_functions / total_functions,
    dataclass_usage / total_classes,
    pattern_matching / decision_points,
    walrus_operator / expressions,
    context_managers / resource_ops,
    comprehensions / loops
  )

JavaScript/TypeScript:
  score = weighted_sum(
    const_let_ratio,
    arrow_function_usage / total_functions,
    async_await_usage / async_ops,
    destructuring_usage / assignments,
    optional_chaining / null_checks,
    spread_operator / array_ops
  )

Ruby:
  score = weighted_sum(
    safe_navigation / nil_checks,
    symbol_to_proc / blocks,
    keyword_args / function_params,
    endless_methods / simple_methods
  )
```

**Ideal Range**: 70-100
**Thresholds**: Warning <60, High <50, Critical <40

**Why It Matters**: Modern features improve:
- **Readability**: More expressive syntax
- **Performance**: Optimized implementations
- **Maintainability**: Fewer bugs, clearer intent
- **Team skill**: Keeps codebase up-to-date with best practices

**Action Items**:
- **If <60**: Gradual migration—update modified code to modern patterns
- **If <50**: Systematic modernization sprint
- **If <40**: Critical—codebase is using outdated patterns, training needed

**Example Modernization Path** (Python):
```
Current score: 45
- fstring_usage: 30% → Target: 80% (+20 points)
- async_functions: 5% → Target: 20% (+10 points)
- dataclass_usage: 10% → Target: 40% (+15 points)

Result: Score increases to 90
```

---

## Quality Metrics - Dependencies

Dependency metrics track external package usage and health.

### total_dependencies

**Definition**: Total number of package dependencies across all ecosystems (Python, JavaScript, Ruby).

**Ideal Range**: 0-100
**Thresholds**: Warning ≥200, High ≥300, Critical ≥500

**Why It Matters**: Dependencies create:
- **Attack surface**: More packages = more vulnerability exposure
- **Maintenance burden**: Updates, breaking changes
- **Build complexity**: Longer install times, version conflicts

**Action Items**:
- **If >200**: Audit dependencies—remove unused ones
- **If >300**: Consider consolidating (find multi-purpose libraries)
- **If >500**: Critical—dependency bloat, major cleanup needed

---

### outdated_dependencies

**Definition**: Count of dependencies behind their latest available version.

**Ideal Range**: 0
**Thresholds**: Warning ≥5, High ≥10, Critical ≥20

**Why It Matters**: Outdated dependencies miss:
- Security patches
- Bug fixes
- Performance improvements

**Action Items**:
- **If >0**: Update dependencies regularly (use Dependabot, Renovate)
- **If >5**: Systematic update sprint
- **If >10**: Critical—technical debt is accumulating

---

### vulnerable_dependencies

**Definition**: Count of dependencies with known security vulnerabilities (CVEs).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥3, Critical ≥5

**Why It Matters**: Vulnerable dependencies create:
- Security risks (exploitable vulnerabilities)
- Compliance issues (audit failures)
- Reputation damage (data breaches)

**Action Items**:
- **If >0**: Update or replace vulnerable dependencies **immediately**
- Use security scanning tools (Snyk, npm audit, safety)
- **Never deploy** with critical vulnerabilities

---

### critical_vulnerabilities

**Definition**: Count of critical severity vulnerabilities (CVSS 9.0-10.0).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥2, Critical ≥3

**Why It Matters**: Critical vulnerabilities enable:
- Remote code execution
- Data exfiltration
- System compromise

**Action Items**:
- **If >0**: **Stop deployment**—fix immediately
- Apply patches or replace dependency
- Implement compensating controls if no patch available

---

### high_vulnerabilities

**Definition**: Count of high severity vulnerabilities (CVSS 7.0-8.9).

**Ideal Range**: 0
**Thresholds**: Warning ≥2, High ≥5, Critical ≥10

**Why It Matters**: High vulnerabilities are serious security issues.

**Action Items**:
- **If >0**: Fix before next release
- Prioritize based on exploitability and exposure

---

### medium_vulnerabilities

**Definition**: Count of medium severity vulnerabilities (CVSS 4.0-6.9).

**Ideal Range**: 0-5
**Thresholds**: Warning ≥10, High ≥20, Critical ≥40

**Why It Matters**: Medium vulnerabilities should be addressed but aren't emergencies.

**Action Items**:
- Fix in upcoming sprints
- Track in backlog

---

### low_vulnerabilities

**Definition**: Count of low severity vulnerabilities (CVSS 0.1-3.9).

**Ideal Range**: 0-10
**Thresholds**: Warning ≥20, High ≥40, Critical ≥80

**Why It Matters**: Low vulnerabilities are informational but should be tracked.

**Action Items**:
- Fix as part of regular maintenance
- May accept risk if mitigation is complex

---

### dependency_health_score

**Definition**: Composite score (0-100) based on vulnerabilities and outdated packages.

**Formula**:
```
score = 100
  - (critical_vulns × 20)
  - (high_vulns × 10)
  - (medium_vulns × 5)
  - (low_vulns × 2)
  - (outdated_deps × 1)
```

**Ideal Range**: 80-100
**Thresholds**: Warning <70, High <50, Critical <30

**Why It Matters**: Single metric for dependency health.

**Action Items**:
- **If <70**: Update dependencies and patch vulnerabilities
- **If <50**: Systematic dependency management sprint
- **If <30**: Critical—dependencies are severely unhealthy

---

### python_dependencies / javascript_dependencies / ruby_dependencies

**Definition**: Count of dependencies per ecosystem.

**Ideal Range**: 0+ (informational)

**Why It Matters**: Track ecosystem-specific dependency counts.

---

## Quality Metrics - Secrets Detection

Secrets metrics identify hardcoded credentials and sensitive data.

### total_secrets_found

**Definition**: Total count of hardcoded secrets detected (API keys, passwords, tokens, private keys).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥3, Critical ≥5

**Why It Matters**: Hardcoded secrets create:
- **Security breaches**: Credentials exposed in source control
- **Compliance violations**: PCI-DSS, SOC 2 failures
- **Credential rotation complexity**: Can't rotate without code changes

**Action Items**:
- **If >0**: **Remove immediately**—rotate exposed credentials
- Use environment variables, secret managers (AWS Secrets Manager, HashiCorp Vault)
- **Never commit** secrets to version control

**Example**:
```python
# Bad: Hardcoded secret
API_KEY = "sk_live_abc123xyz789"

# Good: Environment variable
API_KEY = os.environ.get("STRIPE_API_KEY")
```

---

### critical_secrets

**Definition**: Count of critical secrets (AWS keys, private keys, production credentials).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥2, Critical ≥3

**Why It Matters**: Critical secrets enable:
- Cloud account compromise
- Data breaches
- Financial loss

**Action Items**:
- **If >0**: **Emergency action**—revoke and rotate immediately
- Assume credentials are compromised
- Audit access logs for unauthorized usage

---

### high_confidence_secrets

**Definition**: Secrets detected with >70% confidence (likely true positives, not false alarms).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥3, Critical ≥5

**Why It Matters**: High confidence detections should be treated as real.

**Action Items**:
- **If >0**: Investigate and remediate immediately
- Don't dismiss as false positives without verification

---

### avg_secret_entropy

**Definition**: Average Shannon entropy of detected secrets (measures randomness).

**Formula**:
```
entropy = -Σ(p(x) × log₂(p(x)))

Where p(x) = probability of character x in string
```

**Ideal Range**: 0-4.0 (lower is better—less random = less likely a real secret)
**Thresholds**: Warning ≥4.5, High ≥5.0, Critical ≥5.5

**Why It Matters**: High entropy indicates:
- Truly random values (likely cryptographic material)
- Real secrets vs placeholder text

**Example**:
```
Low entropy (~2.5): "password123" (not a strong secret)
High entropy (~5.2): "aK9#mP2$vL8@xQ4&" (likely real credential)
```

---

### high_entropy_secrets

**Definition**: Count of secrets with entropy >4.0 (likely cryptographic material).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥3, Critical ≥5

**Why It Matters**: High entropy secrets are almost certainly real credentials.

**Action Items**:
- **If >0**: Treat as confirmed secrets—rotate immediately

---

## Quality Metrics - Test Quality

Test quality metrics assess test effectiveness and anti-patterns.

### test_count

**Definition**: Total number of test functions in test files.

**Ideal Range**: 0+ (informational, higher is better)

**Why It Matters**: More tests generally mean:
- Better code coverage
- More confidence in refactoring
- Lower defect rates

**Action Items**:
- Aim for 1-3 tests per production method
- Track test count growth relative to code growth

---

### avg_assertions_per_test

**Definition**: Average number of assertions per test function.

**Ideal Range**: 2-5
**Thresholds**: Warning <1 or >7, High 0 or >10, Critical 0 or >15

**Why It Matters**: Balance is key:
- **Too few (<2)**: Test doesn't verify enough behavior
- **Too many (>5)**: Test is doing too much, should be split

**Action Items**:
- **If avg <2**: Tests may be ineffective—add assertions
- **If avg >5**: Split large tests into focused ones
- Ideal: 2-3 assertions per test (verify one behavior)

**Example**:
```python
# Too few assertions (1) - incomplete test
def test_create_user():
    user = create_user("Alice", "alice@example.com")
    assert user is not None  # Only checks creation, not correctness

# Good assertions (3) - verifies behavior
def test_create_user():
    user = create_user("Alice", "alice@example.com")
    assert user.name == "Alice"
    assert user.email == "alice@example.com"
    assert user.created_at is not None

# Too many assertions (8) - should split
def test_user_workflow():
    user = create_user("Alice", "alice@example.com")
    assert user.name == "Alice"
    assert user.email == "alice@example.com"
    order = create_order(user)
    assert order.user == user
    assert order.total == 0
    order.add_item(item)
    assert order.total == 10
    assert len(order.items) == 1
    # Split into: test_create_user, test_create_order, test_add_item
```

---

### tests_without_assertions

**Definition**: Count of tests with no assertions (ineffective tests).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥3, Critical ≥5

**Why It Matters**: Tests without assertions don't verify anything:
- Give false confidence (tests pass but don't check correctness)
- Waste execution time
- May only test that code doesn't crash

**Action Items**:
- **If >0**: Add assertions or delete test
- Every test must verify expected behavior

---

### tests_with_excessive_assertions

**Definition**: Count of tests with >5 assertions.

**Ideal Range**: 0
**Thresholds**: Warning ≥2, High ≥5, Critical ≥10

**Why It Matters**: Tests with many assertions:
- Test multiple behaviors (violate Single Responsibility)
- Harder to diagnose failures (which assertion failed and why?)
- Should be split into multiple focused tests

**Action Items**:
- **If >0**: Refactor into multiple smaller tests
- Each test should verify one behavior

---

### test_empty_catch

**Definition**: Count of tests with empty exception handlers (swallowing errors).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥3, Critical ≥5

**Why It Matters**: Empty catch blocks hide failures:
- Test passes even when exceptions occur
- Masks bugs in production code
- Creates false confidence

**Action Items**:
- **If >0**: Fix immediately—either handle exception properly or let it propagate
- Use `pytest.raises()` or similar to verify expected exceptions

**Example**:
```python
# Bad: Swallows exceptions
def test_invalid_input():
    try:
        process_data(invalid_input)
    except Exception:
        pass  # Test passes even if exception occurs

# Good: Verifies expected exception
def test_invalid_input():
    with pytest.raises(ValueError):
        process_data(invalid_input)
```

---

### test_sleep_statements

**Definition**: Count of tests using sleep/wait statements.

**Ideal Range**: 0
**Thresholds**: Warning ≥2, High ≥5, Critical ≥10

**Why It Matters**: Sleep in tests creates:
- **Slow test suites**: Each sleep adds seconds
- **Flaky tests**: Race conditions (sleep may be too short/long)
- **Maintenance burden**: Timeouts need tuning

**Action Items**:
- **If >0**: Replace sleep with mocks/stubs or event-driven waits
- Use frameworks: `pytest-timeout`, `unittest.mock`
- For integration tests: use polling with timeout

**Example**:
```python
# Bad: Sleep creates flaky test
def test_async_operation():
    start_operation()
    time.sleep(2)  # Hope 2 seconds is enough
    assert operation_complete()

# Good: Mock or event-driven wait
def test_async_operation(mocker):
    mock_operation = mocker.patch('module.operation')
    start_operation()
    mock_operation.assert_called_once()

# For integration tests: Polling
def test_async_operation():
    start_operation()
    for _ in range(10):  # Poll for up to 10 seconds
        if operation_complete():
            break
        time.sleep(1)
    assert operation_complete()
```

---

### test_conditional_logic

**Definition**: Count of tests with conditional logic (if/else statements).

**Ideal Range**: 0
**Thresholds**: Warning ≥2, High ≥5, Critical ≥10

**Why It Matters**: Conditionals in tests reduce determinism:
- Test behavior varies by execution path
- Harder to understand what's being tested
- May indicate test is too complex

**Action Items**:
- **If >0**: Split into separate tests (one per condition)
- Use parameterized tests for similar scenarios

**Example**:
```python
# Bad: Conditional in test
def test_discount(user_type):
    discount = calculate_discount(user_type)
    if user_type == "premium":
        assert discount == 0.15
    else:
        assert discount == 0.05

# Good: Separate tests
def test_premium_discount():
    assert calculate_discount("premium") == 0.15

def test_standard_discount():
    assert calculate_discount("standard") == 0.05

# Or use parameterization
@pytest.mark.parametrize("user_type,expected", [
    ("premium", 0.15),
    ("standard", 0.05),
])
def test_discount(user_type, expected):
    assert calculate_discount(user_type) == expected
```

---

## Quality Metrics - SQALE Technical Debt

SQALE (Software Quality Assessment based on Lifecycle Expectations) metrics quantify technical debt in time and cost.

### sqale_debt_minutes

**Definition**: Total technical debt measured in remediation minutes (time to fix all quality issues).

**Ideal Range**: 0-60 minutes
**Thresholds**: Warning ≥120, High ≥300, Critical ≥600

**Why It Matters**: SQALE debt represents:
- **Remediation cost**: Time to bring code to quality standards
- **Technical debt**: Accumulated shortcuts and quality issues
- **Prioritization tool**: Compare debt across modules

**Action Items**:
- **If >120**: Allocate remediation time in sprints (20% of capacity)
- **If >300**: Systematic debt reduction program
- **If >600**: Critical—debt is out of control, needs dedicated effort

**Example Debt Calculation**:
```
File: order_processor.py
Issues:
- 5 methods with complexity >15: 5 × 30 min = 150 min
- 10 missing docstrings: 10 × 5 min = 50 min
- 3 duplicated blocks: 3 × 20 min = 60 min
- 2 security issues: 2 × 60 min = 120 min

Total SQALE debt: 380 minutes (~6 hours)
```

---

### sqale_debt_ratio

**Definition**: Technical debt as percentage of development cost.

**Formula**:
```
sqale_debt_ratio = (remediation_cost / development_cost) × 100

SQALE Rating:
  A: ≤5% (excellent)
  B: 6-10% (good)
  C: 11-20% (moderate)
  D: 21-50% (poor)
  E: >50% (very poor)
```

**Ideal Range**: 0-5%
**Thresholds**: Warning ≥10%, High ≥20%, Critical ≥50%

**Why It Matters**: SQALE ratio indicates:
- **Debt sustainability**: <5% is manageable, >20% is problematic
- **Code quality trend**: Ratio should decrease over time
- **Investment needed**: High ratio means more time fixing than building

**Action Items**:
- **If >10%**: Increase refactoring time allocation
- **If >20%**: Code quality crisis—implement strict quality gates
- **If >50%**: Emergency—stop feature development, focus on debt reduction

**Example**:
```
Development cost: 2000 minutes (5 weeks at 8 hours/day)
SQALE debt: 300 minutes
SQALE ratio: 300/2000 = 15% (Rating: C - Moderate)

Action: Allocate 25% of sprint capacity to debt reduction
Goal: Reduce ratio to <10% in 2 sprints
```

---

## Quality Metrics - Behavioral/Git Metrics

Behavioral metrics analyze code evolution patterns using git history.

### file_churn_6months

**Definition**: Number of commits to a file in the last 6 months.

**Ideal Range**: 0-20
**Thresholds**: Warning ≥30, High ≥50, Critical ≥100

**Why It Matters**: High churn indicates:
- **Unstable requirements**: Frequent changes
- **Bug-prone code**: Areas with defects requiring fixes
- **Active development**: New features being added

**Action Items**:
- **If >30**: Review file—may need refactoring for stability
- **If >50**: Investigate root cause (bugs, changing requirements, poor design)
- **If >100**: Critical—file is a hotspot, needs immediate attention

**Cross-Reference**: Use with `hotspot_score` to identify high-complexity, high-churn files.

---

### contributor_count

**Definition**: Number of unique contributors who modified the file.

**Ideal Range**: 2-5
**Thresholds**: Warning ≤1 or ≥15, High 0 or ≥20

**Why It Matters**: Contributor count signals:
- **Low (<2)**: Knowledge silo (bus factor = 1)
- **Medium (2-5)**: Healthy knowledge distribution
- **High (>15)**: Complex/critical code OR lack of ownership

**Action Items**:
- **If ≤1**: Cross-train team members (document, pair program)
- **If ≥15**: Consider establishing code ownership or reviewing for complexity

---

### file_age_days

**Definition**: File age in days since first commit.

**Ideal Range**: 0-1825 (0-5 years)
**Thresholds**: Warning ≥3650 (10 years), High ≥5475 (15 years), Critical ≥7300 (20 years)

**Why It Matters**: Very old files may be:
- **Stable legacy code**: Well-tested, rarely changed (good)
- **Forgotten technical debt**: Outdated patterns, needs modernization (bad)

**Action Items**:
- Review old files for modernization opportunities
- Don't change just because it's old—assess actual quality

---

### commits_last_30days

**Definition**: Number of commits to file in last 30 days.

**Ideal Range**: 0-5
**Thresholds**: Warning ≥10, High ≥15, Critical ≥25

**Why It Matters**: High recent activity indicates:
- Active development area
- Possible bug fixes (instability)
- Increased review attention needed

**Action Items**:
- **If >10**: Monitor for quality degradation
- **If >15**: Ensure adequate test coverage
- **If >25**: Critical—investigate why so many changes

---

### hotspot_score

**Definition**: Composite score (0-100) combining complexity and churn.

**Formula**:
```
hotspot_score = (normalized_complexity × normalized_churn) × 100

Where:
  normalized_complexity = complexity / max_complexity_in_codebase
  normalized_churn = churn / max_churn_in_codebase
```

**Ideal Range**: 0-30
**Thresholds**: Warning ≥50, High ≥70, Critical ≥85

**Why It Matters**: Hotspots are files that are:
- Complex (hard to change safely)
- Frequently changed (high churn)
- **High risk**: Most likely to contain bugs

**Action Items**:
- **If >50**: Priority refactoring candidate—reduce complexity
- **If >70**: Urgent—file is a major risk area
- **If >85**: Critical hotspot—allocate dedicated refactoring time

**Example**:
```
File: payment_processor.py
Complexity: 85 (max in codebase: 100) → normalized: 0.85
Churn: 45 commits (max: 50) → normalized: 0.90
Hotspot score: 0.85 × 0.90 × 100 = 76.5 (High severity)

Action: Refactor to reduce complexity, stabilize requirements
```

**Research**: Adam Tornhill's work on code complexity + change frequency as bug predictor.

---

### temporal_coupling_pairs

**Definition**: Count of file pairs that change together frequently (>10 co-changes in 6 months).

**Ideal Range**: 0-5
**Thresholds**: Warning ≥10, High ≥20, Critical ≥50

**Why It Matters**: Temporal coupling indicates:
- **Hidden dependencies**: Files should be in same module
- **Cross-cutting concerns**: Logging, validation logic scattered
- **Architectural issues**: Module boundaries not well-defined

**Action Items**:
- **If >10**: Review frequently co-changing file pairs
- **If >20**: Refactor to make dependencies explicit (extract shared module)
- **If >50**: Critical—architecture needs redesign

**Example**:
```
Temporal coupling detected:
- user_service.py ↔ email_service.py (15 co-changes)
- order_processor.py ↔ inventory.py (12 co-changes)

Action: Extract UserNotificationService (combines user + email logic)
```

---

### code_churn

**Definition**: Percentage of code that has changed recently.

**Ideal Range**: 0-10%
**Thresholds**: Warning ≥10%, High ≥20%, Critical ≥40%

**Why It Matters**: High churn indicates:
- Active development (good if adding features)
- Instability (bad if fixing bugs)

---

### lines_added

**Definition**: Total lines added in a time period.

**Ideal Range**: 0-200 per sprint
**Thresholds**: Warning ≥200, High ≥500, Critical ≥1000

**Why It Matters**: Tracks development velocity and code growth.

---

## Quality Metrics - Security (SAST)

SAST (Static Application Security Testing) metrics identify security vulnerabilities in code.

### total_security_findings

**Definition**: Total number of security vulnerabilities detected by SAST tools (Bandit for Python, ESLint Security for JavaScript/TypeScript).

**Ideal Range**: 0
**Thresholds**: Warning ≥5, High ≥10, Critical ≥20

**Why It Matters**: Security findings include:
- SQL injection
- Command injection
- Code injection
- Hardcoded credentials
- Weak cryptography
- OWASP Top 10 vulnerabilities

**Action Items**:
- **If >0**: Triage and remediate based on severity
- **If >5**: Implement security code review process
- **If >10**: Critical—security posture is weak

---

### critical_findings

**Definition**: Count of critical security findings (SQL injection, RCE, private keys).

**Ideal Range**: 0
**Thresholds**: Warning ≥1, High ≥2, Critical ≥3

**Why It Matters**: Critical findings enable:
- Remote code execution
- Data breaches
- System compromise

**Action Items**:
- **If >0**: **Stop deployment**—fix immediately before release
- Treat as P0 bugs

---

### high_severity_findings

**Definition**: Count of high severity security findings.

**Ideal Range**: 0
**Thresholds**: Warning ≥3, High ≥5, Critical ≥10

**Why It Matters**: High severity findings are serious security issues.

**Action Items**:
- **If >0**: Fix before next release
- Prioritize based on exploitability

---

### medium_severity_findings

**Definition**: Count of medium severity security findings.

**Ideal Range**: 0-5
**Thresholds**: Warning ≥10, High ≥20, Critical ≥40

**Why It Matters**: Medium findings should be addressed but aren't emergencies.

**Action Items**:
- Fix in upcoming sprints
- Track in security backlog

---

### low_severity_findings

**Definition**: Count of low severity security findings.

**Ideal Range**: 0-10
**Thresholds**: Warning ≥20, High ≥40, Critical ≥80

**Why It Matters**: Low findings are informational.

**Action Items**:
- Fix as part of regular maintenance
- May accept risk if mitigation is complex

---

### high_confidence_findings

**Definition**: Count of high confidence findings (low false positive rate).

**Ideal Range**: 0
**Thresholds**: Warning ≥3, High ≥5, Critical ≥10

**Why It Matters**: High confidence findings are almost certainly real issues.

**Action Items**:
- **If >0**: Prioritize for remediation (not false positives)

---

### security_score

**Definition**: Composite security score (0-100) based on SAST findings.

**Formula**:
```
score = 100
  - (critical_findings × 20)
  - (high_findings × 10)
  - (medium_findings × 5)
  - (low_findings × 2)
```

**Ideal Range**: 80-100
**Thresholds**: Warning <70, High <50, Critical <30

**Why It Matters**: Single metric for security posture.

**Action Items**:
- **If <70**: Implement security remediation plan
- **If <50**: Critical—security review required before deployment
- **If <30**: Emergency—codebase has severe security issues

---

## Special Topics

### Maintainability Index for Modern Python

**Historical Context**: The Maintainability Index was developed in 1992 for C and Pascal. The formula penalizes:
- Large Halstead vocabulary (number of unique operators/operands)
- High cyclomatic complexity
- Many lines of code

**Why Python Scores Lower**: Modern Python code naturally has higher Halstead vocabulary due to:
1. **Type hints**: `Optional[Union[str, int]]` adds many unique symbols
2. **Descriptive names**: `calculate_maintainability_index` vs `calc_mi` (more operands)
3. **Rich standard library**: Extensive imports increase vocabulary
4. **Modern best practices**: Comprehensive docstrings add to length

**Example**:
```python
# Well-written modern Python (MI ~30)
def calculate_order_total(
    items: List[OrderItem],
    discount: Optional[Decimal],
    tax_rate: Decimal
) -> Decimal:
    """Calculate total with tax and optional discount.

    Args:
        items: List of order items
        discount: Optional discount amount
        tax_rate: Tax rate as decimal (0.08 = 8%)

    Returns:
        Total amount including tax and discount
    """
    subtotal = sum(item.price * item.quantity for item in items)
    if discount:
        subtotal -= discount
    return subtotal * (1 + tax_rate)

# Same logic, 1992-style C (MI ~55)
float calc_total(Item* items, int n, float disc, float tax) {
    float sub = 0;
    int i;
    for(i=0; i<n; i++)
        sub += items[i].p * items[i].q;
    if(disc > 0)
        sub -= disc;
    return sub * (1 + tax);
}
```

The Python version has:
- Higher vocabulary (type hints, descriptive names)
- Lower actual complexity (comprehension vs loop)
- Better maintainability (self-documenting)
- **Lower MI score** (due to formula bias)

**Adjusted Thresholds for Python**:
- **Critical**: <15 (truly problematic)
- **High**: 15-25 (needs attention)
- **Warning**: 25-35 (room for improvement)
- **Good**: 35-100 (healthy modern Python)

**How to Use MI Effectively**:
- ✅ Track trends (improving/degrading over time)
- ✅ Compare within same codebase
- ✅ Use alongside other metrics (complexity, length)
- ❌ Don't compare to 1992 thresholds
- ❌ Don't use as sole quality indicator
- ❌ Don't compare Python to C/C++ projects

**Better Alternatives for Python**:
1. **Cyclomatic Complexity**: More actionable
2. **Cognitive Complexity**: Better human comprehension predictor
3. **Method Length**: Easier to interpret
4. **Comment Density**: Clear quality signal

---

### Dead Code False Positives in Registry Patterns

**The Problem**: Mercator may report "dead code" warnings for methods that are actually used in registry patterns.

**Why Registry Methods Appear Unused**:

1. **Module-level initialization**: Methods called at import time
   ```python
   # registry.py
   AnalyzerRegistry.register("python", PythonAnalyzer)  # Called at module load
   ```

2. **Dynamic dictionary lookups**: Methods accessed via runtime dictionary access
   ```python
   analyzer = AnalyzerRegistry.get_analyzer(language)  # Dynamic lookup
   ```

3. **Test-only usage**: Methods primarily used in test fixtures
   ```python
   AnalyzerRegistry.clear()  # Only called in tests
   ```

4. **Property decorators**: `@property` methods accessed as attributes, not method calls
   ```python
   analyzer.ast  # Looks like attribute access, actually calls method
   ```

5. **Abstract methods**: Defined in base class, implemented in subclasses
   ```python
   class BaseAnalyzer(ABC):
       @abstractmethod
       def extract_classes(self):  # Flagged as unused, but subclasses implement
           pass
   ```

**When to Ignore Dead Code Warnings**:
- Registry/plugin system methods (`.register()`, `.get()`, `.clear()`)
- Abstract method definitions (implementation is called)
- Public API methods (external consumers may use)
- Property getters/setters
- Test utility methods

**How to Verify True Usage**:
```bash
# Search for method usage across codebase
grep -r "method_name" code_analysis/ tests/

# Check module-level initialization
grep -r "register(" code_analysis/
```

**Example False Positive**:
```python
# registry.py
class AnalyzerRegistry:
    @classmethod
    def register(cls, name, analyzer):  # Flagged as dead
        cls._analyzers[name] = analyzer

# Module-level usage (not detected by static analysis)
AnalyzerRegistry.register("python", PythonAnalyzer)
```

**Recommendation**: Review all dead code warnings, but **don't blindly delete**. Verify with text search and understand the codebase's plugin architecture.

---

### Composite Metrics: How Scores Are Calculated

Mercator calculates several composite scores that combine multiple metrics:

#### Modernization Score

**Formula** (Python example):
```python
weights = {
    'fstring_usage_percent': 0.25,
    'async_functions_ratio': 0.15,
    'dataclass_usage_ratio': 0.15,
    'pattern_matching_ratio': 0.10,
    'walrus_operator_ratio': 0.05,
    'context_managers_ratio': 0.15,
    'comprehensions_ratio': 0.15
}

score = sum(metric_value × weight for metric, weight in weights.items())
```

**Interpretation**:
- 90-100: Excellent modern Python usage
- 70-89: Good adoption of modern features
- 50-69: Moderate, room for improvement
- <50: Outdated patterns, needs modernization

#### Dependency Health Score

**Formula**:
```python
score = 100
  - (critical_vulnerabilities × 20)
  - (high_vulnerabilities × 10)
  - (medium_vulnerabilities × 5)
  - (low_vulnerabilities × 2)
  - (outdated_dependencies × 1)

score = max(0, score)  # Floor at 0
```

**Interpretation**:
- 90-100: Excellent dependency health
- 80-89: Good, minor updates needed
- 70-79: Moderate, address vulnerabilities
- <70: Poor, immediate action required

#### Security Score

**Formula**:
```python
score = 100
  - (critical_findings × 20)
  - (high_findings × 10)
  - (medium_findings × 5)
  - (low_findings × 2)

score = max(0, score)  # Floor at 0
```

**Interpretation**:
- 95-100: Excellent security posture
- 80-94: Good, minor issues
- 60-79: Moderate, needs attention
- <60: Poor, security risk

---

## Configuration Examples

### Strict Thresholds (Greenfield Projects)

For new projects with high quality standards:

```json
{
  "metrics": {
    "avg_cyclomatic_complexity": {
      "max": 5,
      "severity": {
        "warning": 5,
        "high": 8,
        "critical": 10
      }
    },
    "avg_method_length": {
      "max": 15,
      "severity": {
        "warning": 15,
        "high": 20,
        "critical": 25
      }
    },
    "comment_density": {
      "min": 25,
      "max": 35,
      "severity": {
        "warning": [20, 40],
        "high": [15, 45],
        "critical": [10, 50]
      }
    },
    "dead_methods": {
      "max": 0,
      "severity": {
        "warning": 0,
        "high": 1,
        "critical": 2
      }
    },
    "documentation_coverage": {
      "min": 95,
      "severity": {
        "warning": 90,
        "high": 80,
        "critical": 70
      }
    }
  }
}
```

**Use Case**: Startups, new microservices, critical systems (healthcare, finance)

---

### Relaxed Thresholds (Legacy Codebases)

For brownfield projects with existing technical debt:

```json
{
  "metrics": {
    "avg_cyclomatic_complexity": {
      "max": 15,
      "severity": {
        "warning": 15,
        "high": 25,
        "critical": 40
      }
    },
    "avg_method_length": {
      "max": 30,
      "severity": {
        "warning": 30,
        "high": 50,
        "critical": 75
      }
    },
    "comment_density": {
      "min": 10,
      "max": 50,
      "severity": {
        "warning": [5, 60],
        "high": [0, 70],
        "critical": [0, 80]
      }
    },
    "dead_methods": {
      "max": 50,
      "severity": {
        "warning": 50,
        "high": 100,
        "critical": 200
      }
    },
    "documentation_coverage": {
      "min": 40,
      "severity": {
        "warning": 30,
        "high": 20,
        "critical": 10
      }
    }
  }
}
```

**Use Case**: Legacy systems, monoliths undergoing modernization, incremental improvement

---

### Customizing for Your Needs

To customize thresholds for your project:

1. **Run baseline analysis**:
   ```bash
   uv run analyze ./src
   ```

2. **Review `summary.json`**—note current metric values

3. **Set thresholds** based on:
   - **Current state**: Warning = 10% worse than current, Critical = 25% worse
   - **Target state**: Ideal = 20% better than current, Warning = current
   - **Industry benchmarks**: See research papers for language-specific norms

4. **Iterate**: Adjust thresholds quarterly as codebase improves

**Example Strategy** (improving over 6 months):
```
Current avg_cyclomatic_complexity: 12

Month 1-2: Warning ≥12, Critical ≥20 (prevent regression)
Month 3-4: Warning ≥10, Critical ≥15 (gradual improvement)
Month 5-6: Warning ≥8, Critical ≥12 (target state)
```

5. **Update `metricsConfig.json`**:
   ```bash
   cp examples/metricsConfig.strict.json metricsConfig.json
   # Edit as needed
   uv run analyze ./src
   ```

---

## Conclusion

This reference guide documents all 111 metrics calculated by Mercator. Use these metrics to:
- **Identify refactoring priorities** (hotspots, high complexity)
- **Track quality trends** (improving or degrading over time)
- **Enforce quality standards** (fail CI builds on critical thresholds)
- **Make data-driven decisions** (allocate refactoring time based on debt metrics)

For configuration details, see the [Configuration Guide](CONFIGURATION_GUIDE.md).

For architecture details, see `docs/metrics_architecture.md`.

For self-analysis examples, see `SELF_ANALYSIS.md` and `SELF_ANALYSIS_LLM.md`.
