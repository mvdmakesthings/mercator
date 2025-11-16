# Mercator User Guide

**Version:** 2.0
**Last Updated:** 2025-11-14

---

## Table of Contents

1. [Introduction](#introduction)
2. [Installation & Setup](#installation--setup)
3. [Your First Analysis](#your-first-analysis)
4. [Basic Usage](#basic-usage)
5. [Understanding Results](#understanding-results)
6. [Configuration Tutorial](#configuration-tutorial)
7. [Performance Tuning](#performance-tuning)
8. [Common Tasks](#common-tasks)
9. [Troubleshooting](#troubleshooting)

---

## Introduction

### What is Mercator?

Mercator is a comprehensive code analysis toolkit that helps developers understand, measure, and improve their code quality. It analyzes your source code using Abstract Syntax Trees (ASTs) to provide deep insights into code structure, quality metrics, and potential issues.

**What problems does Mercator solve?**

- **Code Quality Assessment**: Get objective measurements of code complexity, maintainability, and readability
- **Technical Debt Tracking**: Identify code smells, overly complex functions, and areas needing refactoring
- **Documentation Coverage**: Measure how well your code is documented
- **Security Analysis**: Detect security vulnerabilities, exposed secrets, and risky patterns
- **Dependency Health**: Track outdated and vulnerable dependencies
- **Modernization Tracking**: Monitor adoption of modern language features and best practices

### Who Should Use This Guide?

This guide is for developers who want to:
- Analyze their codebase for quality insights
- Track code metrics over time
- Identify refactoring opportunities
- Enforce quality standards in CI/CD pipelines
- Generate code quality reports

### Quick Feature Overview

- **111 Metrics**: From simple LOC counts to advanced maintainability indices
- **5 Languages**: C#, JavaScript, TypeScript (including TSX), Python, and Ruby
- **Parallel Processing**: Fast analysis of large codebases
- **Structured Output**: JSON results for easy integration with other tools
- **Configurable Thresholds**: Customize what "good" and "bad" mean for your project
- **Self-Documenting**: Generate comprehensive quality reports

---

## Installation & Setup

### Prerequisites

Before installing Mercator, ensure you have:

1. **Python 3.11.8** (required)
2. **UV** (Python package manager)
3. **Git** (for installation from repository)

### Step-by-Step Installation

#### 1. Install Python 3.11.8

**Using pyenv (recommended):**
```bash
# Install pyenv if you don't have it
curl https://pyenv.run | bash

# Install Python 3.11.8
pyenv install 3.11.8

# Set it as the local version for the project
cd /path/to/mercator
pyenv local 3.11.8

# Verify
python --version
# Should output: Python 3.11.8
```

**Alternative methods:**
- Download from [python.org](https://www.python.org/downloads/)
- Use your OS package manager (apt, brew, etc.)

#### 2. Install UV

UV is a fast Python package installer that Mercator uses for dependency management.

**macOS/Linux (recommended):**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Via pip:**
```bash
pip install uv
```

**Via Homebrew (macOS):**
```bash
brew install uv
```

**Verify installation:**
```bash
uv --version
```

#### 3. Clone and Install Mercator

```bash
# Clone the repository
git clone https://github.com/yourusername/mercator.git
cd mercator

# Install dependencies
uv sync
```

The `uv sync` command will:
- Create a virtual environment
- Install all required dependencies
- Set up development tools (if you cloned the repo)

#### 4. Verify Installation

```bash
# Check Python version
python --version

# Run tests to ensure everything works
uv run pytest

# Try the CLI
uv run analyze --help
```

If all commands run without errors, you're ready to use Mercator!

### Troubleshooting Common Installation Issues

**Problem: `python --version` shows wrong version**
```bash
# Solution: Use pyenv to set the correct version
pyenv local 3.11.8
python --version
```

**Problem: `uv sync` fails with dependency errors**
```bash
# Solution: Clear UV cache and retry
uv cache clean
uv sync
```

**Problem: Tree-sitter parser errors**
```bash
# Solution: Reinstall tree-sitter parsers
uv pip uninstall tree-sitter-c-sharp tree-sitter-python tree-sitter-javascript tree-sitter-ruby tree-sitter-typescript
uv sync
```

**Problem: Permission denied when running `analyze`**
```bash
# Solution: Ensure you're using uv run prefix
uv run analyze ./src
```

---

## Your First Analysis

Let's walk through analyzing a simple project step by step.

### Step 1: Prepare a Test Project

For this tutorial, we'll analyze Mercator's own codebase (meta!), but you can use any supported project.

```bash
cd /path/to/mercator
```

### Step 2: Run Your First Analysis

```bash
uv run analyze code_analysis
```

This command analyzes the `code_analysis` directory (Mercator's source code).

**What's happening:**
1. Mercator scans the directory for source files
2. Detects the language of each file (Python in this case)
3. Parses each file into an Abstract Syntax Tree (AST)
4. Extracts classes, functions, and dependencies
5. Calculates 111 different metrics
6. Detects code smells and issues
7. Writes results to JSON files
8. Displays a summary in the console

### Step 3: Understanding the Console Output

You'll see output like this:

```
Analyzing files: 100%|██████████| 81/81 [00:15<00:00, 5.2file/s]

===== Analysis Summary =====
Analyzed files: 81
Failed files: 0
Total time: 15.43 seconds
No errors.

===== Metrics Summary =====

CRITICAL ISSUES:
  • maintainability_index: 24.9 (threshold: ≥35)

WARNING ISSUES:
  • avg_method_length: 27.8 (threshold: ≤20)
  • comment_density: 42.8% (ideal: 20-40%)

NORMAL METRICS:
  • avg_cyclomatic_complexity: 0.87 (threshold: <5) ✓
  • total_lines: 27,677 ✓
  • code_smells: 33 (5 warning, 5 info) ✓

Overall Codebase Health: 73/100 (Grade: C)
```

**What does this mean?**
- **Analyzed files**: Successfully processed 81 Python files
- **Critical Issues**: Metrics that need immediate attention (maintainability index is low)
- **Warning Issues**: Metrics that could be improved (methods are a bit long)
- **Normal Metrics**: Metrics within acceptable ranges
- **Health Score**: Overall quality rating from 0-100

### Step 4: Finding the JSON Results

Results are written to the `analysis_output` directory:

```bash
ls code_analysis/analysis_output/

# You'll see:
# - summary.json (overall codebase metrics)
# - core.py.json (per-file results)
# - cli.py.json
# - ... (one JSON file per analyzed file)
```

### Step 5: Examining the Summary

```bash
# View the summary (formatted for readability)
python -m json.tool code_analysis/analysis_output/summary.json | less
```

**Key sections in summary.json:**
- `analyzed_files`: Total files processed
- `failed_files`: Files that couldn't be analyzed
- `codebase_metrics`: Aggregated metrics across all files
- `errors`: List of any errors encountered

### Common First-Time Questions

**Q: Why is the analysis slow?**
A: First-time analysis includes dependency vulnerability scanning which can take time. Subsequent runs are faster due to caching.

**Q: Why are there so many warnings?**
A: Mercator uses industry-standard thresholds. You can customize these in `metricsConfig.json` (see [Configuration Tutorial](#configuration-tutorial)).

**Q: What's the difference between file results and summary?**
A: File results (`*.json`) contain detailed metrics for individual files. The summary (`summary.json`) aggregates metrics across your entire codebase.

**Q: Can I analyze just one file?**
A: Mercator is designed for directory-level analysis. To analyze specific files, create a directory with just those files.

**Q: Where do I start fixing issues?**
A: Focus on **critical issues** first, then **warning issues**. The "FILES NEEDING MOST ATTENTION" section tells you which files to prioritize.

---

## Basic Usage

### Essential CLI Commands

#### Analyze Current Directory
```bash
# Analyze the current directory
uv run analyze .

# Analyze a specific directory
uv run analyze ./src
uv run analyze /path/to/project
```

#### Language Filtering

Analyze only specific languages:

```bash
# Analyze only Python files
uv run analyze ./src --language python

# Analyze only C# files
uv run analyze ./src --language csharp

# Analyze only JavaScript files
uv run analyze ./src --language javascript

# Analyze only TypeScript files (including .tsx)
uv run analyze ./src --language typescript

# Analyze only Ruby files
uv run analyze ./src --language ruby
```

**Supported language values:**
- `csharp` (C# files: .cs)
- `python` (Python files: .py)
- `javascript` (JavaScript files: .js, .jsx)
- `typescript` (TypeScript files: .ts, .tsx)
- `ruby` (Ruby files: .rb)

#### Output Configuration

```bash
# Results are written to <directory>/analysis_output by default
uv run analyze ./src
# Output: ./src/analysis_output/

# Change output directory via environment variable
ANALYSIS_OUTPUT_DIR=./my_results uv run analyze ./src
# Output: ./my_results/
```

#### Verbosity Levels

Control how much information is displayed:

```bash
# Default: Only warnings and errors
uv run analyze ./src

# -v: INFO level (shows analysis progress)
uv run analyze ./src -v

# -vv: DEBUG level (detailed diagnostics)
uv run analyze ./src -vv

# -vvv: All messages (very verbose)
uv run analyze ./src -vvv
```

**When to use each level:**
- Default: Production use, clean output
- `-v`: General troubleshooting, understanding what's happening
- `-vv`: Debugging issues, understanding internal behavior
- `-vvv`: Deep debugging, understanding every decision Mercator makes

#### Logging to File

Save detailed logs for later review:

```bash
# Write logs to a file
uv run analyze ./src --log-file=analysis.log

# Combine with verbosity
uv run analyze ./src -vv --log-file=debug.log
```

Logs include:
- Files being processed
- Metrics being calculated
- Warnings and errors
- Performance timings

#### Performance Options

```bash
# Set number of parallel workers (default: CPU count)
uv run analyze ./src --chunk-size=200

# Process files in smaller batches
uv run analyze ./src --chunk-size=50

# Combine options
uv run analyze ./src --language python --chunk-size=100 -v
```

#### Disable Progress Bar

```bash
# Useful for CI/CD or scripting
uv run analyze ./src --no-progress
```

#### Show Detailed Metrics

```bash
# Show which specific code areas triggered metric thresholds
uv run analyze ./src --show-detailed-metrics
```

This displays tables showing:
- File paths
- Class names
- Method names
- Line numbers for each detected issue

### Common Workflows

#### Daily Development Workflow
```bash
# Quick check with minimal output
uv run analyze ./src --language python --no-progress
```

#### Pre-Commit Check
```bash
# Detailed analysis with logging
uv run analyze ./src -v --log-file=pre-commit.log
```

#### CI/CD Integration
```bash
# No progress bar, log to file, strict mode
uv run analyze ./src --no-progress --log-file=ci-analysis.log
```

#### Investigating a Specific Issue
```bash
# Maximum verbosity, detailed metrics, language-specific
uv run analyze ./src --language csharp -vvv --show-detailed-metrics
```

#### Large Repository Analysis
```bash
# Tune for performance
uv run analyze ./large-repo --chunk-size=200 -v
```

---

## Understanding Results

### Console Output Explained

Let's break down a typical console output:

```
Analyzing files: 100%|██████████| 81/81 [00:15<00:00, 5.2file/s]
```
**Progress bar showing:**
- 100% complete
- 81 files analyzed
- 15 seconds elapsed
- Processing ~5.2 files per second

```
===== Analysis Summary =====
Analyzed files: 81
Failed files: 0
Total time: 15.43 seconds
No errors.
```
**Summary statistics:**
- Total files successfully analyzed
- Files that failed (with errors below)
- Total execution time
- Error list (truncated to 10 if more)

```
===== Metrics Summary =====

CRITICAL ISSUES:
  • maintainability_index: 24.9 (threshold: ≥35)
```
**Critical issues requiring immediate attention:**
- Metric name: `maintainability_index`
- Current value: 24.9
- Expected: ≥35
- **Action**: This needs refactoring soon

```
WARNING ISSUES:
  • avg_method_length: 27.8 (threshold: ≤20)
  • comment_density: 42.8% (ideal: 20-40%)
```
**Warning issues that should be addressed:**
- Methods average 27.8 lines (ideal: ≤20)
- Comments are 42.8% of code (ideal: 20-40%)
- **Action**: Consider breaking down long methods, reviewing comment verbosity

```
NORMAL METRICS:
  • avg_cyclomatic_complexity: 0.87 (threshold: <5) ✓
  • total_lines: 27,677 ✓
  • code_smells: 33 (5 warning, 5 info) ✓
```
**Metrics within acceptable ranges:**
- Complexity is low (excellent!)
- Codebase size tracked
- Some code smells detected but not critical

```
FILES NEEDING MOST ATTENTION:
  1. code_analysis/models.py (score: 15.2)
  2. code_analysis/core.py (score: 22.4)
  3. code_analysis/analyzers/csharp.py (score: 28.1)
```
**Prioritization guide:**
- Files ranked by quality score (lower = more issues)
- Start refactoring from file #1
- Score combines complexity, length, and code smell metrics

```
Overall Codebase Health: 73/100 (Grade: C)
```
**Quality grade:**
- **90-100 (A)**: Excellent - production-ready, minimal tech debt
- **80-89 (B)**: Good - minor improvements needed
- **70-79 (C)**: Acceptable - some refactoring recommended
- **60-69 (D)**: Concerning - significant improvements needed
- **0-59 (F)**: Critical - immediate action required

### JSON File Structure Walkthrough

#### Per-File Result (example: `core.py.json`)

```json
{
  "filepath": "/path/to/project/core.py",
  "language": "python",
  "classes": [
    {
      "name": "AnalysisContext",
      "start_line": 45,
      "end_line": 120,
      "methods": [
        {
          "name": "create",
          "parameters": ["language", "output_dir"],
          "return_type": "AnalysisContext",
          "start_line": 50,
          "end_line": 65
        }
      ]
    }
  ],
  "functions": [
    {
      "name": "analyze_files",
      "parameters": ["directory", "context"],
      "return_type": "tuple",
      "start_line": 150,
      "end_line": 250
    }
  ],
  "metrics": {
    "total_lines": 450,
    "code_lines": 380,
    "comment_lines": 45,
    "avg_cyclomatic_complexity": 3.2,
    "max_cyclomatic_complexity": 12,
    "maintainability_index": 42.5,
    "comment_density": 11.84,
    "... (100+ more metrics)"
  },
  "code_smells": [
    {
      "type": "long_method",
      "severity": "warning",
      "description": "Method 'analyze_files' is 100 lines long",
      "location": "line 150-250"
    }
  ]
}
```

**Key sections:**
- **filepath**: Absolute path to the analyzed file
- **language**: Detected language
- **classes**: List of classes with methods, properties, etc.
- **functions**: Module-level functions
- **metrics**: 111 calculated metrics (see below)
- **code_smells**: Detected issues with severity levels

#### Summary File (`summary.json`)

```json
{
  "analyzed_files": 81,
  "failed_files": 0,
  "errors": [],
  "codebase_metrics": {
    "total_lines": 27677,
    "total_classes": 131,
    "total_methods": 70,
    "avg_cyclomatic_complexity": 0.87,
    "max_cyclomatic_complexity": 15,
    "avg_method_length": 27.8,
    "comment_density": 42.8,
    "maintainability_index": 24.9,
    "code_smells": 33,
    "... (aggregated metrics)"
  }
}
```

### How to Interpret Metrics

#### Complexity Metrics

**Cyclomatic Complexity** (How many paths through the code?)
- **1-5**: Simple, easy to test (excellent)
- **6-10**: Moderate complexity (acceptable)
- **11-20**: Complex, harder to test (review)
- **20+**: Very complex, refactor recommended

**Cognitive Complexity** (How hard is the code to understand?)
- **1-10**: Easy to understand (excellent)
- **11-20**: Moderate mental load (acceptable)
- **21-40**: Difficult to understand (review)
- **40+**: Very difficult, refactor recommended

#### Size Metrics

**Method Length** (Lines per method)
- **1-20**: Ideal size (excellent)
- **21-50**: Acceptable but could be broken down
- **51-100**: Too long, refactor recommended
- **100+**: Way too long, must refactor

**Lines of Code (LOC)**
- Informational metric, no strict thresholds
- Track over time to monitor codebase growth

#### Quality Metrics

**Maintainability Index** (0-100 composite score)
- **85-100**: Excellent maintainability
- **65-84**: Good maintainability
- **35-64**: Moderate maintainability (modern Python often falls here)
- **0-34**: Difficult to maintain

**Note**: Python code with type hints naturally scores lower due to verbose syntax. Values of 25-35 are normal for modern typed Python.

**Comment Density** (Percentage of comments)
- **20-40%**: Ideal balance
- **10-20%**: Acceptable but sparse
- **40-60%**: Over-documented or verbose
- **<10% or >60%**: Problematic

#### Documentation Metrics

**Documentation Coverage** (% of items with docs)
- **80-100%**: Excellent
- **60-80%**: Good
- **40-60%**: Needs improvement
- **<40%**: Poor

**Documentation Completeness** (% with full structured docs)
- **70-100%**: Excellent
- **50-70%**: Good
- **30-50%**: Needs improvement
- **<30%**: Poor

### Understanding Severity Levels

Code smells and metric violations have severity levels:

#### Critical
- **Color**: Red
- **Impact**: Severe quality or security issues
- **Action**: Fix immediately
- **Examples**:
  - Maintainability index < 15
  - Cyclomatic complexity > 50
  - Hardcoded secrets detected
  - Critical security vulnerabilities

#### High
- **Color**: Magenta
- **Impact**: Significant quality issues
- **Action**: Fix soon (this sprint/iteration)
- **Examples**:
  - Maintainability index 15-25
  - Cyclomatic complexity 20-50
  - Very long methods (>100 lines)

#### Warning
- **Color**: Yellow
- **Impact**: Quality concerns
- **Action**: Address in near term (next few sprints)
- **Examples**:
  - Maintainability index 25-35
  - Cyclomatic complexity 10-20
  - Long methods (50-100 lines)
  - High comment density

#### Info
- **Color**: White
- **Impact**: Minor style issues
- **Action**: Address when convenient
- **Examples**:
  - Dead code in registry patterns (false positives)
  - Minor style violations
  - Informational notices

### What to Do with Code Smells

#### Long Methods
```
Smell: Method 'process_data' is 120 lines long
Action: Break into smaller functions
```
**How to fix:**
1. Identify logical sections in the method
2. Extract each section into a helper function
3. Give each helper a descriptive name
4. Main method becomes a series of helper calls

#### High Complexity
```
Smell: Method 'validate_input' has cyclomatic complexity of 25
Action: Simplify control flow
```
**How to fix:**
1. Look for deeply nested if/else chains
2. Extract condition checks into separate functions
3. Use early returns to reduce nesting
4. Consider using polymorphism or strategy pattern

#### Dead Code
```
Smell: Method 'legacy_handler' is never called
Action: Remove or document why it's kept
```
**How to fix:**
1. Search codebase to confirm it's truly unused
2. If truly unused, delete it
3. If kept for legacy reasons, add a comment explaining why
4. Consider moving to separate "deprecated" module

**Special case**: Registry patterns may show false positives. See [Troubleshooting](#troubleshooting) for details.

#### Large Classes
```
Smell: Class 'DataProcessor' has 15 methods and 500 lines
Action: Split into focused classes
```
**How to fix:**
1. Group related methods
2. Extract each group into a new class
3. Use composition to combine classes
4. Follow Single Responsibility Principle

---

## Configuration Tutorial

### When to Customize Configuration

Consider customizing Mercator's configuration when:

1. **Thresholds Don't Match Your Standards**
   - Your team considers complexity > 5 to be too strict
   - Your legacy codebase has different acceptable ranges

2. **Performance Issues**
   - Analysis is too slow on large repositories
   - Running out of memory

3. **Integration Requirements**
   - CI/CD needs specific output locations
   - Different environments need different settings

### Environment Variables Guide

Create a `.env` file in your project root:

```bash
# Output directory for analysis results
ANALYSIS_OUTPUT_DIR=analysis_results

# Maximum number of parallel workers
# Default: CPU count (usually 4-16)
MAX_WORKERS=8

# Logging level
# Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL=WARNING

# Enable/disable analysis caching
# Skip re-analyzing unchanged files
CACHE_ANALYSIS=false

# File size threshold for streaming mode (bytes)
# Files larger than this are processed in chunks
STREAMING_THRESHOLD=1048576  # 1MB

# Number of files to process per chunk
CHUNK_SIZE=100

# Path to metrics configuration file
METRICS_CONFIG_PATH=metricsConfig.json
```

**Load environment variables:**

```bash
# Option 1: Export manually
export MAX_WORKERS=8
export LOG_LEVEL=INFO

# Option 2: Use .env file (requires python-dotenv)
# Mercator will automatically load .env if present

# Option 3: Inline with command
MAX_WORKERS=8 LOG_LEVEL=INFO uv run analyze ./src
```

### Introduction to metricsConfig.json

The `metricsConfig.json` file controls metric thresholds and quality scoring.

**Basic structure:**
```json
{
  "metrics": {
    "metric_name": {
      "min": 0,
      "max": 10,
      "type": "average",
      "severity": {
        "warning": 10,
        "high": 20,
        "critical": 50
      }
    }
  },
  "weights": {
    "metric_name": 5
  }
}
```

**Example: Cyclomatic Complexity**
```json
{
  "metrics": {
    "avg_cyclomatic_complexity": {
      "min": 1,
      "max": 10,
      "type": "average",
      "severity": {
        "warning": 10,
        "high": 20,
        "critical": 50
      },
      "description": "Average complexity of all methods"
    }
  }
}
```

**What this means:**
- **Ideal range**: 1-10 (min-max)
- **Warning**: Complexity ≥10 triggers warning
- **High**: Complexity ≥20 triggers high severity
- **Critical**: Complexity ≥50 triggers critical severity
- **Weight**: How much this metric affects overall health score

For detailed configuration options, see the [Configuration Guide](../metricsConfig.json) and schema at `metricsConfig.schema.json`.

### Using Provided Configs

Mercator includes two preset configurations:

#### Strict Configuration (New Projects)

Use for greenfield projects with high quality standards:

```bash
# Copy strict config
cp examples/metricsConfig.strict.json metricsConfig.json

# Run analysis
uv run analyze ./src
```

**Strict thresholds:**
- Max average complexity: 5
- Max method length: 15 lines
- Comment density: 25-35%
- High maintainability standards
- Zero tolerance for dead code

**Best for:**
- New projects
- High-reliability systems
- Teams with strong code review culture

#### Relaxed Configuration (Legacy Projects)

Use for brownfield projects or legacy codebases:

```bash
# Copy relaxed config
cp examples/metricsConfig.relaxed.json metricsConfig.json

# Run analysis
uv run analyze ./src
```

**Relaxed thresholds:**
- Max average complexity: 15
- Max method length: 30 lines
- Comment density: 10-50%
- Moderate maintainability standards
- Some tolerance for technical debt

**Best for:**
- Legacy codebases
- Large established projects
- Gradual quality improvement initiatives

#### Creating Custom Thresholds

1. **Copy a base configuration:**
   ```bash
   cp examples/metricsConfig.strict.json metricsConfig.custom.json
   ```

2. **Edit thresholds:**
   ```json
   {
     "metrics": {
       "avg_cyclomatic_complexity": {
         "severity": {
           "warning": 8,   // Your team's warning threshold
           "high": 15,     // Your team's high threshold
           "critical": 30  // Your team's critical threshold
         }
       }
     }
   }
   ```

3. **Use custom config:**
   ```bash
   METRICS_CONFIG_PATH=metricsConfig.custom.json uv run analyze ./src
   ```

---

## Performance Tuning

### When Performance Matters

Performance tuning is important when:

- Analyzing large repositories (10,000+ files)
- Running analysis in CI/CD pipelines (time is money)
- Working with resource-constrained environments
- Analyzing very large individual files (minified JavaScript, generated code)

### Tuning max_workers

The `max_workers` setting controls how many files are analyzed in parallel.

**Finding the right value:**

```bash
# Default: CPU count (optimal for most cases)
uv run analyze ./src

# High CPU, fast disk: 2x CPU count
MAX_WORKERS=16 uv run analyze ./src

# Low memory: Reduce workers
MAX_WORKERS=2 uv run analyze ./src

# Single-threaded (debugging)
MAX_WORKERS=1 uv run analyze ./src
```

**Guidelines:**

| Environment | Recommended MAX_WORKERS |
|-------------|------------------------|
| Laptop (4 cores, 8GB RAM) | 4 (default) |
| Workstation (8 cores, 16GB RAM) | 8-12 |
| Server (16+ cores, 32GB+ RAM) | 16-32 |
| CI/CD shared runner | 2-4 (conservative) |
| Low memory (<8GB) | 2 |
| Debugging | 1 |

**Symptoms of too many workers:**
- Out of memory errors
- System becomes unresponsive
- Slower analysis than with fewer workers (thrashing)

**Symptoms of too few workers:**
- CPU usage <50%
- Analysis slower than expected
- Long wait times

### Tuning chunk_size

The `chunk_size` setting controls how many files are processed in each batch.

**Finding the right value:**

```bash
# Default: 100 (balanced)
uv run analyze ./src

# Large repository (10k+ files): bigger chunks
uv run analyze ./large-repo --chunk-size=500

# Small repository (<1k files): smaller chunks for better progress
uv run analyze ./small-project --chunk-size=25

# Memory constrained: smaller chunks
uv run analyze ./src --chunk-size=25
```

**Guidelines:**

| Repository Size | Recommended CHUNK_SIZE |
|----------------|------------------------|
| Small (<1k files) | 25-50 |
| Medium (1k-10k files) | 100 (default) |
| Large (10k-50k files) | 200-500 |
| Very large (50k+ files) | 500-1000 |
| Low memory | 25 |

**Trade-offs:**
- **Larger chunks**: Better throughput, higher memory usage, less frequent progress updates
- **Smaller chunks**: Lower memory usage, more frequent progress updates, slightly lower throughput

### Streaming Mode for Large Files

Mercator automatically enables streaming for files larger than 1MB to prevent memory issues.

**Adjust streaming threshold:**

```bash
# Default: 1MB (1048576 bytes)
uv run analyze ./src

# Higher threshold (more memory, faster)
STREAMING_THRESHOLD=5242880 uv run analyze ./src  # 5MB

# Lower threshold (less memory, slightly slower)
STREAMING_THRESHOLD=524288 uv run analyze ./src   # 512KB
```

**When to adjust:**

- **Increase threshold**: If you have lots of RAM and want max performance
- **Decrease threshold**: If analyzing minified files or on low-memory systems

**How it works:**
- Files below threshold: Read entirely into memory (faster)
- Files above threshold: Read in chunks (memory-efficient)

### Best Practices for Large Repositories

**Scenario: Analyzing a 50k-file monorepo**

```bash
# Optimized configuration
MAX_WORKERS=16 \
CHUNK_SIZE=500 \
STREAMING_THRESHOLD=5242880 \
LOG_LEVEL=WARNING \
uv run analyze ./monorepo --no-progress
```

**Why these settings:**
- `MAX_WORKERS=16`: Maximize parallelism on beefy server
- `CHUNK_SIZE=500`: Large batches for efficiency
- `STREAMING_THRESHOLD=5MB`: Only stream very large files
- `LOG_LEVEL=WARNING`: Reduce console noise
- `--no-progress`: Cleaner output for logs

**Scenario: CI/CD pipeline on shared runner**

```bash
# Conservative configuration
MAX_WORKERS=2 \
CHUNK_SIZE=50 \
LOG_LEVEL=INFO \
uv run analyze ./src --no-progress --log-file=ci-analysis.log
```

**Why these settings:**
- `MAX_WORKERS=2`: Don't hog shared resources
- `CHUNK_SIZE=50`: Smaller batches to avoid timeouts
- `LOG_LEVEL=INFO`: Useful info without spam
- `--log-file`: Preserve logs for debugging
- `--no-progress`: Clean CI output

**Scenario: Memory-constrained laptop (4GB RAM)**

```bash
# Memory-efficient configuration
MAX_WORKERS=2 \
CHUNK_SIZE=25 \
STREAMING_THRESHOLD=524288 \
uv run analyze ./src
```

**Why these settings:**
- `MAX_WORKERS=2`: Limit parallel processing
- `CHUNK_SIZE=25`: Small batches to avoid memory spikes
- `STREAMING_THRESHOLD=512KB`: Aggressive streaming

### Monitoring Performance

**Track analysis speed:**

```bash
# Time the analysis
time uv run analyze ./src

# Output:
# real    0m15.432s
# user    0m52.123s
# sys     0m3.456s
```

**Interpret results:**
- **real**: Wall-clock time (what you experience)
- **user**: CPU time spent in analysis
- **sys**: CPU time spent in system calls

**Optimal ratio**: `user / real` ≈ `MAX_WORKERS`

Example: If `user=52s` and `real=15s`, ratio ≈ 3.5, suggesting 4 workers is efficient.

**Watch resource usage:**

```bash
# Monitor during analysis
# Terminal 1:
uv run analyze ./large-repo

# Terminal 2:
watch -n 1 'ps aux | grep python'
htop  # or top on macOS
```

**Look for:**
- Memory usage staying below 80% of available RAM
- CPU usage near 100% × MAX_WORKERS
- No swapping (swap usage = 0)

---

## Common Tasks

### Analyzing Specific Languages Only

**Task: Analyze only Python files in a polyglot repository**

```bash
uv run analyze ./src --language python
```

**Why**: Faster analysis, focused results, avoid parsing errors in other languages.

**Task: Compare language quality**

```bash
# Analyze Python
uv run analyze ./src --language python
mv src/analysis_output src/python_results

# Analyze JavaScript
uv run analyze ./src --language javascript
mv src/analysis_output src/js_results

# Compare results
python compare_results.py src/python_results src/js_results
```

### Focusing on High-Priority Issues

**Task: Find files needing immediate attention**

```bash
# Run analysis
uv run analyze ./src -v

# Look at console output for "FILES NEEDING MOST ATTENTION"
# Or query summary.json
jq '.files_needing_attention | .[:5]' src/analysis_output/summary.json
```

**Task: Focus on critical issues only**

```bash
# Filter summary for critical issues
uv run analyze ./src > analysis.log
grep "CRITICAL" analysis.log
```

**Task: Identify security issues**

```bash
# Look for security-related metrics
jq '.codebase_metrics | {
  secrets: .total_security_findings,
  critical_vulns: .critical_vulnerabilities,
  high_vulns: .high_vulnerabilities
}' src/analysis_output/summary.json
```

### Tracking Quality Over Time

**Task: Establish baseline**

```bash
# First analysis
uv run analyze ./src
cp src/analysis_output/summary.json baselines/2025-11-01-baseline.json
```

**Task: Track improvements**

```bash
# After refactoring
uv run analyze ./src
cp src/analysis_output/summary.json reports/2025-11-14-after-refactor.json

# Compare
jq -s '.[0].codebase_metrics.avg_cyclomatic_complexity as $baseline |
       .[1].codebase_metrics.avg_cyclomatic_complexity as $current |
       {baseline: $baseline, current: $current, improvement: ($baseline - $current)}' \
       baselines/2025-11-01-baseline.json \
       reports/2025-11-14-after-refactor.json
```

**Task: Weekly quality reports**

```bash
# Add to weekly cron job or CI
#!/bin/bash
DATE=$(date +%Y-%m-%d)
uv run analyze ./src --no-progress
cp src/analysis_output/summary.json reports/weekly-$DATE.json
```

**Task: Quality trend visualization**

```bash
# Generate trend data
for file in reports/weekly-*.json; do
  date=$(basename $file .json | cut -d- -f2-4)
  health=$(jq '.codebase_metrics.health_score // 0' $file)
  echo "$date,$health"
done > quality_trend.csv

# Import into Excel, Google Sheets, or visualization tool
```

### Integrating with CI/CD

**Task: Fail build on critical issues**

```bash
#!/bin/bash
# ci-quality-gate.sh

# Run analysis
uv run analyze ./src --no-progress --log-file=ci.log

# Check for critical issues
CRITICAL=$(jq '.codebase_metrics |
  select(.maintainability_index < 15) or
  select(.avg_cyclomatic_complexity > 50) or
  select(.critical_vulnerabilities > 0)' \
  src/analysis_output/summary.json)

if [ -n "$CRITICAL" ]; then
  echo "❌ Build failed: Critical quality issues detected"
  exit 1
else
  echo "✅ Build passed: Quality standards met"
  exit 0
fi
```

**Task: GitHub Actions integration**

```yaml
# .github/workflows/code-quality.yml
name: Code Quality Check

on: [push, pull_request]

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11.8'

      - name: Install UV
        run: curl -LsSf https://astral.sh/uv/install.sh | sh

      - name: Install Mercator
        run: |
          git clone https://github.com/yourusername/mercator.git
          cd mercator
          uv sync

      - name: Run Analysis
        run: |
          cd mercator
          uv run analyze ../src --no-progress --log-file=analysis.log

      - name: Upload Results
        uses: actions/upload-artifact@v3
        with:
          name: analysis-results
          path: src/analysis_output/

      - name: Check Quality Gate
        run: |
          HEALTH=$(jq '.codebase_metrics.health_score' src/analysis_output/summary.json)
          if (( $(echo "$HEALTH < 70" | bc -l) )); then
            echo "❌ Health score $HEALTH below threshold (70)"
            exit 1
          fi
```

**Task: Pre-commit hook**

```bash
# .git/hooks/pre-commit
#!/bin/bash

echo "Running code quality analysis..."
uv run analyze ./src --no-progress

HEALTH=$(jq '.codebase_metrics.health_score' src/analysis_output/summary.json)

if (( $(echo "$HEALTH < 60" | bc -l) )); then
  echo "❌ Code quality too low (score: $HEALTH). Commit blocked."
  echo "Run 'uv run analyze ./src -v' for details."
  exit 1
fi

echo "✅ Code quality acceptable (score: $HEALTH)"
exit 0
```

Make it executable:
```bash
chmod +x .git/hooks/pre-commit
```

---

## Troubleshooting

### Common Errors and Solutions

#### Error: "No module named 'code_analysis'"

**Symptom:**
```
ModuleNotFoundError: No module named 'code_analysis'
```

**Cause:** Not using `uv run` prefix or virtual environment not activated.

**Solution:**
```bash
# Always use uv run
uv run analyze ./src

# Or activate virtual environment
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows
python -m code_analysis.cli ./src
```

#### Error: "Tree-sitter parser not found"

**Symptom:**
```
Error: Could not find tree-sitter parser for language: python
```

**Cause:** Tree-sitter language parser not installed.

**Solution:**
```bash
# Reinstall all parsers
uv pip uninstall tree-sitter-python tree-sitter-javascript tree-sitter-c-sharp tree-sitter-ruby tree-sitter-typescript
uv sync
```

#### Error: "Permission denied" on analysis_output

**Symptom:**
```
PermissionError: [Errno 13] Permission denied: 'analysis_output'
```

**Cause:** No write permission in target directory.

**Solution:**
```bash
# Check permissions
ls -la ./src

# Fix permissions
chmod 755 ./src

# Or specify different output directory
ANALYSIS_OUTPUT_DIR=/tmp/results uv run analyze ./src
```

### Memory Issues

#### Symptom: Out of Memory Errors

**Error messages:**
```
MemoryError
Killed
Process finished with exit code 137
```

**Solutions:**

**1. Reduce parallel workers**
```bash
MAX_WORKERS=2 uv run analyze ./src
```

**2. Use smaller chunk sizes**
```bash
uv run analyze ./src --chunk-size=25
```

**3. Enable aggressive streaming**
```bash
STREAMING_THRESHOLD=524288 uv run analyze ./src  # 512KB
```

**4. Analyze in stages**
```bash
# Analyze subdirectories separately
for dir in src/*/; do
  uv run analyze "$dir"
done
```

**5. Increase system swap (Linux)**
```bash
# Add 4GB swap
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

#### Symptom: Analysis Very Slow

**Causes:**
- Too many workers (thrashing)
- Network latency (dependency health checks)
- Very large files

**Solutions:**

**1. Optimize worker count**
```bash
# Try different values
for workers in 2 4 8 12; do
  echo "Testing with $workers workers..."
  time MAX_WORKERS=$workers uv run analyze ./src --no-progress
done
```

**2. Skip dependency health checks (first run only)**
```bash
# Dependency checks cache results, so first run is slow
# Subsequent runs are much faster
uv run analyze ./src  # Slow (builds cache)
uv run analyze ./src  # Fast (uses cache)
```

**3. Use language filtering**
```bash
# Analyze each language separately
uv run analyze ./src --language python
uv run analyze ./src --language javascript
```

### Analysis Failures

#### Symptom: Many Failed Files

**Console output:**
```
Failed files: 25
Errors:
  - Error analyzing file.py: Unexpected token at line 45
  - Error analyzing file.js: Invalid syntax
```

**Causes:**
- Syntax errors in source files
- Unsupported language features
- Non-source files (build artifacts)

**Solutions:**

**1. Check file syntax**
```bash
# Python
python -m py_compile src/file.py

# JavaScript
node -c src/file.js
```

**2. Review error details**
```bash
# Run with verbose logging
uv run analyze ./src -vv --log-file=errors.log
grep "Error" errors.log
```

**3. Exclude problematic files**
```bash
# Add to .gitignore
echo "build/" >> .gitignore
echo "dist/" >> .gitignore
echo "*.min.js" >> .gitignore
```

#### Symptom: "No files found to analyze"

**Console output:**
```
Found 0 files to analyze
```

**Causes:**
- Wrong directory
- Language filter excluding all files
- All files in .gitignore

**Solutions:**

**1. Verify directory contents**
```bash
ls -la ./src
tree ./src  # If tree is installed
```

**2. Check language filter**
```bash
# Remove language filter
uv run analyze ./src

# Or use correct language
uv run analyze ./src --language python  # Not 'py'
```

**3. Check .gitignore**
```bash
# Temporarily rename .gitignore
mv .gitignore .gitignore.bak
uv run analyze ./src
mv .gitignore.bak .gitignore
```

### False Positives: Dead Code in Registry Patterns

#### Symptom: Registry methods flagged as unused

**Console output:**
```
WARNING: Dead method detected: AnalyzerRegistry.register
WARNING: Dead method detected: MetricsRegistry.get
```

**Cause:** Static analysis cannot detect:
- Module-level initialization code
- Dynamic dictionary lookups
- Abstract method implementations

**This is expected behavior** for certain design patterns:

1. **Registry patterns** - Methods called at module import time
2. **Plugin systems** - Methods accessed dynamically
3. **Abstract base classes** - Methods defined but implemented in subclasses

**What to do:**

**1. Verify it's a registry pattern**
```bash
grep -r "\.register\(" code_analysis/
grep -r "Registry" code_analysis/
```

**2. Document the pattern**
```python
# Add comment explaining why method appears unused
class AnalyzerRegistry:
    @staticmethod
    def register(name, analyzer):
        """Register analyzer. Called at module import (not visible to static analysis)."""
        ...
```

**3. Don't fix what isn't broken**
- Registry methods are intentionally "dead" to static analysis
- They're called dynamically at runtime
- Deleting them will break the plugin system

**4. Focus on real dead code**
```bash
# Look for dead code in non-registry files
uv run analyze ./src --show-detailed-metrics | grep -v "registry.py"
```

### Where to Get Help

**1. Check documentation**
- This user guide
- [CLAUDE.md](../CLAUDE.md) - Development guide
- [METRICS_GUIDE.md](./METRICS_GUIDE.md) - Detailed metrics reference

**2. Review logs**
```bash
# Run with detailed logging
uv run analyze ./src -vvv --log-file=debug.log

# Search for specific errors
grep -i "error\|warning\|failed" debug.log
```

**3. Examine test cases**
```bash
# Tests show expected behavior
grep -r "test_.*analyze" tests/
pytest tests/test_core.py -v
```

**4. Self-analysis for debugging**
```bash
# Analyze Mercator itself to see expected output
python scripts/self_analysis.py --format llm
cat SELF_ANALYSIS_LLM.md
```

**5. Report issues**
- GitHub Issues: [project repository]/issues
- Include:
  - Mercator version
  - Python version (`python --version`)
  - Operating system
  - Full error message
  - Minimal reproduction case

**6. Validate configuration**
```bash
# Check config against schema
pip install jsonschema
python -c "
import json
from jsonschema import validate

with open('metricsConfig.json') as f:
    config = json.load(f)
with open('metricsConfig.schema.json') as f:
    schema = json.load(f)

validate(config, schema)
print('✓ Configuration valid')
"
```

---

## Next Steps

Now that you understand Mercator's basics, consider:

1. **Deep Dive into Metrics**: Read the [Metrics Guide](./METRICS_GUIDE.md) for detailed explanations of all 111 metrics

2. **Customize Configuration**: Review `metricsConfig.json` schema and create custom thresholds for your project

3. **Automate Quality Tracking**: Set up weekly analysis runs and track trends over time

4. **Integrate with CI/CD**: Add quality gates to your build pipeline

5. **Explore Advanced Features**:
   - Dependency health analysis
   - Secret detection
   - SAST integration
   - Behavioral code analysis

6. **Contribute**: Found a bug? Want a new feature? Check out [CLAUDE.md](../CLAUDE.md) for development guidelines

---

## Appendix: Quick Reference

### Essential Commands
```bash
# Basic analysis
uv run analyze ./src

# Language-specific
uv run analyze ./src --language python

# With logging
uv run analyze ./src -v --log-file=analysis.log

# Performance tuned
MAX_WORKERS=8 uv run analyze ./src --chunk-size=200

# CI/CD friendly
uv run analyze ./src --no-progress --log-file=ci.log
```

### Environment Variables
```bash
ANALYSIS_OUTPUT_DIR=./results
MAX_WORKERS=8
CHUNK_SIZE=100
LOG_LEVEL=INFO
STREAMING_THRESHOLD=1048576
METRICS_CONFIG_PATH=metricsConfig.json
```

### Supported Languages
- `csharp` - C# (.cs)
- `python` - Python (.py)
- `javascript` - JavaScript (.js, .jsx)
- `typescript` - TypeScript (.ts, .tsx)
- `ruby` - Ruby (.rb)

### Quality Score Scale
- **90-100 (A)**: Excellent
- **80-89 (B)**: Good
- **70-79 (C)**: Acceptable
- **60-69 (D)**: Concerning
- **0-59 (F)**: Critical

### Severity Levels
- **Critical**: Fix immediately (red)
- **High**: Fix soon (magenta)
- **Warning**: Address in near term (yellow)
- **Info**: Minor issues (white)

---

**Document Version:** 2.0
**Last Updated:** 2025-11-14
**Mercator Version:** 2.0+
