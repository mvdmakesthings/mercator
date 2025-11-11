# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Mercator is a modular, extensible toolkit for analyzing source code repositories using Abstract Syntax Trees (ASTs) powered by Tree-Sitter. It generates actionable code quality metrics and provides deep code structure understanding.

**Primary Language:** Python 3.11.8
**Build Tool:** UV
**Supported Analysis Languages:** C# (full), Python, JavaScript, TypeScript, Ruby (extensible)

## Essential Commands

### Environment Setup
```bash
# Install dependencies
uv sync

# Verify installation
python --version  # Should be 3.11.8
uv run pytest
```

### Running Analysis
```bash
# Analyze a directory (basic)
uv run analyze ./path/to/code

# Analyze with language filter
uv run analyze ./src --language csharp

# Analyze with verbose output
uv run analyze ./src -v      # INFO level
uv run analyze ./src -vv     # DEBUG level
uv run analyze ./src -vvv    # All messages

# Analyze with logging to file
uv run analyze ./src --log-file=analysis.log
```

### Testing
```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_core.py

# Run specific test class or method
uv run pytest tests/test_core.py::TestClassName::test_method_name

# Run with verbose output
uv run pytest -v

# Run with coverage
uv run pytest --cov=code_analysis
```

### Linting
```bash
# Lint all code
uv run pylint code_analysis

# Lint specific module
uv run pylint code_analysis/core.py
```

## Architecture

### High-Level Design

Mercator follows a **plugin/registry pattern** with clear separation of concerns:

1. **Entry Point (CLI)** → 2. **Core Analysis Engine** → 3. **Analyzer Registry** → 4. **Language-Specific Analyzers** → 5. **Metrics Extractors** → 6. **Output Models**

#### Core Components

**`code_analysis/core.py`** - Central orchestration layer
- `analyze_files()`: Main entry point for batch analysis with parallel execution
- `analyze_file()`: Single file analysis with streaming support for large files
- `AnalysisContext`: Configuration and state management for analysis runs
- Handles threading, chunked processing, and .gitignore filtering

**`code_analysis/registry.py`** - Analyzer registry pattern
- Maps language names to analyzer classes
- Supports multiple language aliases (e.g., "csharp" and "c_sharp")
- To add a new language: implement analyzer → register in this file

**`code_analysis/analyzers/base.py`** - Base analyzer abstraction
- `BaseAnalyzer`: Abstract base class defining the analyzer interface
- Provides common AST traversal utilities via Tree-sitter
- Subclasses implement language-specific extraction methods:
  - `get_language()` - returns language identifier
  - `get_class_node_types()` - returns AST node types for classes
  - `extract_classes()` - extracts class information
  - `extract_functions()` - extracts function information
  - `extract_dependencies()` - extracts dependencies

**Language-Specific Analyzers** (`code_analysis/analyzers/{language}.py`)
- Each language has a dedicated analyzer (CSharpAnalyzer, PythonAnalyzer, etc.)
- Override base methods to handle language-specific syntax
- Example: `CSharpAnalyzer` handles namespaces, properties, attributes, access modifiers

**Metrics System** (`code_analysis/metrics/`) - **NEW ARCHITECTURE (v2.0)**
- Complete redesign using plugin/registry pattern with Protocol-based interfaces
- **MetricsPipeline**: Orchestrates metric calculation with dependency resolution
- **MetricsRegistry**: Manages metric extractors, validates dependencies
- **MetricEvaluator**: Evaluates metrics against thresholds from `metricsConfig.json`
- **MetricsAggregator**: Consolidates file-level → codebase-level metrics
- **Extractors** (`code_analysis/metrics/extractors/`):
  - `loc.py` - Lines of code metrics (completed)
  - `cyclomatic.py` - Cyclomatic complexity (completed)
  - Additional extractors to be migrated from old system
- **Key Benefits**:
  - Type-safe with comprehensive type hints
  - Automatic dependency resolution (e.g., maintainability_index depends on cyclomatic_complexity)
  - Graceful fallback to old system if new system unavailable
  - Clean separation: no test-specific code in production
- **Migration Status**: Core infrastructure complete, 2 extractors refactored, integration layer active
- See `docs/metrics_architecture.md` for detailed design documentation

**Legacy Metrics** (`code_analysis/extractors/metrics_extractors/`) - **DEPRECATED**
- Old metrics system still available as fallback
- Contains test-specific hacks and regex-based parsing (code smell)
- Will be phased out as extractors are migrated to new system

**Data Models** (`code_analysis/models.py`)
- Pydantic models ensure structured, validated output:
  - `FileAnalysisResult` - per-file analysis results
  - `ClassInfo` - class metadata and methods
  - `FunctionInfo` - function/method details with metrics
  - `AnalysisSummary` - aggregated codebase metrics
- All results serialize to JSON for downstream consumption

### Analysis Flow

1. **File Discovery**: `core.py` scans directory using glob patterns from `language_detection.py`
2. **Filtering**: Files filtered by .gitignore patterns and language (if specified)
3. **Chunked Processing**: Large repositories processed in chunks to manage memory
4. **Parallel Analysis**: ThreadPoolExecutor distributes files across workers
5. **Per-File Analysis**:
   - Detect language → Get analyzer from registry
   - Parse code with Tree-sitter → Build AST
   - Extract classes, functions, dependencies
   - Calculate metrics using specialized extractors
   - Detect code smells
6. **Aggregation**: Results combined into codebase-level metrics
7. **Output**: Write JSON per file (optional) + summary JSON + console display

### Key Design Patterns

**Registry Pattern** - Extensible language support without modifying core code
**Strategy Pattern** - Metrics extractors are interchangeable strategies
**Streaming I/O** - Large files (>1MB) processed in chunks to avoid memory issues
**Protocol/Interface** - `AnalyzerInterface` defines contract for analyzers
**Configuration as Code** - `metricsConfig.json` externalizes metric thresholds

## Configuration

All configuration managed via environment variables or `.env` file (see `code_analysis/config.py`):

```bash
ANALYSIS_OUTPUT_DIR=analysis_results  # Output directory
MAX_WORKERS=4                         # Parallel workers
LOG_LEVEL=WARNING                     # Logging level
CACHE_ANALYSIS=True                   # Skip re-analyzing files
```

**Metrics Configuration**: `metricsConfig.json` defines:
- Metric min/max bounds
- Severity thresholds (warning/high/critical)
- Metric types (average/total/percentage)
- Weights for overall quality score

## Adding a New Language

1. Create analyzer in `code_analysis/analyzers/{language}.py`:
   - Inherit from `BaseAnalyzer`
   - Implement required methods
2. Register in `code_analysis/registry.py`:
   ```python
   AnalyzerRegistry.register("newlang", NewLangAnalyzer)
   ```
3. Add language patterns to `code_analysis/language_detection.py`
4. Add tests in `tests/analyzers/test_{language}_analyzer.py`

## Output Structure

Results written to `analysis_results/` (configurable):
- `{filename}.json` - Per-file detailed results
- `summary.json` - Aggregated codebase metrics

Each file result includes:
- Extracted classes, methods, fields
- Dependencies (internal/external)
- Per-method metrics (complexity, length, etc.)
- Code smells detected
- Any errors encountered

## Important Notes

- **Tree-sitter Parsers**: Language parsers installed via UV dependencies (e.g., `tree-sitter-c-sharp`)
- **Streaming Mode**: Automatically enabled for files >1MB to prevent memory issues
- **.gitignore Handling**: Mercator respects .gitignore by default
- **Resumable Analysis**: Set `CACHE_ANALYSIS=True` to skip already-analyzed files (checks output dir)
- **Progress Reporting**: Uses tqdm when available; falls back to simple progress bar
- **Error Handling**: Analysis continues even if individual files fail; errors collected in summary

## Testing Philosophy

- Unit tests for each analyzer in `tests/analyzers/`
- Integration tests in `tests/test_core.py`
- Metrics extractor tests in `tests/extractors/metrics_extractors/`
- Sample code fixtures in `tests/code_samples/`
- Use pytest fixtures for reusable test data

## Common Pitfalls

1. **Adding new metrics**: Must update both extractor and `metricsConfig.json`
2. **AST node types**: Different across languages; always check Tree-sitter grammar
3. **Namespace handling**: Language-specific (e.g., C# has explicit namespaces, Python uses modules)
4. **Memory issues**: Enable streaming for large codebases or increase chunk size
5. **Parallel analysis**: Be mindful of shared state; analyzers should be stateless per-file

## Understanding "Dead Code" Warnings in Registry Patterns

When running Mercator on its own codebase, you may see warnings about "dead methods" that are actually used. This is a known limitation of static analysis when dealing with **registry patterns**.

### Why Registry Methods Appear as Dead Code

The codebase uses registry patterns in two key locations:
- **`code_analysis/registry.py`**: AnalyzerRegistry for language analyzers
- **`code_analysis/metrics/registry.py`**: MetricsRegistry for metric extractors

Registry methods appear unused because:

1. **Module-level Initialization**: Methods like `register()` are called at module import time:
   ```python
   # Lines 38-43 in registry.py
   AnalyzerRegistry.register("python", PythonAnalyzer)
   AnalyzerRegistry.register("javascript", JavaScriptAnalyzer)
   ```
   Static call graphs don't capture module-level code execution.

2. **Dynamic Dictionary Lookups**: Methods like `get()` and `get_all()` are accessed through dictionary patterns:
   ```python
   # Dynamic lookup in core.py
   analyzer_class = AnalyzerRegistry.get_analyzer(language)
   ```
   Static analysis can't trace runtime dictionary access.

3. **Test Code Usage**: Many registry methods (`.clear()`, `.unregister()`, `.has()`) are primarily used in test fixtures and aren't visible to production code analysis.

4. **Property Decorators**: `@property` methods like `BaseAnalyzer.ast` are accessed as attributes, not method calls, so they don't appear in call graphs.

5. **Abstract Method Definitions**: Abstract methods in ABC classes are flagged as unused, but their concrete implementations are actually called.

### Why This is Acceptable

These "false positive" dead code warnings are intentional and beneficial:
- **Public API Surface**: Registry methods form the public API for extensibility
- **Test Interfaces**: Methods like `.clear()` are essential for test isolation
- **Plugin Architecture**: The registry pattern enables adding new analyzers/metrics without modifying core code

### How to Verify Usage

If uncertain whether a method is truly unused:
```bash
# Search for usage across the codebase
grep -r "method_name" code_analysis/ tests/
```

For registry methods specifically, check:
- Module-level initialization code (bottom of registry files)
- Test files in `tests/` directory
- Usage in `core.py`, `pipeline.py`, and analyzer base classes
