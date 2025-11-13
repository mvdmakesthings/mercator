# Mercator Metrics Interpretation Guide

This guide explains all 42 metrics calculated by Mercator's v2.0 metrics system, how to interpret their values, and what actions to take based on the results.

---

## Table of Contents

1. [Lines of Code Metrics](#lines-of-code-metrics)
2. [Complexity Metrics](#complexity-metrics)
3. [Maintainability Metrics](#maintainability-metrics)
4. [Size Metrics](#size-metrics)
5. [Documentation Metrics](#documentation-metrics)
6. [Design Metrics](#design-metrics)
7. [Coupling Metrics](#coupling-metrics)
8. [Cohesion Metrics](#cohesion-metrics)
9. [Inheritance Metrics](#inheritance-metrics)
10. [Halstead Complexity Metrics](#halstead-complexity-metrics)
11. [Call Graph Metrics](#call-graph-metrics)
12. [Quality Metrics](#quality-metrics)

---

## Lines of Code Metrics

### `loc` - Lines of Code
**What it measures:** Total lines in the file, including blank lines and comments.

**Interpretation:**
- < 200: Small file, easy to understand
- 200-500: Medium file, manageable
- 500-1000: Large file, consider splitting
- \> 1000: Very large, strong candidate for refactoring

**Actions:**
- Files > 500 LOC: Review for split opportunities
- Files > 1000 LOC: High priority for refactoring

---

### `sloc` - Source Lines of Code
**What it measures:** Lines containing actual code (excludes comments and blank lines).

**Interpretation:**
- < 150: Small, maintainable
- 150-400: Medium size, acceptable
- 400-800: Large, review carefully
- \> 800: Very large, refactor recommended

**Actions:**
- High SLOC with low comment density: Add documentation
- SLOC >> (LOC - blank_lines): Well documented

---

### `blank_lines`
**What it measures:** Total blank lines (whitespace for readability).

**Interpretation:**
- Typically 5-15% of total LOC is healthy
- Too few: Code might be cramped and hard to read
- Too many: Might indicate unnecessary spacing

---

### `comment_lines`
**What it measures:** Lines containing comments.

**Interpretation:**
- See `comment_density` for ratio-based interpretation

---

### `total_lines`
**What it measures:** Same as `loc` (duplicate for compatibility).

---

## Complexity Metrics

### `cyclomatic_complexity` - Average Cyclomatic Complexity
**What it measures:** Average decision points (if, for, while, &&, ||, etc.) across all methods.

**Interpretation:**
- 1-10: Simple, easy to test
- 11-20: Moderate complexity, acceptable
- 21-50: High complexity, difficult to test
- \> 50: Very high complexity, refactor immediately

**Actions:**
- Methods > 10: Review for simplification
- Methods > 20: High priority refactoring target
- Break complex methods into smaller units

**Reference:** McCabe, T.J. (1976). "A Complexity Measure"

---

### `max_cyclomatic_complexity`
**What it measures:** Highest cyclomatic complexity value in any single method.

**Interpretation:**
- < 10: All methods simple
- 10-20: Some complex methods exist
- 20-50: High complexity methods present
- \> 50: Critical complexity issue

**Actions:**
- Identify the method with max complexity
- Refactor using Extract Method pattern
- Add comprehensive unit tests

---

### `cyclomatic_complexity_per_class`
**What it measures:** Dictionary of total complexity per class.

**Interpretation:**
- High values indicate classes with many complex methods
- Compare across classes to find hotspots

---

## Maintainability Metrics

### `maintainability_index`
**What it measures:** Composite score combining cyclomatic complexity, LOC, and Halstead volume.

**Formula:** `171 - 5.2 * ln(Halstead Volume) - 0.23 * (Cyclomatic Complexity) - 16.2 * ln(LOC)`

**Interpretation:**
- 85-100: Excellent maintainability
- 65-85: Good maintainability
- 40-65: Moderate maintainability, improvements recommended
- 20-40: Low maintainability, refactoring needed
- < 20: Very low maintainability, critical issue

**Actions:**
- < 65: Review for simplification opportunities
- < 40: High priority refactoring candidate
- Focus on reducing complexity and method length

**Reference:** Oman, P. and Hagemeister, J. (1992)

---

## Size Metrics

### `max_method_length`
**What it measures:** Length in lines of the longest method.

**Interpretation:**
- < 20: Short methods, good practice
- 20-50: Acceptable length
- 50-100: Long methods, consider splitting
- \> 100: Very long, refactor recommended

**Actions:**
- Methods > 50 lines: Review for Extract Method opportunities
- Methods > 100 lines: High priority refactoring

---

### `min_method_length`
**What it measures:** Length in lines of the shortest meaningful method (> 1 line).

**Interpretation:**
- Typically 1-5 lines for simple accessor methods
- Provides context for average method length

---

### `avg_method_length`
**What it measures:** Average method length across all methods.

**Interpretation:**
- < 10: Very short methods (possibly over-fragmented)
- 10-25: Ideal range
- 25-50: Somewhat long
- \> 50: Too long on average

**Actions:**
- High average: Review method decomposition
- Aim for 10-20 lines per method on average

---

### `method_length_per_class`
**What it measures:** Dictionary of total method lines per class.

**Interpretation:**
- Identifies classes with many or lengthy methods
- Compare to identify refactoring targets

---

## Documentation Metrics

### `comment_density`
**What it measures:** Percentage of lines that are comments.

**Formula:** `(comment_lines / total_lines) * 100`

**Interpretation:**
- < 10%: Under-documented
- 10-30%: Well-documented
- 30-50%: Heavily documented (might be excessive)
- \> 50%: Over-documented (might indicate code clarity issues)

**Actions:**
- < 10%: Add documentation for complex logic
- \> 50%: Review if comments explain "why" not "what"
- Aim for 15-25% for optimal balance

---

## Design Metrics

### `total_api_surface_area`
**What it measures:** Total count of public methods and fields across all classes.

**Interpretation:**
- Smaller is generally better (principle of least exposure)
- Large API surface increases maintenance burden
- More entry points = more test cases needed

**Actions:**
- High values: Review public members for necessity
- Consider making members private/protected
- Use interfaces to control exposure

---

### `api_surface_area_per_class`
**What it measures:** Dictionary of public member counts per class.

**Interpretation:**
- < 10: Simple, focused interface
- 10-20: Moderate interface
- 20-30: Large interface, review needed
- \> 30: Very large, consider splitting

**Actions:**
- Classes > 20: Review for Single Responsibility Principle
- Consider using Facade pattern to simplify

---

### `max_nesting_depth`
**What it measures:** Maximum depth of nested control structures (if, for, while, try).

**Interpretation:**
- 1-2: Flat, easy to understand
- 3-4: Moderate nesting, acceptable
- 5-7: Deep nesting, hard to follow
- \> 7: Very deep, refactor urgently

**Actions:**
- Depth > 4: Extract nested logic to methods
- Use early returns to reduce nesting
- Apply Guard Clause pattern

---

### `avg_nesting_depth`
**What it measures:** Average nesting depth across all methods.

**Interpretation:**
- < 2: Flat code structure (excellent)
- 2-3: Good structure
- 3-4: Moderate complexity
- \> 4: High average complexity

---

## Coupling Metrics

### `cbo` - Coupling Between Objects
**What it measures:** Number of classes this class depends on (via fields, parameters, return types).

**Interpretation:**
- 0-5: Low coupling (excellent)
- 6-10: Moderate coupling
- 11-20: High coupling, review dependencies
- \> 20: Very high coupling, refactor

**Actions:**
- High CBO: Apply Dependency Inversion Principle
- Use interfaces to reduce concrete dependencies
- Consider Facade or Adapter patterns

**Reference:** Chidamber & Kemerer (1994)

---

### `max_cbo`
**What it measures:** Highest CBO value in any single class.

**Interpretation:**
- Identifies the most coupled class
- Target for architectural review

---

### `avg_cbo`
**What it measures:** Average coupling across all classes.

**Interpretation:**
- < 5: Well-designed, loosely coupled
- 5-10: Acceptable coupling
- \> 10: High average coupling, architectural issues

---

### `cbo_per_class`
**What it measures:** Dictionary of CBO values per class.

**Interpretation:**
- Compare classes to find coupling hotspots
- Prioritize refactoring highest CBO classes

---

## Cohesion Metrics

### `lcom` - Lack of Cohesion of Methods
**What it measures:** How poorly methods in a class work together (measure of class focus).

**Formula:** `max(P - Q, 0)` where P = method pairs sharing no fields, Q = pairs sharing fields

**Interpretation:**
- 0: High cohesion (all methods use shared fields)
- 1-10: Good cohesion
- 11-50: Moderate cohesion, review class responsibility
- \> 50: Low cohesion, class does too many things

**Actions:**
- LCOM > 10: Review for Single Responsibility Principle
- Split class into multiple focused classes
- Extract unrelated methods to new classes

**Reference:** Chidamber & Kemerer (1994)

---

### `max_lcom`
**What it measures:** Highest LCOM value in any class.

**Interpretation:**
- Identifies least cohesive class
- Primary refactoring target

---

### `avg_lcom`
**What it measures:** Average LCOM across all classes.

---

### `lcom_per_class`
**What it measures:** Dictionary of LCOM values per class.

---

## Inheritance Metrics

### `max_inheritance_depth`
**What it measures:** Deepest inheritance hierarchy (Depth of Inheritance Tree - DIT).

**Interpretation:**
- 0-2: Flat hierarchy (simple)
- 3-5: Moderate depth, acceptable
- 6-8: Deep hierarchy, review necessity
- \> 8: Very deep, potential issues with understanding

**Actions:**
- Depth > 5: Review for over-engineering
- Consider composition over inheritance
- Ensure each level adds meaningful behavior

**Reference:** Chidamber & Kemerer (1994)

---

### `avg_children`
**What it measures:** Average number of immediate subclasses per class (NOC - Number of Children).

**Interpretation:**
- 0-2: Typical
- 3-5: Moderate inheritance use
- \> 5: Heavy inheritance (review abstractions)

---

### `max_children`
**What it measures:** Maximum immediate subclasses of any class.

**Interpretation:**
- < 5: Reasonable
- 5-10: Many subclasses, ensure proper abstraction
- \> 10: Very many subclasses, consider alternatives

---

## Halstead Complexity Metrics

Based on operator and operand counts, Halstead metrics measure program difficulty and effort.

### `halstead_vocabulary`
**What it measures:** Number of unique operators + unique operands (n = n1 + n2).

**Interpretation:**
- Larger vocabulary = more concepts in code
- Very large: might indicate complexity

---

### `halstead_length`
**What it measures:** Total operators + total operands (N = N1 + N2).

**Interpretation:**
- Overall program size metric
- Correlates with development time

---

### `halstead_volume`
**What it measures:** Implementation size in bits (V = N × log₂(n)).

**Interpretation:**
- < 1000: Small program
- 1000-5000: Medium size
- \> 5000: Large program
- Represents mental effort to understand

---

### `halstead_difficulty`
**What it measures:** How difficult code is to understand (D = (n1/2) × (N2/n2)).

**Interpretation:**
- < 10: Easy to understand
- 10-20: Moderate difficulty
- 20-30: Difficult
- \> 30: Very difficult, refactor

**Actions:**
- High difficulty: Simplify operators/operands
- Add documentation
- Break into smaller units

---

### `halstead_effort`
**What it measures:** Estimated implementation/maintenance effort (E = D × V).

**Interpretation:**
- Represents mental discriminations needed
- Higher = more effort to maintain
- Use for relative comparison

**Reference:** Halstead, M.H. (1977). "Elements of Software Science"

---

## Call Graph Metrics

### `rfc` - Response for Class
**What it measures:** Number of methods in class + unique methods called by the class.

**Formula:** `RFC = |M| + |C|` where M = methods in class, C = called methods

**Interpretation:**
- < 20: Low complexity
- 20-50: Moderate complexity
- 50-100: High complexity
- \> 100: Very high, difficult to test

**Actions:**
- RFC > 50: Break class into smaller units
- Reduce method call chains
- Apply Single Responsibility Principle

**Reference:** Chidamber & Kemerer (1994)

---

### `max_rfc`
**What it measures:** Highest RFC value in any class.

---

### `avg_rfc`
**What it measures:** Average RFC across all classes.

---

### `rfc_per_class`
**What it measures:** Dictionary of RFC values per class.

---

### `max_fan_in`
**What it measures:** Maximum number of methods calling any single method.

**Interpretation:**
- High fan-in: Method is heavily reused (good if stable)
- Very high: Changing it impacts many callers (risk)

**Actions:**
- Very high fan-in: Ensure comprehensive tests
- High-risk changes need careful review

---

### `avg_fan_in`
**What it measures:** Average number of callers per method.

---

### `max_fan_out`
**What it measures:** Maximum number of methods called by any single method.

**Interpretation:**
- < 5: Low coupling
- 5-10: Moderate
- \> 10: High coupling, review decomposition

**Actions:**
- High fan-out: Consider Extract Class
- Delegate responsibilities to collaborators

---

### `avg_fan_out`
**What it measures:** Average number of methods called per method.

---

## Quality Metrics

### `duplicated_lines`
**What it measures:** Estimated lines of duplicated code (using token-based clone detection).

**Interpretation:**
- 0: No duplication detected
- < 5% of LOC: Minimal duplication
- 5-10%: Moderate duplication
- \> 10%: Significant duplication

**Actions:**
- Extract duplicated code to reusable functions
- Apply DRY (Don't Repeat Yourself) principle
- Use Extract Method refactoring

**Detection Method:** Rabin-Karp rolling hash with 30-token minimum (industry standard)

**Reference:** Roy, C.K. and Cordy, J.R. (2007)

---

### `duplication_ratio`
**What it measures:** Percentage of code that is duplicated.

**Formula:** `(duplicated_lines / sloc) * 100`

**Interpretation:**
- 0-5%: Excellent (minimal duplication)
- 5-10%: Good (acceptable level)
- 10-20%: Fair (review recommended)
- \> 20%: Poor (significant cleanup needed)

**Actions:**
- > 10%: High priority for refactoring
- Identify duplicate blocks with code analysis
- Consolidate common patterns

---

### `dead_methods`
**What it measures:** Count of methods never called from any entry point.

**Interpretation:**
- 0: No dead code (excellent)
- 1-5: Minimal dead code
- \> 5: Significant unused code

**Actions:**
- Review if methods are truly unused
- Check for reflection/dynamic calls (false positives)
- Remove confirmed dead code
- Consider if dead code indicates incomplete features

**Note:** Conservative analysis - may have false positives for reflection-based calls

---

### `percent_dead_methods`
**What it measures:** Percentage of methods that are dead code.

**Formula:** `(dead_methods / total_methods) * 100`

**Interpretation:**
- 0-5%: Excellent (minimal waste)
- 5-10%: Good (acceptable level)
- 10-20%: Fair (review recommended)
- \> 20%: Poor (significant cleanup needed)

**Actions:**
- > 10%: Review and remove unused code
- Update after major refactorings
- Document intentional "future" code

---

### `dead_methods_details`
**What it measures:** List of {class, method} for each dead method.

**Use:** Provides specific targets for cleanup.

---

## How to Use These Metrics

### 1. **Establish Baselines**
- Run Mercator on your codebase
- Record current metric values
- Track changes over time

### 2. **Prioritize Refactoring**
Focus on files with multiple red flags:
- High cyclomatic complexity + low maintainability index
- High CBO + high LCOM (tightly coupled but unfocused)
- High duplication ratio + many dead methods

### 3. **Set Quality Gates**
Define thresholds for CI/CD:
```bash
# Example quality gates
- maintainability_index > 40
- max_cyclomatic_complexity < 20
- duplication_ratio < 10%
- percent_dead_methods < 10%
```

### 4. **Monitor Trends**
- Track metrics over time
- Alert on degradation
- Celebrate improvements

### 5. **Context Matters**
- Metrics are guidelines, not absolute rules
- Consider project type and team size
- Legacy code may have higher values
- New features should meet quality bars

---

## References

1. Chidamber, S.R. and Kemerer, C.F. (1994). "A Metrics Suite for Object Oriented Design"
2. McCabe, T.J. (1976). "A Complexity Measure"
3. Halstead, M.H. (1977). "Elements of Software Science"
4. Oman, P. and Hagemeister, J. (1992). "Metrics for Assessing a Software System's Maintainability"
5. Roy, C.K. and Cordy, J.R. (2007). "A Survey on Software Clone Detection Research"

---

## Configuration

All metric thresholds are configurable via `metricsConfig.json`. Adjust thresholds based on your project's needs and constraints.

Example `metricsConfig.json` entry:
```json
{
  "max_cyclomatic_complexity": {
    "min": 0,
    "max": 100,
    "warning": 10,
    "high": 20,
    "critical": 50,
    "type": "count",
    "higher_is_better": false
  }
}
```

---

**Last Updated:** 2025-11-11
**Mercator Version:** v2.0 (Metrics System)
