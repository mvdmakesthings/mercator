# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Mercator is a modular, extensible toolkit for analyzing source code repositories using Abstract Syntax Trees (ASTs) powered by Tree-Sitter. It generates actionable code quality metrics and provides deep code structure understanding.

**Primary Language:** Python 3.11.8
**Build Tool:** UV
**Supported Analysis Languages:** C# (full), Python, JavaScript, TypeScript, Ruby, RDL/SSRS (extensible)

## Modernization Implementation Plan Tracking

Mercator is undergoing a comprehensive modernization to add 50+ new metrics across 4 priority levels. Progress is tracked in `MODERNIZATION_IMPLEMENTATION_PLAN.md`.

**IMPORTANT:** When completing any section from the modernization plan:

1. **Update the Progress Tracker** at the top of `MODERNIZATION_IMPLEMENTATION_PLAN.md`
   - Change the checkbox from `[ ]` to `[x]`
   - Update status from 🔲 NOT STARTED to ✅ COMPLETE with date
   - Add implementation details as sub-bullets (extractor name, test count, etc.)
   - Update section counts and overall progress percentage

2. **Implementation Status Indicators:**
   - 🔲 NOT STARTED - No work begun
   - 🔄 IN PROGRESS - Currently being implemented
   - ✅ COMPLETE - Fully implemented, tested, and integrated

3. **Example Update:**
   ```markdown
   - [x] **1.1 Cognitive Complexity** ✅ COMPLETE (2025-01-14)
     - ✅ CognitiveComplexityExtractor implemented
     - ✅ 27 comprehensive tests (100% passing)
     - ✅ Registered in metrics pipeline
     - ✅ Metrics added to metricsConfig.json
     - ✅ Self-analysis validated (codebase avg: 6.07)
   ```

4. **When to Update:**
   - After completing implementation AND tests AND integration
   - After verifying with self-analysis (if applicable)
   - Before moving to the next section

**Current Status:** ✅ Modernization complete - All Priority 1-3 sections (10/10) implemented. Priority 4 deferred.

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

# Skip dependency health analysis (faster, no external API calls)
uv run analyze ./src --skip-dependencies

# Analyze with verbose output
uv run analyze ./src -v      # INFO level
uv run analyze ./src -vv     # DEBUG level
uv run analyze ./src -vvv    # All messages

# Analyze with logging to file
uv run analyze ./src --log-file=analysis.log

# Combine options for fast analysis without dependencies
uv run analyze ./src --skip-dependencies --language python

# Source-Only Analysis (DEFAULT since v2.0) - Automatically excludes tests, infrastructure, build artifacts
uv run analyze ./src                                  # Uses balanced preset (default)
uv run analyze ./src --source-preset strict           # Strict filtering (minimal analysis)
uv run analyze ./src --source-preset permissive       # Light filtering (permissive)

# Show what would be filtered without running analysis
uv run analyze ./src --show-filters

# Use custom configuration file
uv run analyze ./src --source-config .mercatorrc.json

# Analyze ALL files including tests/infrastructure (disable default filtering)
uv run analyze ./src --all-files
```

**Output:** Every analysis automatically generates:
- `analysis_output/summary.json` - Full detailed metrics and per-file results
- `analysis_output/analysis_report.md` - LLM-optimized summary report (NEW)
- `analysis_output/{filename}.json` - Individual file analysis results

### Source-Only Analysis (DEFAULT since v2.0)

**🎉 Source-only filtering is now ENABLED BY DEFAULT!**

Mercator intelligently filters code to analyze only "core source" code, excluding tests, build artifacts, infrastructure, and configuration files. This provides more accurate metrics for production code.

**Quick Start:**
```bash
# Analyze with default filtering (balanced preset)
uv run analyze ./my-project

# Show what would be included/excluded
uv run analyze ./my-project --show-filters

# To analyze EVERYTHING (old behavior):
uv run analyze ./my-project --all-files
```

**Presets:**

- **`balanced`** (recommended): Excludes tests, infrastructure, build outputs, dependencies
- **`strict`**: Minimal analysis - only src/, lib/, app/ directories
- **`permissive`**: Light filtering - only excludes obvious non-source (node_modules, bin, etc.)

**What Gets Excluded by Default:**

| Category | Directories |
|----------|-------------|
| **Tests** | `spec/`, `test/`, `tests/`, `__tests__/`, `*.Tests/` |
| **Build Output** | `bin/`, `obj/`, `dist/`, `build/`, `pkg/` |
| **Dependencies** | `node_modules/`, `vendor/`, `packages/`, `.nuget/` |
| **Infrastructure** | `infrastructure/`, `terraform/`, `.github/` |
| **Database** | `db/`, `migrations/` |
| **Documentation** | `docs/`, `documentation/` |
| **Other** | `public/`, `static/`, `tmp/`, `log/`, `cache/` |

**Language-Specific Filtering:**

- **Ruby**: Includes `lib/`, `app/`, `models/` | Excludes `spec/`
- **JavaScript/TypeScript**: Includes `src/` | Excludes `__tests__/`, `build/`, `dist/`
- **C#**: Includes project directories (*.csproj) | Excludes `*.Tests/`, `*.Infrastructure/`
- **Python**: Includes `src/`, packages with `__init__.py` | Excludes `tests/`

**Custom Configuration (`.mercatorrc.json`):**

Create a `.mercatorrc.json` file in your project root:

```json
{
  "sourceOnly": true,
  "preset": "balanced",
  "includePatterns": ["src/**", "lib/**"],
  "excludePatterns": ["**/*.test.ts"],
  "excludeDirs": ["scripts", "tools"],
  "languageOverrides": {
    "csharp": {
      "excludePatterns": ["*.Tests/**", "*Test*/**"]
    }
  }
}
```

**Example Configurations:**

- `examples/.mercatorrc.strict.json` - Minimal analysis, strict exclusions
- `examples/.mercatorrc.balanced.json` - Recommended defaults
- `examples/.mercatorrc.permissive.json` - Light filtering

**When to Use Each Mode:**

✅ **Default mode (source-only)** - Best for:
- Analyzing production code quality metrics
- Comparing codebases (apples-to-apples comparison)
- Generating metrics for dashboards/reports
- Code review workflows
- CI/CD quality gates

🔧 **All-files mode (--all-files)** - Use when:
- Analyzing test code quality specifically
- Full repository audits required
- Debugging analysis issues
- Migrating from v1.x behavior

**C# Monorepo Detection:**

Mercator automatically detects C# solution monorepos and applies smart filtering:

```
MyProject/
  ├── MyProject.Service/          ✅ Included (core service)
  ├── MyProject.Repository/       ✅ Included (data layer)
  ├── MyProject.Tests/            ❌ Excluded (test project)
  ├── MyProject.Infrastructure/   ❌ Excluded (deployment config)
  └── bin/                        ❌ Excluded (build output)
```

**Example Output:**

```bash
$ uv run analyze ../fidelity-life/flash-flash-uw-worker

Analyzing files: 100%|████████████| 237/237 [00:15<00:00, 15.2 files/s]

===== Analysis Summary =====
✅ Analyzed: 237 source files
❌ Failed: 0 files

⏭️  Excluded: 106 files from analysis
   • 95 files in spec/
   • 8 files in infrastructure/
   • 3 files in bin/

💡 Tip: Use --all-files to analyze everything

⏱️  Total time: 15.2 seconds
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

### Parallel Test Execution

Mercator uses pytest-xdist for parallel test execution to reduce test suite runtime.

```bash
# Run tests in parallel using all CPU cores (default)
uv run pytest

# Run tests on specific number of workers
uv run pytest -n 4

# Run only fast tests (skip slow integration tests)
uv run pytest -m "not slow"

# Run only unit tests
uv run pytest -m unit

# Run only integration tests
uv run pytest -m integration

# Run tests sequentially (disable parallelization)
uv run pytest -n 0

# Parallel execution with verbose output
uv run pytest -v -n auto
```

**Test Markers:**
- `@pytest.mark.slow` - Tests taking >2 seconds (external tools, large files, git ops)
- `@pytest.mark.integration` - Tests interacting with external systems (subprocess, filesystem, git)
- `@pytest.mark.unit` - Fast, isolated unit tests

**Performance:**
- Full test suite (1,997 tests): ~2-4 minutes with parallelization
- Fast tests only (`-m "not slow"`): ~1-2 minutes
- Sequential execution (`-n 0`): ~8-12 minutes

### Linting
```bash
# Lint all code
uv run pylint code_analysis

# Lint specific module
uv run pylint code_analysis/core.py
```

### Self-Analysis

Mercator can analyze its own codebase to validate its analysis capabilities and track code quality metrics. Two report formats are available: **standard** (human-friendly) and **LLM** (optimized for Claude Code and LLM consumption).

**Note:** The LLM-optimized report format (`analysis_report.md`) is now automatically generated for **all analyses** (not just self-analysis). The self-analysis script provides additional context and customization options for analyzing Mercator's own codebase.

```bash
# Run full self-analysis - standard format (analyzes code_analysis/ directory)
python scripts/self_analysis.py

# Generate LLM-optimized report with XML tags and token efficiency
python scripts/self_analysis.py --format llm

# Generate report from existing analysis results
python scripts/self_analysis.py --skip-analysis --format llm

# Custom output path
python scripts/self_analysis.py --output custom_report.md --format llm
```

**What it does:**
- Runs Mercator's analysis on its own `code_analysis/` directory
- Generates comprehensive metrics report in markdown format
- Identifies code smells, complexity hotspots, and long methods
- Provides actionable recommendations for code improvements
- Calculates health score (0-100) and quality grade (A-F)

**When to use it:**
- Before major releases to validate code quality
- After significant refactoring to measure improvements
- To demonstrate Mercator's capabilities on a real codebase
- As a baseline for tracking technical debt over time

**Report Formats:**

**Standard Format** (`SELF_ANALYSIS.md`):
- Traditional markdown report with tables and lists
- Comprehensive details on all files and issues
- Human-friendly presentation
- ~4000+ tokens

**LLM Format** (`SELF_ANALYSIS_LLM.md`) - **NEW**:
- Optimized for Claude Code and LLM consumption
- XML semantic tags (`<analysis_report>`, `<metrics>`, `<issues>`, etc.)
- Health score (0-100) and quality grade (A-F)
- Token-efficient (~600-1000 tokens for executive summary)
- Context-rich metric explanations (what they mean, why they matter)
- Issues grouped by severity (critical, warning, info)
- Actionable recommendations with specific file references
- Progressive disclosure (summary in report, details in JSON)

**LLM Format Benefits:**
- ✅ **Token Efficient:** ~85% reduction in token usage
- ✅ **Structured:** XML tags enable precise parsing by LLMs
- ✅ **Actionable:** Every issue includes specific fix recommendations
- ✅ **Contextual:** Metrics explained, not just listed
- ✅ **Prioritized:** Severity-based organization focuses attention
- ✅ **Scannable:** Visual hierarchy with emojis and status indicators

**Generated Outputs:**
- `SELF_ANALYSIS.md` - Standard format (comprehensive, human-friendly)
- `SELF_ANALYSIS_LLM.md` - LLM format (structured, token-efficient)

See the generated reports for examples:
- [SELF_ANALYSIS.md](../SELF_ANALYSIS.md) - Standard format
- [SELF_ANALYSIS_LLM.md](../SELF_ANALYSIS_LLM.md) - LLM-optimized format

### Batch Analysis

Analyze multiple projects in a directory and generate a consolidated report comparing code quality metrics across all projects.

```bash
# Basic usage - analyzes all subdirectories in ../fidelity-life/
python3 scripts/batch_analysis.py

# Parallel execution for faster analysis
python3 scripts/batch_analysis.py --parallel --max-workers 4

# Resume previous analysis (skip already-analyzed projects)
python3 scripts/batch_analysis.py --resume

# Custom base directory and output file
python3 scripts/batch_analysis.py --base-path ~/projects --output my_report.md

# Include dependency health analysis (slower, requires external APIs)
python3 scripts/batch_analysis.py --include-dependencies

# Verbose output
python3 scripts/batch_analysis.py --verbose
```

**What it does:**
- Discovers all immediate subdirectories in the base path (default: `../fidelity-life/`)
- Runs Mercator analysis on each project sequentially or in parallel
- Tracks successes, failures, and execution times
- Aggregates metrics from all `summary.json` files
- Generates a consolidated markdown report with:
  - Executive summary (total projects, success rate, total time)
  - Project status table with health scores and grades
  - Key metrics dashboard comparing critical metrics across projects
  - Security overview (vulnerabilities, secrets, dependency issues)
  - Technical debt ranking (sorted by SQALE debt ratio)
  - Top issues across all projects
  - Detailed failure logs for any failed analyses

**Generated Output:**
- `batch_analysis_report.md` (configurable via `--output`)
- Each project gets its own `analysis_output/` directory with standard Mercator outputs

**When to use it:**
- Comparing code quality across multiple microservices or projects
- Identifying which projects need immediate attention
- Tracking improvements across your entire codebase portfolio
- Generating executive reports on code quality metrics
- Finding common issues and patterns across projects

**Performance Tips:**
- Use `--parallel` for faster analysis of many projects (4-8 workers recommended)
- Use `--resume` to continue interrupted batch analyses
- Skip dependency analysis with default settings for faster execution
- Each project timeout is 10 minutes; very large projects may need investigation

**Example Output:**
```
🔍 Discovering projects in ../fidelity-life...

Found 15 projects:
  1. flash-flash-uw-worker
  2. flash-upp-website
  ...

🚀 Starting sequential analysis of 15 projects...

[1/15] 📊 Analyzing flash-flash-uw-worker...
✅ Completed: flash-flash-uw-worker (23.4s)

[2/15] 📊 Analyzing flash-upp-website...
✅ Completed: flash-upp-website (18.7s)
...

📝 Generating report...

✅ Batch analysis complete!
📄 Report saved to: batch_analysis_report.md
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
  - All 26 extractors fully migrated to v2.0 architecture
- **Key Benefits**:
  - Type-safe with comprehensive type hints
  - Automatic dependency resolution (e.g., maintainability_index depends on cyclomatic_complexity)
  - Clean separation: no test-specific code in production
- **Migration Status**: ✅ Complete - All 26 extractors migrated, v2.0 architecture fully deployed
- See `docs/metrics_architecture.md` for detailed design documentation

### Documentation Extraction Architecture

#### Overview

Mercator extracts and structures documentation from all supported languages, enabling quantitative analysis of code documentation quality. The system supports multiple documentation formats and creates a unified `StructuredDocumentation` model.

#### Supported Formats by Language

| Language | Format | Tags/Sections Supported |
|----------|--------|------------------------|
| **C#** | XML Comments (`///`) | `<summary>`, `<remarks>`, `<param>`, `<returns>`, `<exception>`, `<example>`, `<seealso>`, `<typeparam>` |
| **JavaScript** | JSDoc (`/** */`) | `@param`, `@returns`, `@throws`, `@deprecated`, `@example`, `@see` |
| **TypeScript** | TSDoc (inherits JSDoc) | Same as JavaScript |
| **Python** | Multiple formats | Google: `Args:`, `Returns:`, `Raises:`<br>NumPy: `Parameters`, `Returns`, `Raises`<br>reST: `:param:`, `:returns:`, `:raises:` |
| **Ruby** | YARD | `@param`, `@return`, `@raise`, `@yield`, `@option` with type hints |

#### Data Models

**Simple Documentation** (`Documentation`):
- `summary`: Short description
- `details`: Optional long description

**Structured Documentation** (`StructuredDocumentation`):
- `summary`: Short description
- `details`: Detailed description
- `parameters`: Dict[str, ParameterDoc] - Parameter name → docs
- `returns`: Optional[ReturnDoc] - Return value documentation
- `exceptions`: List[ExceptionDoc] - Exceptions that can be thrown
- `examples`: List[str] - Code examples
- `deprecated`: Optional[str] - Deprecation message
- `see_also`: List[str] - Related references
- `notes`: Optional[str] - Additional notes
- `since`: Optional[str] - Version introduced
- `authors`: List[str] - Contributors

**Supporting Models**:
- `ParameterDoc`: name, type, description, optional, default
- `ReturnDoc`: type, description
- `ExceptionDoc`: type, description

#### Parser Implementations

**C# XML Parser** (`code_analysis/analyzers/csharp.py`):
- Collects `///` comment blocks
- Parses XML structure with ElementTree
- Extracts nested tags and attributes
- Handles `<typeparam>` for generic types

**JavaScript/TypeScript JSDoc Parser** (`code_analysis/analyzers/javascript.py`):
- Regex-based tag extraction
- Inline type parsing from `{Type}` syntax
- Multi-line tag content handling
- Optional parameter detection (`[name]` or `{Type=}`)

**Python Docstring Parser** (`code_analysis/analyzers/python_docstring_parser.py`):
- Auto-detects format (Google, NumPy, reST, Plain)
- Section-based parsing for Google/NumPy
- Field list parsing for reStructuredText
- Merges with AST type hints (prefers AST types)

**Ruby YARD Parser** (pre-existing in `code_analysis/analyzers/ruby.py`):
- YARD tag parsing with type extraction
- Supports complex types (generics, duck typing)
- `@option` hash parameter documentation

#### Documentation Metrics

The `DocumentationExtractor` (`code_analysis/metrics/extractors/documentation.py`) provides:

1. **documentation_coverage**: `(documented_items / total_items) * 100`
   - Percentage of classes and functions with documentation
2. **documentation_completeness**: `(complete_docs / documented_items) * 100`
   - Percentage with full StructuredDocumentation (params + returns)
3. **undocumented_items**: Total count without documentation
4. **documented_items**: Total count with documentation
5. **total_items**: Total classes + functions
6. **undocumented_public_items**: Public APIs without docs

**Integration**: Runs in metrics pipeline after LOC extractor, aggregates to codebase-level metrics.

#### Usage Example

```python
from code_analysis.analyzers.csharp import CSharpAnalyzer
from code_analysis.models import StructuredDocumentation

# Parse C# file
analyzer = CSharpAnalyzer('file.cs', code)
classes = analyzer.extract_classes(analyzer.ast)

# Access documentation
for cls in classes:
    if isinstance(cls.doc, StructuredDocumentation):
        print(f"Class: {cls.name}")
        print(f"Summary: {cls.doc.summary}")
        print(f"Parameters: {cls.doc.parameters.keys()}")
        for method in cls.methods:
            if method.doc and isinstance(method.doc, StructuredDocumentation):
                print(f"  Method: {method.name}")
                print(f"    Params: {list(method.doc.parameters.keys())}")
                if method.doc.returns:
                    print(f"    Returns: {method.doc.returns.description}")
```

#### Configuration

Documentation metrics thresholds in `metricsConfig.json`:

```json
{
  "documentation_coverage": {
    "min": 80,
    "severity": { "warning": 70, "high": 50, "critical": 30 }
  },
  "documentation_completeness": {
    "min": 70,
    "severity": { "warning": 60, "high": 40, "critical": 20 }
  }
}
```

#### Testing

- **C# XML**: 3 tests in `test_csharp_analyzer.py`
- **JavaScript JSDoc**: 26 tests in `test_javascript_analyzer.py`
- **TypeScript TSDoc**: 61 tests in `test_typescript_analyzer.py`
- **Python Docstrings**: 43 tests (30 unit + 7 integration + 6 existing)
- **Documentation Metrics**: 24 tests in `test_documentation_extractor.py`

**Total**: 157+ tests covering documentation extraction.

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

## Configuration Guide

Mercator's behavior is controlled through command-line arguments, environment variables, configuration files, and the `AnalysisConfig` class. This section provides comprehensive guidance on all configuration options.

### Command-Line Options

Available via `uv run analyze --help`:

```bash
# Basic usage
uv run analyze <directory>              # Analyze directory with defaults

# Language filtering
uv run analyze ./src --language csharp  # Analyze only C# files
uv run analyze ./src --language python  # Analyze only Python files

# Output options
uv run analyze ./src --output-dir=./results  # Custom output directory
uv run analyze ./src --detailed                # Enable detailed output

# Verbosity control
uv run analyze ./src -v                 # INFO level
uv run analyze ./src -vv                # DEBUG level
uv run analyze ./src -vvv               # All messages

# Logging options
uv run analyze ./src --log-file=analysis.log  # Log to file

# Performance tuning
uv run analyze ./src --max-workers=8           # Set worker threads
uv run analyze ./src --chunk-size=200          # Files per batch
```

### Environment Variables

Create a `.env` file in the project root (see `examples/.env.example`):

```bash
# Output directory for analysis results
ANALYSIS_OUTPUT_DIR=analysis_results

# Maximum number of parallel workers (default: CPU count)
MAX_WORKERS=4

# Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL=WARNING

# Cache analysis results to skip re-analyzing unchanged files
CACHE_ANALYSIS=False

# File size threshold for streaming mode (bytes)
STREAMING_THRESHOLD=1048576  # 1MB

# Number of files to process per chunk
CHUNK_SIZE=100

# Path to metrics configuration file
METRICS_CONFIG_PATH=metricsConfig.json

# Use detailed output mode
DETAILED_OUTPUT=False
```

### metricsConfig.json Structure

The `metricsConfig.json` file defines metric thresholds, severity levels, and weights for the overall quality score.

**Location**: Root of repository (configurable via `METRICS_CONFIG_PATH`)

**Schema**: JSON schema available at `metricsConfig.schema.json` for validation

**Structure**:

```json
{
  "metrics": {
    "metric_name": {
      "min": <number>,           // Ideal minimum value
      "max": <number>,           // Ideal maximum value
      "type": <string>,          // "average", "total", or "percentage"
      "severity": {              // Threshold definitions
        "warning": <number | [min, max]>,
        "high": <number | [min, max]>,
        "critical": <number | [min, max]>
      },
      "higherIsBetter": <boolean>,  // Optional: true if higher values are better
      "description": <string>       // Human-readable explanation
    }
  },
  "weights": {
    "metric_name": <number>     // Weight for quality score (0-10 recommended)
  }
}
```

**Metric Types**:
- `"average"`: Average value across all entities (e.g., avg_cyclomatic_complexity)
- `"total"`: Sum of all values (e.g., total_lines)
- `"percentage"`: Ratio expressed as percentage (e.g., comment_density)

**Severity Thresholds**:
- **Single Value**: For metrics where higher is worse (e.g., complexity)
  ```json
  "severity": {
    "warning": 10,
    "high": 20,
    "critical": 50
  }
  ```
- **Range**: For metrics with acceptable ranges (e.g., comment_density)
  ```json
  "severity": {
    "warning": [15, 45],   // Outside 15-45% is warning
    "high": [10, 50],      // Outside 10-50% is high
    "critical": [0, 60]    // Outside 0-60% is critical
  }
  ```

**Higher is Better**: For metrics like `maintainability_index`, set `"higherIsBetter": true` to invert severity logic.

**Example Configurations**:
- `examples/metricsConfig.strict.json` - Strict thresholds for high-quality code
- `examples/metricsConfig.relaxed.json` - Relaxed thresholds for legacy code

**Legacy Metrics Cleanup (v2.1 - 2025-01-16)**:
- **7 phantom/legacy metrics removed** from configuration (never calculated or replaced by better alternatives)
- **Removed:** 2 behavioral metrics (`code_churn`, `lines_added`), 3 test quality metrics (`test_empty_catch`, `test_sleep_statements`, `test_conditional_logic`)
- **Restored (after investigation):** 16 modern pattern metrics that ARE implemented (Python, JS/TS, Ruby language-specific)
- **Migration:** Use `file_churn_6months` instead of `code_churn`, `commits_last_30days` instead of `lines_added`
- See `METRICS_MIGRATION.md` for complete migration guide and correction details

### AnalysisConfig Class

The `AnalysisConfig` dataclass in `code_analysis/config.py` provides programmatic configuration:

```python
from code_analysis.config import AnalysisConfig, get_default_config

# Use default singleton
config = get_default_config()

# Or create custom instance
custom_config = AnalysisConfig(
    max_workers=8,
    chunk_size=200,
    streaming_threshold=5 * 1024 * 1024,  # 5MB
    use_streaming=True,
    detailed_output=False,
    language="csharp",
    output_dir="./my_results",
    log_level="INFO"
)
```

**Available Options**:

- **`max_workers`** (int): Number of parallel worker threads
  - Default: CPU count (or 4 if unable to detect)
  - Tuning: CPU-bound=cpu_count, I/O-bound=cpu_count*2, Memory-constrained=min(cpu_count, 4)

- **`chunk_size`** (int): Number of files to process per batch chunk
  - Default: 100
  - Tuning: Large repos (>10k files)=200-500, Small repos (<1k files)=25-50, Memory-constrained=25

- **`streaming_threshold`** (int): File size threshold (bytes) for streaming mode
  - Default: 1,048,576 (1MB)
  - Tuning: High-memory (32GB+)=5MB, Low-memory (<8GB)=512KB, Minified JS=256KB

- **`use_streaming`** (bool): Enable streaming for large files
  - Default: True

- **`detailed_output`** (bool): Enable detailed output mode
  - Default: False

- **`language`** (str | None): Filter analysis to specific language
  - Options: "csharp", "python", "javascript", "typescript", "ruby"

- **`output_dir`** (str | None): Output directory for results
  - Default: "analysis_results"

- **`output_path`** (str | None): Specific output file path

- **`log_level`** (str | int): Logging level
  - Options: "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
  - Default: logging.WARNING

- **`log_format`** (str): Log message format string

- **`log_date_format`** (str): Log date format string

- **`metrics_config_path`** (str): Path to metricsConfig.json
  - Default: "metricsConfig.json"

### Configuration Tuning Examples

#### Large Repository (10k+ files)

Optimize for throughput on large codebases:

```python
config = AnalysisConfig(
    max_workers=os.cpu_count() * 2,  # Maximize parallelism for I/O-bound work
    chunk_size=500,                   # Process large batches
    streaming_threshold=5 * 1024 * 1024,  # 5MB threshold
    log_level="WARNING"               # Reduce log noise
)
```

Or via environment:
```bash
MAX_WORKERS=16
CHUNK_SIZE=500
STREAMING_THRESHOLD=5242880
LOG_LEVEL=WARNING
```

#### Memory-Constrained Environment

Minimize memory usage:

```python
config = AnalysisConfig(
    max_workers=2,                    # Limit parallel processing
    chunk_size=25,                    # Small batches
    streaming_threshold=512 * 1024,   # 512KB threshold (aggressive streaming)
    use_streaming=True
)
```

Or via environment:
```bash
MAX_WORKERS=2
CHUNK_SIZE=25
STREAMING_THRESHOLD=524288
```

#### Development/Debugging

Maximum verbosity for troubleshooting:

```python
config = AnalysisConfig(
    max_workers=1,              # Single-threaded for easier debugging
    chunk_size=10,              # Small chunks
    log_level="DEBUG",          # Verbose logging
    detailed_output=True
)
```

Or via command-line:
```bash
uv run analyze ./src --max-workers=1 --chunk-size=10 -vv --detailed
```

#### CI/CD Pipeline

Balanced for automated environments:

```python
config = AnalysisConfig(
    max_workers=4,              # Conservative for shared runners
    chunk_size=100,             # Standard batches
    log_level="INFO",           # Informational logging
    output_dir="./ci_results"
)
```

#### Strict Quality Standards

Use strict metrics for new projects:

```bash
# Copy strict configuration
cp examples/metricsConfig.strict.json metricsConfig.json

# Run analysis
uv run analyze ./src
```

Configuration highlights:
- Low complexity thresholds (max avg: 5)
- Short method lengths (max avg: 15)
- High comment requirements (25-35%)
- Zero tolerance for dead code

#### Legacy Codebase

Use relaxed metrics for brownfield projects:

```bash
# Copy relaxed configuration
cp examples/metricsConfig.relaxed.json metricsConfig.json

# Run analysis
uv run analyze ./src
```

Configuration highlights:
- Higher complexity tolerance (max avg: 15)
- Longer method lengths (max avg: 30)
- Flexible comment requirements (10-50%)
- Allows some dead code and duplication

### Schema Validation

Mercator validates `metricsConfig.json` against `metricsConfig.schema.json` automatically when the `jsonschema` package is installed. Validation errors provide helpful messages indicating the exact location and nature of configuration problems.

**Install jsonschema**:
```bash
uv sync  # Included in dependencies
```

**Validation behavior**:
- Automatically performed when loading metrics config
- Raises `ConfigurationError` with detailed error messages on validation failure
- Gracefully skips validation if jsonschema is unavailable (logs warning)
- Validates metric structure, types, severity definitions, and weights

**Example validation error**:
```
ConfigurationError: Invalid metrics configuration at 'metrics -> avg_cyclomatic_complexity -> type':
'total' is not one of ['average', 'total', 'percentage']
Schema path: properties -> metrics -> patternProperties -> .* -> properties -> type -> enum
```

## Key Metrics Explained

### Technical Debt Ratio (SQALE)

The **SQALE Technical Debt Ratio** measures the cost to fix all code quality issues as a percentage of the original development cost. This metric answers: "How much effort to fix issues vs. how much effort to write the code?"

**Formula:**
```
Technical Debt Ratio = (Total Remediation Minutes / Development Cost Minutes) × 100%
```

**Components:**
- **Total Remediation Minutes**: Time to fix all detected issues (complexity, documentation, code smells)
- **Development Cost Minutes**: Estimated time to write the code initially
  - Calculated as: `SLOC × 0.06 minutes/line` (SQALE industry standard)
  - Uses SLOC (source lines of code) excluding comments and blank lines

**Rating Scale:**
- **A (≤5%)**: Excellent - minimal technical debt
- **B (6-10%)**: Good - manageable debt
- **C (11-20%)**: Fair - some attention needed
- **D (21-50%)**: Poor - significant refactoring required
- **E (>50%)**: Critical - major quality issues

**Example:**
A 10,000 SLOC project with poor documentation (1,500 undocumented items):
- Development Cost: 10,000 × 0.06 = 600 minutes
- Technical Debt: 1,500 items × 15 min = 22,500 minutes (documentation) + other issues
- Debt Ratio: (22,500 / 600) × 100 = 3,750% (Rating: E)

**Important Notes:**
- **Can exceed 100%**: A 200% ratio means fixing issues takes 2× longer than writing the code initially
- **High values are legitimate**: Codebases with poor documentation coverage (e.g., 8-10%) legitimately have high debt ratios (1,000%+)
- **Documentation dominates**: Each undocumented public item adds 15 minutes (major severity). Projects with thousands of undocumented items accumulate massive debt.
- **Fixed in 2025-01**: Now uses SLOC (not LOC) for more accurate development cost calculation

### Code Duplication Ratio

The **Code Duplication Ratio** measures how much code is duplicated across the codebase.

**Formula:**
```
Code Duplication Ratio = (Duplicated Lines / Total LOC) × 100%
```

**Components:**
- **Duplicated Lines**: Count of ALL instances of duplicated code (not unique)
  - If a 100-line block appears 3 times, that's 300 duplicated lines
- **Total LOC**: Total lines of code including comments and blank lines

**Industry Standards:**
- **Excellent**: < 3% duplication
- **Good**: 3-5% duplication
- **Acceptable**: 5-10% duplication
- **Action Needed**: 10-20% duplication
- **Critical**: > 20% duplication

**Why Use LOC (not SLOC)?**
- Duplicated lines counts **all instances** of duplicated code
- Using SLOC (unique source lines) as denominator can cause >100% duplication when many copies exist
- Using LOC (total lines) keeps the ratio in 0-100% range and is mathematically consistent

**Example:**
Project with 10,000 LOC where a 1,000-line module is duplicated 3 times:
- Duplicated Lines: 3,000 (all 3 instances counted)
- Total LOC: 10,000
- Duplication Ratio: (3,000 / 10,000) × 100 = 30% (Action Needed)

**Important Notes:**
- **Capped at 100%**: Validation ensures percentage never exceeds 100%
- **High values indicate**: Code reuse opportunities, lack of abstraction, copy-paste programming
- **Fixed in 2025-01**: Now uses LOC (not SLOC) as denominator to prevent >100% values

#### Duplication Detection Algorithm

Mercator uses a **token-based clone detection** algorithm (Rabin-Karp rolling hash) with AST-aware filtering to identify code duplicates while minimizing false positives.

**Algorithm Steps:**

1. **AST Filtering** (NEW in 2025-01): Skip structural code that creates false positives
   - Import/require statements (all languages)
   - Type definitions (TypeScript interfaces, type aliases)
   - Field/property declarations (Pydantic models, data classes)
   - Enum definitions
   - Package/namespace declarations

2. **Tokenization**: Traverse AST and normalize tokens
   - Identifiers → "ID" (detects renamed variables - Type 2 clones)
   - Literals → "LIT"
   - Operators/keywords → kept as-is

3. **Rolling Hash**: Use sliding window to detect duplicate sequences
   - Window size: **MIN_CLONE_TOKENS = 50** (updated from 30)
   - Hash each sequence and track positions
   - Find sequences with 2+ occurrences

4. **Calculate Metrics**: Convert tokens to lines
   - Approximate 3 tokens per line
   - Calculate duplication ratio as percentage

**Improvements in 2025-01:**

**Phase 1: Universal AST Filtering**
- **AST-Aware Filtering**: Skip 33 structural node types across all languages
  - Imports/exports (10 types): `import_statement`, `import_from_statement`, `using_directive`, `require`, `export_statement`, etc.
  - Type definitions (5 types): `interface_declaration`, `type_alias_declaration`, `type_annotation`, etc.
  - Field/property declarations (4 types): `field_declaration`, `property_declaration`, etc.
  - Decorators (2 types): `decorator`, `decorated_definition` (Python @property, TypeScript @Component)
  - Attributes (3 types): `attribute`, `attribute_list` (C# [JsonProperty], [Serializable])
  - Events (2 types): `event_declaration` (C# event handlers)
  - JSX/TSX (3 types): `jsx_element`, `jsx_self_closing_element`, `jsx_fragment`
  - Enums (2 types): `enum_declaration`, `enum_member`
  - Namespaces (2 types): `package_declaration`, `namespace_declaration`

**Phase 2: Language-Specific Boilerplate Filtering**
- **Python**: Filter magic methods (`__init__`, `__eq__`, `__str__`, `__repr__`, etc.)
- **Ruby**: Filter `attr_accessor`/`attr_reader`/`attr_writer` metaprogramming declarations
- **Ruby**: Filter module mixins (`include`, `extend`, `prepend`)

**Threshold & Standards:**
- **Increased Threshold**: MIN_CLONE_TOKENS raised from 30 → 50 to align with modern standards
- **Industry Alignment**: Now matches jscpd (50 tokens) and approaches PMD CPD / SonarQube (100 tokens)

**Proven Results:**
- **Phase 1 Impact**: 87.92% → 53.29% (34.63 PP reduction, 39.4% improvement)
- **Phase 2 Impact**: 53.29% → 41.18% (12.11 PP reduction, 22.7% improvement)
- **Total Improvement**: 87.92% → 41.18% (46.74 PP reduction, **53.1% improvement**)
- **Test Coverage**: 48 comprehensive tests validating filtering behavior

**Why AST Filtering Matters:**

Sequential import statements, field declarations, and type definitions normalize to identical token sequences, causing massive false positives:

```python
# Before filtering: Flagged as 97.3% duplicated (false positive)
from models import UserInfo
from models import OrderInfo
from models import ProductInfo
# ... 10 more imports

# After filtering: Imports skipped, 0% duplication (correct)
```

**Clone Types Detected:**
- **Type 1**: Exact duplicates (identical code)
- **Type 2**: Renamed clones (same structure, different variable names)

**Comparison with Industry Tools:**

| Tool | Threshold | Languages | AST Filtering |
|------|-----------|-----------|---------------|
| **Mercator** | 50 tokens | 5 (Python, JS/TS, C#, Ruby) | ✅ Yes |
| jscpd | 50 tokens | 170+ | ❌ No |
| PMD CPD | 100 tokens | Java, JS, others | ⚠️ Partial |
| SonarQube | 100 tokens | 25+ | ✅ Yes |

**Configuration:**

Duplication thresholds are defined in `metricsConfig.json`:
```json
{
  "duplication_ratio": {
    "max": 5,
    "type": "percentage",
    "severity": {
      "warning": 10,
      "high": 20,
      "critical": 30
    }
  }
}
```

**References:**
- Roy, C. K., & Cordy, J. R. (2007). A survey on software clone detection research. Queen's School of Computing TR, 541(115), 64-68.

### Code Readability Metrics

Mercator provides comprehensive **readability metrics** designed for modern codebases. Unlike legacy metrics from the 1990s, these metrics are actionable, language-aware, and reward modern best practices.

**Why Readability Matters:**
- Directly impacts maintainability, onboarding, and collaboration
- Measurable through specific, actionable aspects of code quality
- Modern metrics designed for type-annotated, well-documented code

**Primary Readability Metrics:**

1. **Identifier Quality Score** (0-100, higher is better)
   - Evaluates naming conventions and patterns
   - Penalizes abbreviations (usr, btn, cfg, tmp)
   - Rewards appropriate length (4-20 characters ideal)
   - Enforces language conventions (PascalCase for classes, camelCase/snake_case for methods)
   - **Threshold**: 70+ (good), 50-70 (needs improvement), <50 (poor)

2. **F-string Usage Percent** (0-100%, higher is better)
   - Python: f-strings vs `.format()` vs `%` formatting
   - JavaScript/TypeScript: template literals vs string concatenation
   - Ruby: string interpolation vs concatenation
   - **Threshold**: 80%+ (modern), 60-80% (good), <60% (needs migration)

3. **TODO Comment Ratio** (0-100%, lower is better)
   - Percentage of comments that are TODO/FIXME/HACK markers
   - High ratios indicate technical debt accumulation
   - **Threshold**: <10% (healthy), 10-20% (monitor), >20% (action needed)

4. **Commented Code Lines** (count, lower is better)
   - Detects commented-out code (dead code in comments)
   - Should be removed in favor of version control
   - **Threshold**: 0 (ideal), <5 (acceptable), >10 (cleanup needed)

**How to Use Readability Metrics:**
- ✅ Set concrete targets (e.g., "90+ identifier quality score")
- ✅ Track improvement trends (e.g., f-string migration progress)
- ✅ Use in code reviews ("function names should be descriptive, not abbreviations")
- ✅ Language-specific: metrics adapt to Python, JS/TS, C#, Ruby conventions

**Recommended Actions by Metric:**
- **Low Identifier Quality (<70)**: Rename variables/functions, avoid abbreviations
- **Low F-string Usage (<80%)**: Migrate to modern string formatting
- **High TODO Ratio (>10%)**: Address technical debt, convert TODOs to issues
- **High Commented Code (>5 lines)**: Remove dead code, trust version control

**Additional Maintainability Metrics:**
- **Cyclomatic Complexity**: Refactor complex functions (keep <10)
- **Cognitive Complexity**: Reduce mental overhead (keep <10)
- **Method Length**: Break down long methods (keep <20 lines)
- **Comment Density**: Balance code and documentation (20-40%)
- **Code Smells**: Fix specific anti-patterns flagged by analysis

## Adding a New Language

1. Create analyzer in `code_analysis/analyzers/{language}.py`:
   - Inherit from `BaseAnalyzer`
   - Implement required methods
   - For Tree-sitter languages: use standard AST parsing
   - For XML-based languages (like RDL): override `parser` and `ast` properties
2. Register in `code_analysis/analyzers/registry.py`:
   ```python
   AnalyzerRegistry.register("newlang", NewLangAnalyzer)
   ```
3. Add language patterns to `code_analysis/language_detection.py`:
   - Add to `VALID_LANGUAGES` frozenset
   - Add extension mapping to `EXTENSION_TO_LANGUAGE`
4. Add tests in `tests/analyzers/test_{language}_analyzer.py`
5. Add test sample files in `tests/code_samples/test_quality/`
6. Update `CLAUDE.md` to document the new language support

### Example: RDL/SSRS Support

RDL (Report Definition Language) files are XML-based SSRS reports. The RDL analyzer:
- Parses XML using ElementTree instead of Tree-sitter
- Maps reports to "classes" and datasets to "functions"
- Extracts data sources as dependencies
- Analyzes embedded SQL queries and stored procedure calls
- Counts report parameters and VB expressions

See `code_analysis/analyzers/rdl.py` for implementation details.

## Output Structure

Results written to `analysis_output/` (configurable via `--output-dir`):

### Generated Files

1. **`summary.json`** - Aggregated codebase metrics
   - Complete analysis data in structured JSON format
   - Includes all per-file results and codebase-level metrics
   - Machine-readable format for downstream processing

2. **`analysis_report.md`** - LLM-optimized summary report (NEW)
   - Token-efficient markdown with XML semantic tags
   - Health score (0-100) and quality grade (A-F)
   - Top priority issues and actionable recommendations
   - Categorized metrics with status indicators (✅/⚠️/❌)
   - Context-rich explanations (what metrics mean, why they matter)
   - References `summary.json` for full details
   - Same format as `SELF_ANALYSIS_LLM.md` for consistency
   - Optimized for Claude Code and other LLM tools (~85% smaller than traditional reports)

3. **`{filename}.json`** - Per-file detailed results
   - Individual file analysis with classes, methods, fields
   - Dependencies (internal/external)
   - Per-method metrics (complexity, length, etc.)
   - Code smells detected
   - Any errors encountered

### Report Format Benefits

The **LLM-optimized report** (`analysis_report.md`) provides:
- ✅ **Token Efficient:** ~600-1000 tokens for executive summary
- ✅ **Structured:** XML tags enable precise parsing by LLMs
- ✅ **Actionable:** Every issue includes specific fix recommendations
- ✅ **Contextual:** Metrics explained, not just listed
- ✅ **Prioritized:** Severity-based organization focuses attention
- ✅ **Scannable:** Visual hierarchy with emojis and status indicators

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
- Metrics system tests in `tests/metrics/`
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
