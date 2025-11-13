# Mercator - Code Analysis Toolkit

Mercator is a modular, extensible toolkit for analyzing source code repositories using Abstract Syntax Trees (ASTs) powered by Tree-Sitter. It is designed to generate actionable code quality metrics and code structure understanding.

---

## Features

- **Dependency Graphs:** Analyze and represent dependencies between modules, classes, and functions, including attempts to resolve external dependencies.
- **Documentation Extraction:** Extract docstrings, comments, and documentation blocks.
- **Class/Function Extraction:** Identify and extract classes, functions, and their signatures.
- **Comprehensive Metrics (42 total):** Calculate LOC, cyclomatic complexity, maintainability index, Halstead metrics, LCOM, RFC, CBO, inheritance depth, nesting depth, method length, comment density, API surface area, fan-in/fan-out, code duplication, dead code detection, and more using the new v2.0 architecture.
- **Code Smells:** Detect common code smells (e.g., long methods, large classes, dead code).
- **Parallel Analysis:** Analyze files in parallel for speed.
- **Structured Output:** All results are structured as Pydantic models and serialized to JSON.
- **CLI and Module Support:** Use as a standalone CLI or import as a Python module.
- **Extensible:** Plugin/registry pattern for analyzers and extractors.
- **Configurable:** Configure via environment variables.
- **Structured Logging:** Uses Python logging best practices.
- **Resumable:** Skips already-analyzed files for efficient re-runs.

## Supported Languages

- C# (full support)
- Python, JavaScript, TypeScript, Ruby (extensible, see roadmap)

---

## Current Status

Mercator is actively being developed. Here's an honest assessment of what works today:

### ✅ Production Ready
- **Core Analysis Engine**: Parallel processing, chunked file handling, .gitignore filtering
- **C# Analyzer**: Comprehensive extraction of classes, methods, properties, namespaces, dependencies, access modifiers
- **Python Analyzer**: Robust class/function extraction with decorator support
- **Data Models**: Complete Pydantic models for structured JSON output
- **CLI**: Fully functional with progress reporting, verbosity levels, and file logging
- **Test Coverage**: 465 tests passing, 83% code coverage

### ✅ Recently Completed
- **Metrics System v2.0**: Complete rewrite finished - all 42 metrics migrated!
  - ✅ **16 Extractors**: LOC, Cyclomatic Complexity, Maintainability Index, Method Length, Comment Density, API Surface, Nesting Depth, CBO, RFC, LCOM, Inheritance, Halstead, Call Graph, Fan In/Out, Duplication, Dead Code
  - ✅ **Clean Architecture**: Protocol-based extractors with automatic dependency resolution
  - ✅ **Type-Safe**: Comprehensive type hints throughout
  - ✅ **Well-Tested**: 465 tests passing, 83% coverage
  - ✅ **Legacy System Removed**: Clean codebase with no technical debt

### 🚧 In Progress
- **JavaScript/TypeScript Analyzers**: Basic extraction working, expanding to C# quality level
- **Ruby Analyzer**: Basic functionality implemented, enhancements planned
- **Code Smell Detection**: Core infrastructure present, expanding detection rules
- **Documentation Extraction**: Basic docstring parsing working, improving comprehensiveness

### 📋 Planned
- **Dependency Graph Visualization**: Data extraction complete, visualization layer planned
- **External Dependency Resolution**: Per-language package manager integration
- **Advanced Code Smells**: Feature envy, data clumps, god objects
- **REST/gRPC API**: Service layer for CI/CD integration
- **Custom Rules Engine**: User-defined analysis rules and plugins
- **Performance Optimizations**: Profiling and optimization for large codebases (>100k LOC)

### Feature Matrix

| Feature | Status | Notes |
|---------|--------|-------|
| C# Analysis | ✅ Production | Complete class/method/dependency extraction |
| Python Analysis | ✅ Production | Robust with decorator support |
| JavaScript Analysis | 🚧 Beta | Basic extraction, expanding |
| TypeScript Analysis | 🚧 Beta | Basic extraction, expanding |
| Ruby Analysis | 🚧 Alpha | Basic functionality |
| All Metrics (42) | ✅ Production | Complete v2.0 system with 16 extractors (LOC, Complexity, Maintainability, Method Length, Comment Density, API Surface, Nesting, CBO, RFC, LCOM, Inheritance, Halstead, Call Graph, Fan In/Out, Duplication, Dead Code) |
| Code Smells | 🚧 Beta | Long methods, large classes working |
| Dependency Extraction | ✅ Production | Internal dependencies extracted |
| External Deps Resolution | 📋 Planned | Partial implementation |
| Parallel Processing | ✅ Production | ThreadPoolExecutor with configurable workers |
| JSON Output | ✅ Production | Per-file + summary, Pydantic validated |
| CLI | ✅ Production | Full-featured with logging and progress |
| Python API | ✅ Production | Import and use programmatically |
| Documentation Extraction | 🚧 Beta | Basic docstring parsing |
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
- `--language`: Only analyze files of this language (e.g. `csharp`)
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
    language="csharp",           # Optional: filter by language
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

---

## Project Structure

- `code_analysis/` - Core package modules
  - `analyzers/` - Language analyzers (e.g., CSharpAnalyzer, PythonAnalyzer)
  - `metrics/` - Metrics v2.0 system
    - `extractors/` - 16 metric extractors (LOC, complexity, duplication, etc.)
    - `pipeline.py` - Metric calculation orchestration
    - `registry.py` - Extractor registry with dependency resolution
    - `aggregator.py` - Codebase-level metric aggregation
    - `evaluator.py` - Metric threshold evaluation
  - `extractors/` - Documentation and dependency extractors
  - `detectors/` - Code smell detectors
  - `models.py` - Pydantic models for structured output
  - `core.py` - Core analysis engine with parallel processing
  - `cli.py` - CLI entry point
  - `config.py` - Environment-based configuration
  - `registry.py` - Analyzer registry
- `analysis_results/` - Output directory for analysis results (configurable)
- `tests/` - Pytest-based tests and fixtures (465 tests, 83% coverage)

---

## Extending Mercator

To add support for a new language or analysis type:
1. Implement a new analyzer in `code_analysis/analyzers/`.
2. Register it in `code_analysis/registry.py`.
3. Add or update extractors/metrics as needed.
4. Add tests in `tests/`.

---

## Roadmap
- [ ] Add analyzers for Python, JavaScript, TypeScript, and Ruby
- [ ] Visualization of dependency graphs
- [ ] REST/gRPC API integration
- [ ] Incremental analysis & caching
- [ ] Custom rules/plugins

---

## License

2025 Vericity, All Rights Reserved.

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
