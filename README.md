# Mercator - Code Analysis Toolkit

Mercator is a modular, extensible toolkit for analyzing source code repositories using Abstract Syntax Trees (ASTs) powered by Tree-Sitter. It is designed to generate actionable code quality metrics and code structure understanding.

---

## Features

- **Dependency Graphs:** Analyze and represent dependencies between modules, classes, and functions, including attempts to resolve external dependencies.
- **Documentation Extraction:** Extract and parse structured documentation (C# XML, JSDoc/TSDoc, Python docstrings, Ruby YARD) with metrics for coverage and completeness.
- **Class/Function Extraction:** Identify and extract classes, functions, and their signatures.
- **Comprehensive Metrics (80+ total):** Calculate LOC, cyclomatic complexity, cognitive complexity, maintainability index, Halstead metrics, LCOM, RFC, CBO, inheritance depth, nesting depth, method length, comment density, documentation coverage/completeness, type safety coverage, code readability, modern language patterns (Python/JS/TS/Ruby), API surface area, fan-in/fan-out, code duplication, dead code detection, dependency health, secret detection, test quality, SQALE technical debt, behavioral analysis, SAST integration, and more using the new v2.0 architecture.
- **Code Smells:** Detect common code smells (e.g., long methods, large classes, dead code).
- **Parallel Analysis:** Analyze files in parallel for speed.
- **Structured Output:** All results are structured as Pydantic models and serialized to JSON.
- **CLI and Module Support:** Use as a standalone CLI or import as a Python module.
- **Extensible:** Plugin/registry pattern for analyzers and extractors.
- **Configurable:** Configure via environment variables.
- **Structured Logging:** Uses Python logging best practices.
- **Resumable:** Skips already-analyzed files for efficient re-runs.

## Documentation

Mercator provides comprehensive documentation for different user needs:

### 📘 Getting Started
- **[User Guide](docs/USER_GUIDE.md)** - Complete guide for end users
  - Installation and setup
  - Your first analysis
  - Understanding results
  - Configuration tutorial
  - Performance tuning
  - Common tasks and troubleshooting

### 📊 Reference Documentation
- **[Metrics Reference](docs/METRICS_REFERENCE.md)** - Complete guide to all 111 metrics
  - Detailed explanations for every metric
  - Thresholds and severity levels
  - Action items and best practices
  - Quick reference table

- **[Configuration Guide](docs/CONFIGURATION_GUIDE.md)** - Deep-dive on all configuration options
  - CLI flags reference
  - Environment variables
  - metricsConfig.json schema
  - Performance tuning guide
  - Scenario-based examples

### 🏗️ Architecture & Design
- **[Architecture Overview](docs/ARCHITECTURE.md)** - How Mercator works internally
  - System architecture diagrams
  - Analysis flow
  - Key design patterns
  - Component deep-dives
  - Extensibility points

### 💡 Examples & Tutorials
- **[Examples & Tutorials](docs/EXAMPLES.md)** - Real-world usage examples
  - Step-by-step tutorials
  - CI/CD integration
  - Security scanning
  - Technical debt tracking
  - Programmatic API usage

### 🛠️ Developer Resources
- **[CLAUDE.md](CLAUDE.md)** - Instructions for Claude Code (AI assistant)
- **[Self-Analysis Reports](SELF_ANALYSIS_LLM.md)** - Mercator analyzing its own codebase
- **[Modernization Plan](MODERNIZATION_IMPLEMENTATION_PLAN.md)** - Feature roadmap and implementation status

---

## Supported Languages

- **C#** (full support)
- **TypeScript/TSX** (full support - generics, interfaces, namespaces, type system)
- **JavaScript** (full support - ES2022+ private fields, generators)
- **Python** (full support - decorators, type hints)
- **Ruby** (full support - metaprogramming, refinements, YARD types, framework patterns)

---

## Current Status

Mercator is actively being developed. Here's an honest assessment of what works today:

### ✅ Production Ready
- **Core Analysis Engine**: Parallel processing, chunked file handling, .gitignore filtering
- **C# Analyzer**: Comprehensive extraction of classes, methods, properties, namespaces, dependencies, access modifiers
- **TypeScript/TSX Analyzer**: Full type system extraction (generics, unions, intersections, conditional types), interfaces, namespaces, abstract classes, decorators with arguments
- **JavaScript Analyzer**: ES2022+ private fields (#field), generators, async generators, comprehensive method kind tracking, static fields
- **Python Analyzer**: Robust class/function extraction with decorator support
- **Ruby Analyzer**: Complete metaprogramming detection, refinements, YARD type hints, dependency extraction, framework patterns (Rails/RSpec)
- **Data Models**: Complete Pydantic models for structured JSON output, TypeScript-specific models for advanced features
- **CLI**: Fully functional with progress reporting, verbosity levels, and file logging
- **Test Coverage**: 1,639 test functions with excellent pass rate
- **Self-Analysis**: Can analyze its own codebase (16.7k+ LOC) and generate quality reports

### ✅ Recently Completed
- **Documentation Extraction v2.0**: Complete rewrite finished - full structured parsing across all languages!
  - ✅ **C# XML Documentation**: Parse `/// <summary>`, `<param>`, `<returns>`, `<exception>` tags with type preservation
  - ✅ **JavaScript/TypeScript JSDoc**: Parse `@param`, `@returns`, `@throws`, `@deprecated`, `@example` tags with type hints
  - ✅ **Python Docstrings**: Auto-detect and parse Google, NumPy, and reStructuredText formats with section extraction
  - ✅ **Ruby YARD**: Complete implementation with type hints, parameter/return documentation (pre-existing)
  - ✅ **Documentation Metrics**: 6 new metrics - coverage, completeness, undocumented classes/methods/parameters/returns
  - ✅ **Structured Models**: ParameterDoc, ReturnDoc, ExceptionDoc, StructuredDocumentation with comprehensive validation
  - ✅ **Well-Tested**: 100+ documentation tests with comprehensive coverage across all languages
  - ✅ **Production Ready**: Full parity across C#, JavaScript, TypeScript, Python, and Ruby
- **Metrics System v2.0**: Complete rewrite finished - all 80+ metrics migrated!
  - ✅ **26 Extractors**: LOC, Cyclomatic Complexity, Cognitive Complexity, Maintainability Index, Method Length, Comment Density, Documentation Coverage/Completeness, Type Safety Coverage, Code Readability, Modern Language Patterns, API Surface, Nesting Depth, CBO, RFC, LCOM, Inheritance, Halstead, Call Graph, Fan In/Out, Duplication, Dead Code, Dependency Health, Secret Detection, Test Quality, SQALE, Behavioral Analysis, SAST
  - ✅ **Clean Architecture**: Protocol-based extractors with automatic dependency resolution
  - ✅ **Type-Safe**: Comprehensive type hints throughout
  - ✅ **Well-Tested**: 733+ test functions with comprehensive coverage
  - ✅ **Legacy System Removed**: Clean codebase with no technical debt
- **Self-Analysis Capability**: Mercator can analyze its own codebase
  - ✅ **Automated Script**: `scripts/self_analysis.py` for running analysis on the toolkit itself
  - ✅ **Comprehensive Reports**: Generates detailed markdown reports with metrics, code smells, and recommendations
  - ✅ **Quality Validation**: Demonstrates Mercator's capabilities on a real-world codebase (12.5k+ LOC)
- **Enhanced Code Smell Detection**: AST-based detection for improved accuracy
  - ✅ **Python/JS/Ruby eval() detection**: Accurate AST-based security risk detection
  - ✅ **Reduced False Positives**: Improved exception handler detection
  - ✅ **Better Documentation**: Clear explanations of registry pattern limitations
- **TypeScript/JavaScript Analyzer Feature Parity**: Complete enhancement to C# quality level!
  - ✅ **TypeScript Type System**: Full extraction of generics with constraints, union/intersection types, conditional types, mapped types, tuple types, type predicates
  - ✅ **TypeScript Interfaces**: Method signatures, property signatures, index signatures, call/construct signatures, interface inheritance
  - ✅ **TypeScript Namespaces**: Nested namespace support with context tracking
  - ✅ **TypeScript Modifiers**: readonly, override, abstract, optional properties, access modifiers (public/private/protected)
  - ✅ **JavaScript ES2022+**: Private fields (#field), private methods, static private fields, generator methods, async generators
  - ✅ **Method Classification**: constructor, getter, setter, generator, async_generator, method
  - ✅ **JSX/TSX Support**: Full parsing support for React codebases without breaking extraction
  - ✅ **Enhanced Decorators**: Decorator argument preservation, multiple decorators per member
  - ✅ **Test Coverage**: 832+ tests with 97%+ pass rate
- **Ruby Analyzer Feature Parity**: Complete enhancement to C# quality level!
  - ✅ **Constants Extraction**: Class constants, module constants with access modifiers
  - ✅ **Dependency Extraction**: require/require_relative, gem declarations, include/extend mixins
  - ✅ **YARD Type Hints**: Parse @param, @return, @yield annotations for type information
  - ✅ **Metaprogramming Detection**: AST-based detection of define_method, method_missing, eval, send patterns
  - ✅ **Ruby 3.x Features**: Keyword arguments, pattern matching, endless methods
  - ✅ **Refinements Support**: Extract refine blocks and using statements
  - ✅ **Nested Namespaces**: Multi-level module/class nesting with context tracking
  - ✅ **Framework Patterns**: Rails validations/associations/callbacks, RSpec describe/let/before blocks
  - ✅ **Test Coverage**: 285 new Ruby tests (100% passing), bringing total to 1,117+ tests
  - ✅ **Code Quality**: 4.5/5 rating, production-ready with comprehensive documentation
- **Modern Language Pattern Detection**: Track adoption of modern language features
  - ✅ **Python Patterns**: async/await, @dataclass, pattern matching (3.10+), walrus operator (3.8+), context managers, comprehensions
  - ✅ **JavaScript/TypeScript Patterns**: arrow functions, const/let ratio, async/await, destructuring, spread operator, optional chaining
  - ✅ **Ruby Patterns**: safe navigation (&.), symbol-to-proc (&:), keyword arguments, pattern matching (2.7+), endless methods (3.0+)
  - ✅ **Modernization Score**: Composite 0-100 score measuring modern feature adoption
  - ✅ **17 New Metrics**: Pattern counts and modernization scores across 3 languages
  - ✅ **Test Coverage**: 51 comprehensive tests with 21 fixture files (100% passing)
  - ✅ **Production Ready**: Fully integrated into metrics pipeline with configuration

### ✅ Modernization Complete (2025-11-14)
- **100% Complete**: All Priority 1-3 sections implemented (10/10)
- **80+ Metrics**: Expanded from 65 to 80+ with 6 new extractors
- **Security & Quality**: Secret detection, SAST, dependency health, test quality
- **Behavioral Analysis**: Git history analysis, hotspots, temporal coupling
- **Technical Debt**: SQALE rating with industry-standard methodology
- **Full Test Coverage**: 1,639 comprehensive tests

### 📋 Planned
- **C# Modern Pattern Detection**: Extend modern patterns extractor to detect C# features (records, init-only properties, nullable reference types, file-scoped namespaces, top-level statements, pattern matching)
- **Dependency Graph Visualization**: Data extraction complete, visualization layer planned
- **External Dependency Resolution**: Per-language package manager integration
- **Advanced Code Smells**: Feature envy, data clumps, god objects detection
- **REST/gRPC API**: Service layer for CI/CD integration
- **Custom Rules Engine**: User-defined analysis rules and plugins
- **MCP Server Support**: Model Context Protocol integration for AI assistants

### Feature Matrix

| Feature | Status | Notes |
|---------|--------|-------|
| C# Analysis | ✅ Production | Complete class/method/dependency extraction |
| TypeScript Analysis | ✅ Production | Full type system, generics, interfaces, namespaces, decorators |
| TSX Analysis | ✅ Production | React/JSX support, TypeScript features in TSX files |
| JavaScript Analysis | ✅ Production | ES2022+ private fields, generators, method classification |
| Python Analysis | ✅ Production | Robust with decorator support |
| Ruby Analysis | ✅ Production | Metaprogramming, refinements, YARD types, framework patterns, 285 tests |
| All Metrics (80+) | ✅ Production | Complete v2.0 system with 26 extractors (LOC, Cyclomatic/Cognitive Complexity, Maintainability, Method Length, Comment Density, Documentation Coverage/Completeness, Type Safety, Readability, Modern Patterns, API Surface, Nesting, CBO, RFC, LCOM, Inheritance, Halstead, Call Graph, Fan In/Out, Duplication, Dead Code, Dependency Health, Secret Detection, Test Quality, SQALE, Behavioral Analysis, SAST) |
| Code Smells | ✅ Production | AST-based detection for eval/exec, exception handlers, long methods, large classes, security risks |
| Dependency Extraction | ✅ Production | Internal dependencies extracted |
| External Deps Resolution | 📋 Planned | Partial implementation |
| Parallel Processing | ✅ Production | ThreadPoolExecutor with configurable workers |
| JSON Output | ✅ Production | Per-file + summary, Pydantic validated |
| CLI | ✅ Production | Full-featured with logging and progress |
| Python API | ✅ Production | Import and use programmatically |
| Documentation Extraction | ✅ Production | Structured parsing for C# XML, JSDoc/TSDoc, Python docstrings (Google/NumPy/reST), Ruby YARD with 6 metrics |
| Visualization | 📋 Planned | Data ready, UI layer planned |

---

## Installation

```zsh
# Using UV
uv sync
```

### Python Environment Setup

1. **Install Python 3.11.8**
   ```zsh
   pyenv install 3.11.8
   pyenv local 3.11.8
   ```
2. **Install UV**

   UV is a fast Python package installer and resolver. Install it using one of these methods:

   ```zsh
   # macOS/Linux (recommended)
   curl -LsSf https://astral.sh/uv/install.sh | sh

   # Or via pip
   pip install uv

   # Or via Homebrew (macOS)
   brew install uv
   ```

3. **Install Project Dependencies**
   ```zsh
   uv sync
   ```

   This will create a virtual environment and install all dependencies (including dev dependencies).

4. **Verify Installation**
   ```zsh
   python --version
   uv run pytest
   uv run pylint code_analysis
   ```

---

## Usage

### CLI Usage

Analyze a directory (default: current directory):

```zsh
uv run analyze [DIRECTORY]
```

- Example: `uv run analyze ./src`
- Output: Results are written to `analysis_results/` as JSON files, with a summary printed to the console.

#### CLI Options
- `DIRECTORY` (positional): Directory to analyze (default: current directory)
- `--language`: Only analyze files of this language (e.g. `csharp`, `typescript`, `tsx`, `javascript`, `python`, `ruby`)
- `--output-format`: Output format (default: `json`)

### As a Python Module

```python
from code_analysis.core import analyze_files
analyze_files(
   directory: str = "path/to/directory/to/scan",
   language: Optional[str] = None,
   output_dir: Optional[str] = None,
   max_workers: int = 4
)
```

## Programmatic API Usage

Mercator can be used as a library in your own Python projects via the `code_analysis.module_api` module.

### Example: Analyze a Directory from Python

```python
from code_analysis import core

results = core.analyze_files(
    directory="./src",           # Directory to analyze
    language="typescript",       # Optional: filter by language (csharp, typescript, tsx, javascript, python, ruby)
    output_dir="my_results",     # Optional: write JSON results here
    max_workers=8                 # Optional: parallelism
)

for result in results:
    print(result.filepath, result.metrics)
```

- Returns a list of `FileAnalysisResult` objects (see `code_analysis/models.py`).
- You can use this API to integrate Mercator into other tools, CI pipelines, or custom workflows.

---

## Output

- **Per-file JSON:** Each analyzed file produces a JSON file in `analysis_results/` (e.g., `analysis_results/sample.cs.json`).
- **Summary JSON:** A summary file is written as `analysis_results/summary.json`.
- **Console Summary:** After analysis, a summary and metrics overview are printed to the console.

#### Example Console Output
```
===== Analysis Summary =====
Analyzed files: 3
Failed files: 0
No errors.

===== Metrics Summary =====
max_cyclomatic_complexity: total=5, avg=1.67
avg_cyclomatic_complexity: total=3.5, avg=1.17
...
```

---

## Configuration

Configuration is managed via environment variables (see `code_analysis/config.py`).

- `ANALYSIS_OUTPUT_DIR`: Output directory for results (default: `analysis_results`)
- `MAX_WORKERS`: Number of parallel workers (default: 4)
- `LOG_LEVEL`: Logging level (default: `WARNING`)
- `CACHE_ANALYSIS`: Skip already-analyzed files (default: `True`)

Set environment variables in your shell or `.env` file:
```zsh
export ANALYSIS_OUTPUT_DIR=custom_results
export MAX_WORKERS=8
export LOG_LEVEL=INFO
```

### Logging

The toolkit uses Python's logging system:

- By default, only warnings and errors are displayed in the console
- Command output and analysis summaries are always shown regardless of log level
- Use the `-v` flag to increase verbosity levels:
  ```zsh
  uv run analyze /path/to/repo -v       # INFO level (basic process info)
  uv run analyze /path/to/repo -vv      # DEBUG level (detailed diagnostics)
  uv run analyze /path/to/repo -vvv     # All messages
  ```
- Use the `--log-file` option to enable detailed logging to a file:
  ```zsh
  uv run analyze /path/to/repo --log-file=analysis.log
  ```
- Set the `LOG_LEVEL` environment variable as an alternative to the `-v` flag:
  ```zsh
  LOG_LEVEL=DEBUG uv run analyze /path/to/repo
  ```

---

## Development & Automation

- **Linting:**
  ```zsh
  uv run pylint code_analysis
  ```
- **Testing:**
  ```zsh
  uv run pytest
  ```
- **Run Analysis:**
  ```zsh
  uv run analyze [DIRECTORY]
  ```
- **Self-Analysis:**
  ```zsh
  # Analyze Mercator's own codebase and generate quality report (standard format)
  python scripts/self_analysis.py

  # Generate LLM-optimized report with XML tags and token efficiency
  python scripts/self_analysis.py --format llm

  # Generate report from existing analysis results
  python scripts/self_analysis.py --skip-analysis --format llm

  # Custom output path
  python scripts/self_analysis.py --output docs/SELF_ANALYSIS.md --format llm
  ```

  **Report Formats:**
  - **Standard**: Human-friendly markdown (~4000+ tokens)
  - **LLM**: Optimized for Claude Code with XML tags (~600-1000 tokens) - includes health score, severity-based issues, and actionable recommendations

---

## Project Structure

- `code_analysis/` - Core package modules
  - `analyzers/` - Language analyzers
    - `csharp.py` - C# analyzer
    - `typescript.py` - TypeScript analyzer with full type system support
    - `typescript_types.py` - TypeScript type extraction utilities
    - `tsx.py` - TSX/JSX analyzer
    - `javascript.py` - JavaScript analyzer with ES2022+ features
    - `python.py` - Python analyzer
    - `ruby.py` - Ruby analyzer with metaprogramming and framework patterns
    - `ruby_metaprogramming_detector.py` - Ruby metaprogramming detection
    - `ruby_decorator_patterns.py` - Rails/RSpec framework pattern detection
  - `language_models/` - TypeScript-specific data models
    - `typescript_models.py` - TypeScriptClassInfo, InterfaceInfo, NamespaceInfo, etc.
  - `metrics/` - Metrics v2.0 system
    - `extractors/` - 20 metric extractors (LOC, complexity, type safety, readability, modern patterns, duplication, etc.)
    - `pipeline.py` - Metric calculation orchestration
    - `registry.py` - Extractor registry with dependency resolution
    - `aggregator.py` - Codebase-level metric aggregation
    - `evaluator.py` - Metric threshold evaluation
  - `extractors/` - Documentation and dependency extractors
    - `dependency_ruby.py` - Ruby dependency extractor (require/gem/include/extend)
    - `refinement_ruby.py` - Ruby refinements extractor
  - `detectors/` - Code smell detectors with AST-based analysis
  - `models.py` - Pydantic models for structured output
  - `core.py` - Core analysis engine with parallel processing
  - `cli.py` - CLI entry point
  - `config.py` - Environment-based configuration
  - `registry.py` - Analyzer registry
- `scripts/` - Utility scripts
  - `self_analysis.py` - Self-analysis script for quality validation
- `analysis_results/` - Output directory for analysis results (configurable)
- `tests/` - Pytest-based tests and fixtures (1,639 test functions with comprehensive coverage)

---

## Extending Mercator

To add support for a new language or analysis type:
1. Implement a new analyzer in `code_analysis/analyzers/`.
2. Register it in `code_analysis/registry.py`.
3. Add or update extractors/metrics as needed.
4. Add tests in `tests/`.

---

## Roadmap
- [x] Complete metrics system v2.0 with all 80+ metrics
- [x] Add self-analysis capability for quality validation
- [x] Enhance code smell detection with AST-based analysis
- [x] Expand JavaScript/TypeScript analyzers to C# quality level
- [x] Expand Ruby analyzer to production-ready status with full feature parity
- [x] Complete documentation extraction v2.0 with structured parsing across all languages
- [x] Implement modern language pattern detection for Python, JavaScript/TypeScript, and Ruby
- [x] Implement dependency health analysis with OSV integration
- [x] Add secret detection with entropy analysis
- [x] Implement test quality metrics with smell detection
- [x] Add SQALE technical debt rating
- [x] Implement behavioral code analysis with git history
- [x] Add SAST integration (Bandit/ESLint)
- [ ] Extend modern pattern detection to C# (records, nullable reference types, init-only properties, file-scoped namespaces)
- [ ] Visualization of dependency graphs
- [ ] MCP Server Support for AI assistant integration
- [ ] Incremental analysis & caching for large codebases
- [ ] Custom rules engine and plugin system

---

## Example Workflow

1. **Install dependencies:**
   ```zsh
   uv sync
   ```
2. **Run analysis:**
   ```zsh
   uv run analyze ./my_project
   ```
3. **View results:**
   - Check the console for a summary and metrics.
   - Inspect the `analysis_results/` directory for per-file and summary JSON outputs.

---

## Contributing

Contributions, bug reports, and feature requests are welcome! Please open an issue or submit a pull request.
