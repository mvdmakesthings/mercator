# Mercator Test Suite Documentation

## Overview

The Mercator test suite provides comprehensive coverage of the static code analysis toolkit, ensuring reliability across all supported languages (C#, Python, JavaScript, TypeScript, Ruby) and metric extractors.

**Test Suite Statistics:**
- **Total Test Files:** 91
- **Total Tests:** 2,082
- **Test Coverage:** Comprehensive coverage of analyzers, metrics, and core functionality
- **Execution Time:** ~2-4 minutes (parallel), ~8-12 minutes (sequential)

## Directory Structure

```
tests/
├── analyzers/        - Language-specific analyzer tests (19 files)
├── metrics/          - Metric extractor and calculation tests (46 files)
├── integration/      - End-to-end integration tests (5 files)
├── core/             - Core analysis engine and infrastructure tests (4 files)
├── validation/       - Input validation and configuration tests (3 files)
├── reporting/        - Report generation and formatting tests (1 file)
├── detectors/        - Code smell and anti-pattern detection tests (1 file)
├── utils/            - Utility function and helper tests (7 files)
├── dependency/       - Dependency management and security tests (2 files)
├── code_samples/     - Test fixture code samples for all languages
└── conftest.py       - Shared pytest fixtures and configuration
```

### Directory Descriptions

**`analyzers/`** - Tests for language-specific AST parsing and code extraction. Includes core analyzer tests, advanced language features (generics, decorators), and documentation parsing (docstrings, JSDoc, XML comments, YARD).

**`metrics/`** - Tests for all 50+ metric extractors including complexity metrics (cyclomatic, cognitive, Halstead), quality metrics (LCOM, CBO, RFC), behavioral metrics (code churn, temporal coupling), security metrics (SAST, secret detection), and modern pattern detection.

**`integration/`** - End-to-end tests covering the full analysis pipeline, error recovery, parallel execution, large file handling, and cross-language scenarios.

**`core/`** - Tests for the core analysis engine including file processing, language detection, analyzer registry, and exception handling.

**`validation/`** - Tests for input validation, configuration schema validation, and security validation (path traversal, injection prevention).

**`reporting/`** - Tests for metrics summary generation, report formatting, and output serialization.

**`detectors/`** - Tests for code smell detection including dead code, long methods, complex conditionals, and language-specific anti-patterns.

**`utils/`** - Tests for utility modules including git integration, .gitignore parsing, streaming I/O, entropy calculation, and logging utilities.

**`dependency/`** - Tests for package registry clients (PyPI, npm), vulnerability scanning (OSV), and dependency health metrics.

**`code_samples/`** - Curated code samples in all supported languages used as test fixtures. Organized by language with examples covering edge cases, framework patterns, and common constructs.

## Test Organization Principles

### Size and Maintainability
- **Keep test files under 500 lines** for readability and maintainability
- Split large test files by feature area or language
- Each file should focus on a single component or feature set

### Naming Conventions
- **Test files:** `test_{component}_{feature}.py`
- **Test classes:** `Test{ComponentName}` (when grouping related tests)
- **Test methods:** `test_{specific_behavior}`

### Organization by Scope
- **Unit tests** - Fast, isolated tests in component directories (analyzers/, metrics/, utils/)
- **Integration tests** - Cross-component tests in `integration/`
- **Feature-based grouping** - Tests organized by what they test, not by test type

### Examples of Good Organization
- ✅ `test_typescript_generics.py` - Focused on one TypeScript feature
- ✅ `test_cognitive_complexity_control_flow.py` - Focused on control flow complexity
- ✅ `test_sast_python.py` - Language-specific SAST tests
- ❌ `test_typescript.py` (too broad - split into core, generics, decorators, etc.)
- ❌ `test_all_metrics.py` (too broad - split by metric category)

## Running Tests

### Basic Usage

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/analyzers/test_python_analyzer.py

# Run specific test class
uv run pytest tests/metrics/test_cyclomatic_complexity_extractor.py::TestCyclomaticComplexityExtractor

# Run specific test method
uv run pytest tests/core/test_core.py::TestAnalyzeFiles::test_analyze_files_basic

# Run with verbose output
uv run pytest -v

# Run with very verbose output (show test names and output)
uv run pytest -vv

# Run with coverage report
uv run pytest --cov=code_analysis
uv run pytest --cov=code_analysis --cov-report=html  # HTML report in htmlcov/
```

### Parallel Test Execution

Mercator uses **pytest-xdist** for parallel test execution to reduce runtime by ~60-75%.

```bash
# Run tests in parallel using all CPU cores (default in pyproject.toml)
uv run pytest

# Run tests on specific number of workers
uv run pytest -n 4

# Run tests sequentially (disable parallelization for debugging)
uv run pytest -n 0

# Parallel execution with verbose output
uv run pytest -v -n auto
```

**Performance Comparison:**
- Parallel (auto): ~2-4 minutes (2,082 tests)
- Sequential (-n 0): ~8-12 minutes (2,082 tests)
- Fast tests only: ~1-2 minutes (excludes slow integration tests)

### Test Markers

Tests are marked with categories for selective execution:

```bash
# Run only fast tests (skip slow integration tests)
uv run pytest -m "not slow"

# Run only unit tests
uv run pytest -m unit

# Run only integration tests
uv run pytest -m integration

# Run only slow tests (useful for targeted debugging)
uv run pytest -m slow

# Combine markers
uv run pytest -m "unit and not slow"
```

**Available Markers:**
- `@pytest.mark.slow` - Tests taking >2 seconds (external tools, large files, git operations)
- `@pytest.mark.integration` - Tests interacting with external systems (subprocess, filesystem, git)
- `@pytest.mark.unit` - Fast, isolated unit tests (default for most tests)

### Running Tests by Directory

```bash
# Run all analyzer tests
uv run pytest tests/analyzers/

# Run all metrics tests
uv run pytest tests/metrics/

# Run all integration tests
uv run pytest tests/integration/

# Run specific language analyzer tests
uv run pytest tests/analyzers/test_typescript_*.py
uv run pytest tests/analyzers/test_ruby_*.py
```

### Filtering by Test Name Pattern

```bash
# Run all TypeScript-related tests
uv run pytest -k typescript

# Run all cognitive complexity tests
uv run pytest -k cognitive

# Run all documentation tests
uv run pytest -k documentation

# Exclude specific tests
uv run pytest -k "not slow and not integration"
```

## Test Markers Reference

### @pytest.mark.slow
Marks tests that take longer than 2 seconds to execute. These tests typically involve:
- External tool execution (git commands)
- Large file processing
- Complex analysis operations
- Network requests (vulnerability scanning)

**Usage:**
```python
@pytest.mark.slow
def test_analyze_large_repository():
    # Test that processes 10MB+ files
    pass
```

### @pytest.mark.integration
Marks tests that interact with external systems or multiple components. These tests typically involve:
- File system operations
- Git repository operations
- Subprocess execution
- Multi-component workflows

**Usage:**
```python
@pytest.mark.integration
def test_end_to_end_analysis_pipeline():
    # Test that runs full analysis on real codebase
    pass
```

### @pytest.mark.unit
Marks fast, isolated unit tests. These are the default tests that should:
- Execute in <100ms
- Not touch file system (use in-memory fixtures)
- Not spawn subprocesses
- Mock external dependencies

**Usage:**
```python
@pytest.mark.unit
def test_parse_function_signature():
    # Fast, isolated parsing test
    pass
```

## Writing New Tests

### Where to Add Fixtures

**Shared fixtures** - Add to `tests/conftest.py`:
- Common analyzer instances
- Reusable code samples
- Shared configuration objects

**Component-specific fixtures** - Add to local `conftest.py` or test file:
- Language-specific analyzers
- Metric extractor instances
- Feature-specific test data

**Example fixture:**
```python
# In conftest.py
@pytest.fixture
def python_analyzer():
    """Reusable Python analyzer instance."""
    code = "def hello(): pass"
    return PythonAnalyzer("test.py", code)
```

### Using code_samples/ for Test Data

Store complex code samples in `tests/code_samples/{language}/`:

```python
def test_complex_class_analysis():
    sample_path = Path("tests/code_samples/csharp/complex_class.cs")
    code = sample_path.read_text()
    analyzer = CSharpAnalyzer("complex_class.cs", code)
    # Run assertions
```

**Benefits:**
- Keeps test files clean and focused
- Allows sharing samples across tests
- Easier to review and maintain complex code examples
- Real-world examples improve test quality

### Following Existing Patterns

**Pattern 1: Analyzer Tests**
```python
class TestTypeScriptAnalyzer:
    def test_extract_basic_class(self):
        code = """
        class User {
            name: string;
        }
        """
        analyzer = TypeScriptAnalyzer("test.ts", code)
        classes = analyzer.extract_classes(analyzer.ast)
        assert len(classes) == 1
        assert classes[0].name == "User"
```

**Pattern 2: Metric Extractor Tests**
```python
class TestCyclomaticComplexityExtractor:
    def test_simple_function(self):
        result = FileAnalysisResult(...)
        extractor = CyclomaticComplexityExtractor()
        metrics = extractor.extract(result)
        assert metrics["avg_cyclomatic_complexity"] == 1.0
```

**Pattern 3: Integration Tests**
```python
@pytest.mark.integration
@pytest.mark.slow
def test_full_analysis_pipeline(tmp_path):
    # Create test repository
    (tmp_path / "main.py").write_text("def hello(): pass")

    # Run analysis
    results = analyze_files([tmp_path], language="python")

    # Verify end-to-end results
    assert len(results) == 1
```

### Maintaining <500 Line Limit

When a test file grows too large, split it by:

1. **Feature area** - Split TypeScript tests into core, generics, decorators
2. **Language** - Split SAST tests into Python, JavaScript, TypeScript, Ruby
3. **Complexity level** - Split tests into basic, advanced, edge cases
4. **Component** - Split metrics tests by specific metric

**Example split:**
```
test_cognitive_complexity.py (800 lines) →
├── test_cognitive_complexity_basic.py (250 lines)
├── test_cognitive_complexity_control_flow.py (300 lines)
└── test_cognitive_complexity_advanced.py (250 lines)
```

### Naming Conventions

**Test files:**
- `test_{component}_{feature}.py` - Specific feature tests
- `test_{component}_{language}.py` - Language-specific tests
- `test_{component}_integration.py` - Integration tests

**Test methods:**
- `test_{specific_behavior}` - What is being tested
- `test_{behavior}_with_{condition}` - Conditional behavior
- `test_{behavior}_raises_{exception}` - Error cases

**Examples:**
- ✅ `test_extract_generic_class_with_constraints`
- ✅ `test_cognitive_complexity_nested_loops`
- ✅ `test_parse_docstring_raises_invalid_format`
- ❌ `test_case_1` (unclear what is being tested)
- ❌ `test_it_works` (too vague)

## Test File Organization by Category

### Analyzers Tests (19 files)

**Core Analyzers:**
- `test_base_analyzer.py` - Base analyzer abstract class and utilities
- `test_analyzer_utils.py` - Shared analyzer helper functions
- `test_csharp_analyzer.py` - C# parsing, namespaces, properties, XML docs
- `test_python_analyzer.py` - Python parsing, classes, decorators, imports
- `test_javascript_analyzer.py` - JavaScript parsing, JSDoc, ES6 features
- `test_tsx_analyzer.py` - TSX/JSX component parsing

**TypeScript Analyzers (6 files):**
- `test_typescript_core.py` - Basic TypeScript parsing and class extraction
- `test_typescript_generics.py` - Generic types, constraints, variance
- `test_typescript_decorators.py` - Decorators, metadata, experimental features
- `test_typescript_interfaces.py` - Interface definitions, extensions, merging
- `test_typescript_types.py` - Type aliases, unions, intersections, mapped types
- `test_typescript_edge_cases.py` - Edge cases, malformed code, recovery

**Ruby Analyzers (5 files):**
- `test_ruby_core.py` - Basic Ruby parsing, classes, modules
- `test_ruby_documentation.py` - YARD documentation parsing
- `test_ruby_namespaces.py` - Module nesting, namespace resolution
- `test_ruby_framework.py` - Rails, Sinatra framework patterns
- `test_ruby_advanced.py` - Metaprogramming, DSLs, advanced features

**Python Documentation Parsing:**
- `test_python_docstring_parser.py` - Unit tests for docstring parsing (30 tests)
- `test_python_docstring_integration.py` - Integration with analyzer (7 tests)

### Metrics Tests (46 files)

**Complexity Metrics:**
- `test_cyclomatic_complexity_extractor.py` - McCabe cyclomatic complexity
- `test_cognitive_complexity_basic.py` - Basic cognitive complexity patterns
- `test_cognitive_complexity_control_flow.py` - Loops, conditionals, recursion
- `test_cognitive_complexity_advanced.py` - Nesting, lambda functions, edge cases
- `test_halstead_core.py` - Halstead volume, difficulty, effort
- `test_halstead_complexity.py` - Halstead complexity calculations
- `test_halstead_language_specific.py` - Language-specific operator handling
- `test_nesting_depth_extractor.py` - Maximum nesting depth

**Code Quality Metrics:**
- `test_method_length_extractor.py` - Function/method line counts
- `test_comment_density_extractor.py` - Comment ratio calculations
- `test_documentation_extractor.py` - Documentation coverage and completeness
- `test_duplication_extractor.py` - Code duplication detection
- `test_dead_code_extractor.py` - Unused code detection

**Object-Oriented Metrics:**
- `test_lcom_extractor.py` - Lack of Cohesion of Methods
- `test_cbo_extractor.py` - Coupling Between Objects
- `test_rfc_extractor.py` - Response for Class
- `test_fan_in_out_extractor.py` - Fan-in/Fan-out coupling
- `test_inheritance_extractor.py` - Depth of Inheritance Tree

**Structural Metrics:**
- `test_call_graph_extractor.py` - Call graph construction
- `test_api_surface_extractor.py` - Public API surface analysis

**Behavioral Metrics:**
- `test_behavioral_basic.py` - Code churn, commit frequency
- `test_behavioral_integration.py` - Git integration tests
- `test_behavioral_temporal_coupling.py` - Files changed together

**Security Metrics (8 files):**
- `test_sast_common.py` - Common SAST patterns across languages
- `test_sast_python.py` - Python-specific security issues (SQL injection, eval)
- `test_sast_javascript.py` - JavaScript security patterns
- `test_sast_typescript.py` - TypeScript security analysis
- `test_sast_ruby.py` - Ruby security vulnerabilities
- `test_secret_detection_core.py` - Secret detection core logic
- `test_secret_detection_patterns.py` - Secret pattern matching
- `test_secret_detection_entropy.py` - Entropy-based secret detection
- `test_secret_detection_integration.py` - End-to-end secret detection

**Type Safety Metrics (6 files):**
- `test_type_safety_common.py` - Shared type safety utilities
- `test_type_safety_python.py` - Python type hints coverage
- `test_type_safety_typescript.py` - TypeScript type annotations
- `test_type_safety_javascript.py` - JavaScript type usage
- `test_type_safety_csharp.py` - C# type safety analysis
- `test_type_safety_ruby.py` - Ruby type annotations (Sorbet, RBS)

**Modern Pattern Detection (6 files):**
- `test_modern_patterns_common.py` - Cross-language pattern utilities
- `test_modern_patterns_python.py` - Python modern patterns (comprehensions, context managers)
- `test_modern_patterns_javascript.py` - JavaScript ES6+ patterns
- `test_modern_patterns_typescript.py` - TypeScript advanced patterns
- `test_modern_patterns_csharp.py` - C# modern patterns (LINQ, async/await)
- `test_modern_patterns_ruby.py` - Ruby idiomatic patterns

**Readability Metrics (4 files):**
- `test_readability_identifiers.py` - Identifier quality scoring
- `test_readability_strings.py` - F-string usage detection
- `test_readability_comments.py` - TODO ratio, commented code
- `test_readability_integration.py` - End-to-end readability analysis

**Test Quality Metrics (3 files):**
- `test_test_quality_detection.py` - Test file detection
- `test_test_quality_assertions.py` - Assertion counting
- `test_test_quality_metrics.py` - Test quality metrics aggregation

**Dependency Metrics:**
- `test_dependency_health_npm.py` - npm package health checks
- `test_dependency_health_pypi.py` - PyPI package health checks
- `test_dependency_health_vulnerabilities.py` - OSV vulnerability scanning

**Metrics Infrastructure:**
- `test_metrics_pipeline.py` - Metrics calculation pipeline
- `test_metrics_registry.py` - Metric extractor registration
- `test_metrics_aggregator.py` - File-level to codebase-level aggregation
- `test_metrics_evaluator.py` - Threshold evaluation and severity
- `test_sqale_extractor.py` - SQALE technical debt index

### Integration Tests (5 files)

- `test_e2e_pipeline.py` - Full analysis pipeline end-to-end
- `test_error_recovery.py` - Error handling and recovery scenarios
- `test_large_files.py` - Large file streaming and chunking
- `test_parallel_execution.py` - Parallel file processing
- `test_typescript_javascript_integration.py` - Cross-language analysis

### Core Tests (4 files)

- `test_core.py` - Main analysis engine (analyze_files, analyze_file)
- `test_registry.py` - Analyzer registration and lookup
- `test_language_detection.py` - File extension to language mapping
- `test_exceptions.py` - Custom exception handling

### Validation Tests (3 files)

- `test_config.py` - Configuration loading and validation
- `test_validation.py` - Input validation (file paths, options)
- `test_security_validation.py` - Security validation (path traversal, injection)

### Reporting Tests (1 file)

- `test_metrics_summary.py` - Metrics summary generation and formatting

### Detectors Tests (1 file)

- `test_code_smells.py` - Code smell detection across languages

### Utils Tests (7 files)

- `test_git_utils.py` - Git integration (blame, log, churn)
- `test_gitignore.py` - .gitignore parsing and filtering
- `test_streaming.py` - Streaming I/O for large files
- `test_entropy.py` - Shannon entropy calculation
- `test_extractor_helpers.py` - Shared extractor utilities
- `test_logging_utils.py` - Logging configuration and utilities

### Dependency Tests (2 files)

- `test_registry_client.py` - Package registry API clients (PyPI, npm)
- `test_osv_client.py` - OSV vulnerability database client

## Recent Reorganization (2025-01-18)

The test suite underwent comprehensive reorganization to improve maintainability and navigability:

### Changes Made

**File Splitting:**
- Split 15+ large test files (>500 lines) into focused, maintainable files
- TypeScript tests: 1 file → 6 files (core, generics, decorators, interfaces, types, edge cases)
- Cognitive complexity: 1 file → 3 files (basic, control flow, advanced)
- Ruby tests: 9 files → 5 files (consolidated and reorganized)
- SAST tests: Split by language (common, Python, JavaScript, TypeScript, Ruby)
- Modern patterns: Split by language (common, Python, JavaScript, TypeScript, C#, Ruby)
- Readability: Split by feature (identifiers, strings, comments, integration)
- Type safety: Split by language (common, Python, TypeScript, JavaScript, C#, Ruby)
- Secret detection: Split by feature (core, patterns, entropy, integration)
- Halstead complexity: Split into core, complexity, and language-specific tests
- Behavioral metrics: Split into basic, integration, and temporal coupling tests

**Directory Creation:**
- Created `validation/` for input/config validation tests (3 files)
- Created `reporting/` for report generation tests (1 file)
- Created `core/` for core analysis engine tests (4 files)
- Created `detectors/` for code smell detection tests (1 file)

**Consolidation:**
- Fixed duplicate pipeline tests (removed redundant test_pipeline.py)
- Merged overlapping Ruby test files
- Consolidated utility tests into focused files

**Benefits:**
- All test files now <500 lines (improved readability)
- Clearer organization by component and feature
- Easier to locate relevant tests
- Reduced duplication and improved consistency
- Better parallel test execution (more granular files)

### File Count Changes

**Before:**
- Large monolithic test files (500-1000+ lines)
- Less organized directory structure
- Some duplication between test files

**After:**
- 91 focused test files (<500 lines each)
- 9 organized directories by component type
- Clear separation of concerns
- 2,082 total tests (no tests lost in reorganization)

## Troubleshooting

### Common Issues

**Issue: Tests fail with import errors**
```bash
# Solution: Ensure you're in the correct directory and using uv
cd /path/to/mercator
uv run pytest
```

**Issue: Tests hang or timeout**
```bash
# Solution: Run specific test subset or disable parallelization
uv run pytest -n 0  # Disable parallel execution
uv run pytest -k "not slow"  # Skip slow tests
```

**Issue: Out of memory errors**
```bash
# Solution: Reduce worker count or run tests sequentially
uv run pytest -n 2  # Use only 2 workers
uv run pytest -n 0  # Run sequentially
```

**Issue: Git-related tests fail**
```bash
# Solution: Ensure you're in a git repository
git init  # If needed
git add .
git commit -m "Initial commit"
```

### Running Specific Test Subsets

**Analyzer tests only:**
```bash
uv run pytest tests/analyzers/
```

**Metrics tests only:**
```bash
uv run pytest tests/metrics/
```

**Fast tests only (skip slow integration tests):**
```bash
uv run pytest -m "not slow"
```

**Unit tests only:**
```bash
uv run pytest -m unit
```

**Specific language tests:**
```bash
uv run pytest -k typescript
uv run pytest -k python
uv run pytest -k csharp
uv run pytest -k ruby
uv run pytest -k javascript
```

**Specific metric category:**
```bash
uv run pytest -k complexity
uv run pytest -k security
uv run pytest -k readability
```

### Dealing with Slow Tests

**Identify slow tests:**
```bash
uv run pytest --durations=10  # Show 10 slowest tests
uv run pytest --durations=0   # Show all test durations
```

**Skip slow tests during development:**
```bash
uv run pytest -m "not slow"
```

**Run only slow tests for targeted optimization:**
```bash
uv run pytest -m slow
```

### Parallel Execution Issues

**Tests interfere with each other:**
```bash
# Solution: Run problematic tests sequentially
uv run pytest -n 0 tests/integration/
```

**Non-deterministic failures:**
```bash
# Solution: Check for shared state or file system conflicts
# Consider adding test isolation or cleanup fixtures
```

**Resource contention:**
```bash
# Solution: Reduce worker count
uv run pytest -n 2  # Use fewer workers
```

### Debugging Test Failures

**Show full output:**
```bash
uv run pytest -vv -s  # -s disables output capture
```

**Drop into debugger on failure:**
```bash
uv run pytest --pdb  # Drop into pdb on first failure
```

**Run single test with maximum verbosity:**
```bash
uv run pytest -vv -s tests/path/to/test.py::TestClass::test_method
```

**Check test collection without running:**
```bash
uv run pytest --collect-only  # See what tests would run
```

## Contributing

When adding new tests:

1. **Choose the right directory** based on what component is being tested
2. **Follow naming conventions** (`test_{component}_{feature}.py`)
3. **Keep files under 500 lines** - split if necessary
4. **Add appropriate markers** (`@pytest.mark.slow`, `@pytest.mark.integration`)
5. **Use existing fixtures** from `conftest.py` where possible
6. **Add code samples** to `code_samples/` for complex test data
7. **Run tests locally** before committing:
   ```bash
   uv run pytest -v
   uv run pytest --cov=code_analysis
   ```

## Resources

- **Project Documentation:** `/CLAUDE.md` - Comprehensive project guide
- **Metrics Architecture:** `/docs/metrics_architecture.md` - Metrics system design
- **Modernization Plan:** `/MODERNIZATION_IMPLEMENTATION_PLAN.md` - Feature roadmap
- **Configuration:** `/metricsConfig.json` - Metric thresholds and weights
- **Examples:** `/examples/` - Example configurations and usage patterns
