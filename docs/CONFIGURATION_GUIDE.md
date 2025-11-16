# Configuration Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Quick Start Configuration](#quick-start-configuration)
3. [CLI Flags Reference](#cli-flags-reference)
4. [Environment Variables Reference](#environment-variables-reference)
5. [metricsConfig.json Complete Reference](#metricsconfigjson-complete-reference)
6. [Performance Tuning Guide](#performance-tuning-guide)
7. [Scenario-Based Configuration Examples](#scenario-based-configuration-examples)
8. [Configuration Best Practices](#configuration-best-practices)
9. [Schema Validation](#schema-validation)
10. [Troubleshooting Configuration](#troubleshooting-configuration)

---

## Introduction

### Why Configuration Matters

Mercator is a highly configurable code analysis toolkit designed to adapt to diverse environments and requirements:

- **Performance Optimization**: Tune analysis speed and memory usage for your infrastructure
- **Quality Standards**: Adjust metric thresholds to match your team's quality expectations
- **Workflow Integration**: Configure output formats and logging for CI/CD pipelines
- **Language Filtering**: Focus analysis on specific languages in polyglot repositories

### Configuration Layers

Mercator uses a hierarchical configuration system where settings are applied in this order of precedence:

1. **CLI Flags** (highest priority) - runtime arguments passed to `uv run analyze`
2. **Environment Variables** - system-level configuration from `.env` or shell
3. **Default Values** (lowest priority) - built-in sensible defaults

Example: If you set `MAX_WORKERS=8` in `.env` but also pass `--max-workers=4` via CLI, the CLI value (4) takes precedence.

### How to Use This Guide

- **New Users**: Start with [Quick Start Configuration](#quick-start-configuration)
- **Performance Issues**: Jump to [Performance Tuning Guide](#performance-tuning-guide)
- **CI/CD Integration**: See [Scenario-Based Examples](#scenario-based-configuration-examples)
- **Quality Standards**: Review [metricsConfig.json Reference](#metricsconfigjson-complete-reference)
- **Troubleshooting**: Check [Troubleshooting Configuration](#troubleshooting-configuration)

---

## Quick Start Configuration

### Minimal Configuration to Get Started

For most users, Mercator works out-of-the-box with sensible defaults:

```bash
# Analyze current directory with defaults
uv run analyze .

# Analyze specific directory
uv run analyze ./src

# Analyze only Python files
uv run analyze ./src --language python
```

Default settings:
- **Workers**: Automatic (CPU count or 4)
- **Chunk Size**: 100 files per batch
- **Streaming Threshold**: 1MB (files larger than 1MB processed in chunks)
- **Metrics**: Balanced thresholds (see `metricsConfig.json`)
- **Logging**: WARNING level

### When to Keep Defaults vs Customize

**Keep Defaults If**:
- Analyzing repositories with <1,000 files
- Running on development machines with 8GB+ RAM
- Accepting balanced quality standards
- No special CI/CD requirements

**Customize If**:
- Analyzing large repositories (>10,000 files) - increase `chunk_size`, adjust `max_workers`
- Memory constraints (<8GB RAM) - decrease `chunk_size`, lower `streaming_threshold`
- Strict quality requirements - use `examples/metricsConfig.strict.json`
- Legacy codebase - use `examples/metricsConfig.relaxed.json`
- CI/CD pipelines - tune for shared resources, configure logging

---

## CLI Flags Reference

All CLI flags can be viewed with `uv run analyze --help`. Below is a comprehensive reference:

| Flag | Type | Description | Default | Example |
|------|------|-------------|---------|---------|
| `DIRECTORY` | positional | Directory to analyze (path) | Current directory (`.`) | `./src` |
| `--language` | option | Filter by language (csharp, python, javascript, typescript, ruby) | All languages | `--language python` |
| `--output-format` | option | Output format for results | `json` | `--output-format json` |
| `--chunk-size` | option | Number of files to process per batch | 100 | `--chunk-size 200` |
| `--max-workers` | option | Number of parallel worker threads (CLI not exposed, use env var) | CPU count or 4 | N/A (use `MAX_WORKERS` env var) |
| `--no-progress` | flag | Disable progress bar display | Enabled | `--no-progress` |
| `--log-file` | option | Path to log file for detailed logging | None (stdout only) | `--log-file analysis.log` |
| `-v, --verbose` | flag | Increase verbosity (can stack: `-v`, `-vv`, `-vvv`) | WARNING level | `-vv` (DEBUG level) |
| `--show-detailed-metrics` | flag | Show detected code areas for key metrics | Disabled | `--show-detailed-metrics` |

### Verbosity Levels

- No `-v`: WARNING level (errors and warnings only)
- `-v`: INFO level (informational messages)
- `-vv`: DEBUG level (detailed debugging output)
- `-vvv`: NOTSET (all messages, including library internals)

### Examples

```bash
# Analyze C# files with verbose logging
uv run analyze ./src --language csharp -vv

# Large repository with custom chunk size, no progress bar
uv run analyze ./monorepo --chunk-size 500 --no-progress

# CI/CD mode: log to file, minimal output
uv run analyze ./src --log-file build.log --no-progress

# Detailed analysis with code area detection
uv run analyze ./src --show-detailed-metrics -v
```

---

## Environment Variables Reference

Environment variables provide system-level configuration. Create a `.env` file in the project root (see `examples/.env.example`):

| Variable | Type | Description | Default | Example |
|----------|------|-------------|---------|---------|
| `ANALYSIS_OUTPUT_DIR` | string | Output directory for analysis results | `analysis_results` | `./custom_output` |
| `MAX_WORKERS` | int | Number of parallel worker threads | CPU count or 4 | `8` |
| `CHUNK_SIZE` | int | Files per batch chunk | 100 | `200` |
| `STREAMING_THRESHOLD` | int | File size threshold (bytes) for streaming mode | 1048576 (1MB) | `5242880` (5MB) |
| `LOG_LEVEL` | string | Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL) | `WARNING` | `INFO` |
| `CACHE_ANALYSIS` | bool | Cache results to skip re-analyzing unchanged files | `False` | `True` |
| `DETAILED_OUTPUT` | bool | Enable detailed output mode | `False` | `True` |
| `METRICS_CONFIG_PATH` | string | Path to metrics configuration file | `metricsConfig.json` | `./config/strict.json` |

### Example .env File

```bash
# .env file for high-performance CI/CD environment

# Performance tuning
MAX_WORKERS=16
CHUNK_SIZE=500
STREAMING_THRESHOLD=5242880  # 5MB

# Output configuration
ANALYSIS_OUTPUT_DIR=./ci_results
CACHE_ANALYSIS=True

# Logging
LOG_LEVEL=INFO

# Custom metrics configuration
METRICS_CONFIG_PATH=./config/metricsConfig.strict.json
```

### Loading Environment Variables

Mercator automatically loads `.env` files from the project root. Alternatively, set variables in your shell:

```bash
export MAX_WORKERS=8
export CHUNK_SIZE=200
uv run analyze ./src
```

---

## metricsConfig.json Complete Reference

### 5.1 Schema Overview

The `metricsConfig.json` file defines metric thresholds, severity levels, and weights for the overall quality score. It consists of two main sections:

1. **`metrics`**: Metric configurations with thresholds and severity definitions
2. **`weights`**: Weights (0-10) for each metric's contribution to the overall quality score

**Location**: Root of repository (default: `metricsConfig.json`)

**Schema Validation**: Validated against `metricsConfig.schema.json` when `jsonschema` package is installed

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

### 5.2 Metric Configuration

Each metric has the following properties:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `min` | number | Yes | Ideal minimum value for this metric |
| `max` | number | Yes | Ideal maximum value for this metric |
| `type` | string | Yes | One of: `"average"`, `"total"`, `"percentage"` |
| `severity` | object | Yes | Threshold definitions for warning/high/critical severity levels |
| `higherIsBetter` | boolean | No | `true` if higher values indicate better quality (default: `false`) |
| `description` | string | Yes | Human-readable explanation of what the metric measures |

**Metric Types**:

- **`"average"`**: Average value across all entities (e.g., `avg_cyclomatic_complexity`)
- **`"total"`**: Sum of all values (e.g., `total_lines`)
- **`"percentage"`**: Ratio expressed as percentage (e.g., `comment_density`)

**Example**:

```json
{
  "avg_cyclomatic_complexity": {
    "min": 1,
    "max": 10,
    "type": "average",
    "severity": {
      "warning": 10,
      "high": 20,
      "critical": 50
    },
    "description": "The average cyclomatic complexity of all methods, indicating code complexity and testability."
  }
}
```

### 5.3 Severity Thresholds

Severity thresholds define when a metric value triggers a warning, high, or critical issue. Two formats are supported:

#### Single Value Format (For "Higher is Worse" Metrics)

Use when exceeding a threshold indicates a problem (e.g., complexity, duplication):

```json
{
  "avg_cyclomatic_complexity": {
    "severity": {
      "warning": 10,   // Triggers warning if value >= 10
      "high": 20,      // Triggers high if value >= 20
      "critical": 50   // Triggers critical if value >= 50
    }
  }
}
```

**Interpretation**: If `avg_cyclomatic_complexity` is 12, it triggers a WARNING. If it's 25, it triggers HIGH.

#### Range Format (For "Sweet Spot" Metrics)

Use when values outside an acceptable range indicate problems (e.g., comment density):

```json
{
  "comment_density": {
    "severity": {
      "warning": [15, 45],   // Warning if value < 15 or > 45
      "high": [10, 50],      // High if value < 10 or > 50
      "critical": [0, 60]    // Critical if value < 0 or > 60
    }
  }
}
```

**Interpretation**: If `comment_density` is 18%, it's in the acceptable range (no issue). If it's 12%, it triggers WARNING. If it's 8%, it triggers HIGH.

#### `higherIsBetter` Flag

For metrics where higher values indicate better quality, set `"higherIsBetter": true` to invert severity logic:

```json
{
  "maintainability_index": {
    "min": 50,
    "max": 100,
    "type": "average",
    "severity": {
      "warning": 35,   // Triggers warning if value <= 35
      "high": 25,      // Triggers high if value <= 25
      "critical": 15   // Triggers critical if value <= 15
    },
    "higherIsBetter": true,
    "description": "Maintainability index (higher is better)"
  }
}
```

**Interpretation**: If `maintainability_index` is 30, it triggers HIGH (because it's below the ideal range and "higher is better").

### 5.4 Weights Section

Weights determine how much each metric contributes to the overall codebase quality score (0-100).

```json
{
  "weights": {
    "avg_cyclomatic_complexity": 3,
    "avg_cognitive_complexity": 10,
    "maintainability_index": 10,
    "documentation_coverage": 8,
    "dead_methods": 9
  }
}
```

**Recommended Weight Ranges**:

- **0-3**: Informational metrics (e.g., `halstead_vocabulary`, `total_comprehensions`)
- **4-6**: Minor quality indicators (e.g., `api_surface_area_per_class`, `todo_comment_ratio`)
- **7-8**: Important metrics (e.g., `avg_nesting_depth`, `documentation_coverage`)
- **9-10**: Critical metrics (e.g., `avg_cognitive_complexity`, `maintainability_index`, `security_score`)

**Quality Score Calculation**: Mercator calculates a weighted average of all metric evaluations, normalized to 0-100, where 100 is perfect code quality.

### 5.5 Provided Configurations

Mercator includes three pre-configured metrics files for different use cases:

#### Default Configuration (`metricsConfig.json`)

**Use Case**: Balanced quality standards for most projects

**Key Thresholds**:
- Average Cyclomatic Complexity: max 10 (warning), 20 (high), 50 (critical)
- Average Method Length: max 20 (warning), 30 (high), 50 (critical)
- Comment Density: 20-40% ideal, 15-45% warning, 10-50% high
- Maintainability Index: min 35 (warning), 25 (high), 15 (critical)
- Dead Methods: 1 (warning), 5 (high), 10 (critical)
- Duplication Ratio: max 5% (warning), 10% (high), 20% (critical)

**Total Metrics**: 85+ metrics across complexity, maintainability, documentation, security, and modernization

#### Strict Configuration (`examples/metricsConfig.strict.json`)

**Use Case**: Greenfield projects with high quality standards

**Key Thresholds**:
- Average Cyclomatic Complexity: max 5 (warning), 10 (high), 15 (critical)
- Average Method Length: max 15 (warning), 20 (high), 30 (critical)
- Comment Density: 25-35% ideal, 20-40% warning
- Maintainability Index: min 80 (warning), 70 (high), 60 (critical)
- Dead Methods: 0 ideal, 1 (warning), 2 (high)
- Duplication Ratio: max 2% (warning), 5% (high), 10% (critical)

**Philosophy**: Zero tolerance for technical debt, short methods, high documentation coverage

#### Relaxed Configuration (`examples/metricsConfig.relaxed.json`)

**Use Case**: Legacy codebases undergoing gradual modernization

**Key Thresholds**:
- Average Cyclomatic Complexity: max 15 (warning), 30 (high), 50 (critical)
- Average Method Length: max 30 (warning), 50 (high), 100 (critical)
- Comment Density: 10-50% ideal, 5-60% warning
- Maintainability Index: min 50 (warning), 40 (high), 20 (critical)
- Dead Methods: max 20 ideal, 5 (warning), 10 (high)
- Duplication Ratio: max 10% (warning), 20% (high), 30% (critical)

**Philosophy**: Gradual improvement, prioritizes critical issues, tolerates some technical debt

#### Comparison Table

| Metric | Default | Strict | Relaxed |
|--------|---------|--------|---------|
| Avg Cyclomatic Complexity (warning) | 10 | 5 | 15 |
| Avg Method Length (warning) | 20 | 15 | 30 |
| Comment Density (ideal range) | 20-40% | 25-35% | 10-50% |
| Maintainability Index (warning) | 35 | 80 | 50 |
| Dead Methods (critical) | 10 | 5 | 20 |
| Duplication Ratio (warning) | 5% | 2% | 10% |

---

## Performance Tuning Guide

### 6.1 Understanding Performance Parameters

Mercator's performance is primarily controlled by three parameters:

#### `max_workers`

**What it controls**: Number of parallel worker threads for analyzing files concurrently.

**Default**: CPU count (or 4 if unable to detect)

**Tuning Guidelines**:

- **CPU-bound workloads**: Use `cpu_count` (AST parsing is CPU-intensive)
- **I/O-bound workloads**: Use `cpu_count * 2` (if analysis involves network/disk I/O)
- **Memory-constrained systems**: Use `min(cpu_count, 4)` (limit parallel processing to reduce memory footprint)
- **Network-bound workloads**: Use `cpu_count * 4` (if fetching remote resources)

**Trade-offs**:
- **More workers**: Faster analysis, higher memory usage, higher CPU load
- **Fewer workers**: Slower analysis, lower memory usage, lower CPU load

**Example**:
```bash
# High-performance system (16 cores, 32GB RAM)
export MAX_WORKERS=16

# Memory-constrained CI runner (2 cores, 4GB RAM)
export MAX_WORKERS=2
```

#### `chunk_size`

**What it controls**: Number of files to process in each batch chunk. Files are grouped into chunks before being dispatched to workers.

**Default**: 100 files per chunk

**Tuning Guidelines**:

- **Large repositories (>10k files)**: 200-500 (reduce thread pool dispatch overhead)
- **Medium repositories (1k-10k files)**: 100 (default)
- **Small repositories (<1k files)**: 25-50 (more frequent progress updates)
- **Memory-constrained**: 25 (process fewer files at once)

**Trade-offs**:
- **Larger chunks**: Better throughput, less frequent progress updates, higher memory peaks
- **Smaller chunks**: More frequent progress updates, lower memory peaks, more dispatch overhead

**Example**:
```bash
# Large monorepo (50,000 files)
uv run analyze ./monorepo --chunk-size 500

# Small project (200 files)
uv run analyze ./src --chunk-size 25
```

#### `streaming_threshold`

**What it controls**: File size threshold (in bytes) for switching to streaming mode. Files larger than this threshold are read in chunks instead of loading entirely into memory.

**Default**: 1,048,576 bytes (1MB)

**Tuning Guidelines**:

- **High-memory systems (32GB+)**: 5MB (5 * 1024 * 1024)
- **Standard systems (8GB-16GB)**: 1MB (default)
- **Low-memory systems (<8GB)**: 512KB (512 * 1024)
- **Analyzing minified/bundled JavaScript**: 256KB (256 * 1024)

**Trade-offs**:
- **Higher threshold**: Faster analysis (fewer chunk reads), higher memory usage
- **Lower threshold**: Slower analysis (more chunk reads), lower memory usage

**Example**:
```bash
# High-memory server (64GB RAM)
export STREAMING_THRESHOLD=5242880  # 5MB

# Low-memory laptop (4GB RAM)
export STREAMING_THRESHOLD=524288   # 512KB
```

### 6.2 Tuning by Repository Size

| Repo Size | Files | max_workers | chunk_size | streaming_threshold | Rationale |
|-----------|-------|-------------|------------|---------------------|-----------|
| **Small** | <1k | 2-4 | 25-50 | 1MB | Frequent progress updates, minimize overhead |
| **Medium** | 1k-10k | 4-8 | 100 | 1MB | Balanced default settings |
| **Large** | >10k | 8-16 | 200-500 | 5MB | Maximize throughput, reduce dispatch overhead |
| **Massive** | >100k | 16-32 | 500-1000 | 5MB | Enterprise-scale, dedicated infrastructure |

### 6.3 Tuning by Environment

#### High-Memory Systems (32GB+)

**Characteristics**: Ample RAM, modern CPUs, fast SSD

**Configuration**:
```bash
MAX_WORKERS=16
CHUNK_SIZE=500
STREAMING_THRESHOLD=5242880  # 5MB
```

**Expected Performance**: ~1000-2000 files/second (depending on file size and complexity)

#### Low-Memory Systems (<8GB)

**Characteristics**: Limited RAM, older CPUs, potential swap usage

**Configuration**:
```bash
MAX_WORKERS=2
CHUNK_SIZE=25
STREAMING_THRESHOLD=524288  # 512KB
```

**Expected Performance**: ~100-200 files/second (conservative to avoid OOM errors)

#### CI/CD Runners (Shared Resources)

**Characteristics**: Shared infrastructure, unpredictable resource availability, time limits

**Configuration**:
```bash
MAX_WORKERS=4
CHUNK_SIZE=100
STREAMING_THRESHOLD=1048576  # 1MB
LOG_LEVEL=INFO
CACHE_ANALYSIS=True
```

**Rationale**: Balanced settings, caching enabled to speed up incremental builds, informational logging for debugging

#### Local Development

**Characteristics**: Interactive use, need for responsive feedback, visual progress

**Configuration**:
```bash
MAX_WORKERS=4
CHUNK_SIZE=50
STREAMING_THRESHOLD=1048576  # 1MB
```

**CLI Flags**: `-v` (verbose output), no `--no-progress` (show progress bar)

---

## Scenario-Based Configuration Examples

### 7.1 Large Repository (10k+ files)

**Scenario**: Analyzing a monorepo with 50,000+ files across multiple languages.

**Environment Variables** (`.env`):
```bash
MAX_WORKERS=16
CHUNK_SIZE=500
STREAMING_THRESHOLD=5242880  # 5MB
ANALYSIS_OUTPUT_DIR=./analysis_large_repo
LOG_LEVEL=WARNING
```

**CLI Command**:
```bash
uv run analyze ./monorepo --no-progress --log-file large_repo.log
```

**Performance Expectations**:
- Analysis time: ~5-10 minutes (depending on hardware)
- Memory usage: ~4-8GB peak
- Output: `analysis_large_repo/summary.json` + per-file results

**Rationale**:
- High `max_workers` (16) for maximum parallelism
- Large `chunk_size` (500) to reduce dispatch overhead
- High `streaming_threshold` (5MB) to avoid unnecessary chunking
- `--no-progress` for cleaner log output in non-interactive environments
- `--log-file` for detailed debugging if needed

### 7.2 Memory-Constrained Environment

**Scenario**: Running on a CI runner with 4GB RAM and 2 CPU cores.

**Environment Variables**:
```bash
MAX_WORKERS=2
CHUNK_SIZE=25
STREAMING_THRESHOLD=524288  # 512KB
ANALYSIS_OUTPUT_DIR=./ci_results
LOG_LEVEL=WARNING
```

**CLI Command**:
```bash
uv run analyze ./src --no-progress
```

**Performance Expectations**:
- Analysis time: ~10-20 minutes for 5,000 files
- Memory usage: <1GB peak
- Risk of OOM: Low

**Trade-offs**:
- Slower analysis (conservative settings)
- Lower memory footprint (avoids swapping/OOM)
- Suitable for resource-constrained CI runners

### 7.3 Development/Debugging

**Scenario**: Local development, investigating analysis issues or metric calculations.

**Environment Variables**:
```bash
MAX_WORKERS=1
CHUNK_SIZE=10
STREAMING_THRESHOLD=1048576  # 1MB
LOG_LEVEL=DEBUG
DETAILED_OUTPUT=True
```

**CLI Command**:
```bash
uv run analyze ./src -vvv --log-file debug.log --show-detailed-metrics
```

**Rationale**:
- Single-threaded (`max_workers=1`) for deterministic, easier-to-debug output
- Small chunk size (10) for fine-grained progress visibility
- Maximum verbosity (`-vvv`) to see all internal operations
- `--show-detailed-metrics` to inspect detected code areas for specific metrics
- `--log-file` to capture all output for post-analysis review

**Use Case**: Diagnosing why a specific file fails analysis, understanding metric calculations, validating extractor behavior

### 7.4 CI/CD Pipeline

**Scenario**: Automated analysis in GitHub Actions, GitLab CI, or Jenkins.

**Environment Variables** (set in CI config):
```bash
MAX_WORKERS=4
CHUNK_SIZE=100
STREAMING_THRESHOLD=1048576  # 1MB
ANALYSIS_OUTPUT_DIR=./ci_results
LOG_LEVEL=INFO
CACHE_ANALYSIS=True
```

**CLI Command** (in CI script):
```bash
uv run analyze ./src --no-progress --log-file analysis.log
```

**CI Configuration Example** (GitHub Actions):
```yaml
name: Code Quality Analysis

on: [push, pull_request]

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install UV
        run: pip install uv

      - name: Install dependencies
        run: uv sync

      - name: Run Mercator Analysis
        env:
          MAX_WORKERS: 4
          CHUNK_SIZE: 100
          LOG_LEVEL: INFO
          CACHE_ANALYSIS: true
        run: uv run analyze ./src --no-progress --log-file analysis.log

      - name: Upload Results
        uses: actions/upload-artifact@v3
        with:
          name: analysis-results
          path: ./ci_results/
```

**Exit Codes**: Mercator exits with code 0 on success, non-zero on failure (can be used for fail-fast CI pipelines)

**Rationale**:
- Balanced settings for shared CI infrastructure
- `--no-progress` for cleaner logs in non-interactive environments
- `CACHE_ANALYSIS=True` to speed up incremental builds (only analyze changed files)
- `LOG_LEVEL=INFO` for visibility without debug noise
- Artifacts uploaded for archival and trend analysis

### 7.5 Strict Quality Standards (Greenfield Project)

**Scenario**: New project with high quality standards, zero tolerance for technical debt.

**Metrics Configuration**:
```bash
# Copy strict configuration
cp examples/metricsConfig.strict.json metricsConfig.json
```

**Environment Variables**:
```bash
METRICS_CONFIG_PATH=metricsConfig.json
ANALYSIS_OUTPUT_DIR=./quality_report
LOG_LEVEL=WARNING
```

**CLI Command**:
```bash
uv run analyze ./src
```

**Key Thresholds** (from `metricsConfig.strict.json`):
- Average Cyclomatic Complexity: max 5 (warning)
- Average Method Length: max 15 lines (warning)
- Comment Density: 25-35% ideal
- Maintainability Index: min 80 (warning)
- Dead Methods: 0 ideal, 1 triggers warning
- Duplication Ratio: max 2% (warning)

**Expected Outcome**:
- Most metrics trigger warnings/errors (strict thresholds)
- Forces developers to write short, well-documented, low-complexity code
- Suitable for projects prioritizing long-term maintainability over short-term velocity

**Use Case**: Mission-critical systems, financial applications, safety-critical software

### 7.6 Legacy Codebase Analysis

**Scenario**: Brownfield project with existing technical debt, gradual improvement strategy.

**Metrics Configuration**:
```bash
# Copy relaxed configuration
cp examples/metricsConfig.relaxed.json metricsConfig.json
```

**Environment Variables**:
```bash
METRICS_CONFIG_PATH=metricsConfig.json
ANALYSIS_OUTPUT_DIR=./legacy_analysis
LOG_LEVEL=WARNING
```

**CLI Command**:
```bash
uv run analyze ./src
```

**Key Thresholds** (from `metricsConfig.relaxed.json`):
- Average Cyclomatic Complexity: max 15 (warning), 30 (high)
- Average Method Length: max 30 lines (warning), 50 (high)
- Comment Density: 10-50% acceptable
- Maintainability Index: min 50 (warning), 40 (high)
- Dead Methods: max 20 ideal, 5 (warning)
- Duplication Ratio: max 10% (warning), 20% (high)

**Gradual Improvement Strategy**:
1. **Baseline**: Run analysis with relaxed config to establish baseline metrics
2. **Prioritize**: Focus on critical issues (high/critical severity only)
3. **Refactor**: Address top issues over multiple sprints
4. **Tighten**: Gradually adjust thresholds toward default config
5. **Monitor**: Track metrics over time to measure improvement

**Use Case**: Legacy migration projects, codebases undergoing modernization, inherited projects

### 7.7 Programmatic API Usage

**Scenario**: Embedding Mercator analysis in custom tooling or scripts.

**Python Example**:
```python
from code_analysis.config import AnalysisConfig
from code_analysis.core import analyze_files, create_analysis_summary, AnalysisContext

# Custom configuration
config = AnalysisConfig(
    max_workers=8,
    chunk_size=200,
    streaming_threshold=5 * 1024 * 1024,  # 5MB
    use_streaming=True,
    detailed_output=False,
    language="python",
    output_dir="./custom_results",
    log_level="INFO"
)

# Create analysis context
context = AnalysisContext.create(
    language=config.language,
    output_dir=config.output_dir,
    max_workers=config.max_workers,
    chunk_size=config.chunk_size
)

# Run analysis
results, errors = analyze_files(
    directory="./src",
    context=context
)

# Generate summary
summary = create_analysis_summary(
    results=results,
    errors=errors,
    context=AnalysisContext.create(output_path="./custom_results/summary.json")
)

# Access metrics programmatically
print(f"Analyzed files: {summary.analyzed_files}")
print(f"Average complexity: {summary.codebase_metrics.get('avg_cyclomatic_complexity', 0)}")
print(f"Maintainability index: {summary.codebase_metrics.get('maintainability_index', 0)}")

# Process results
for result in results:
    if result.metrics.get('avg_cyclomatic_complexity', 0) > 10:
        print(f"High complexity: {result.filepath}")
```

**Use Case**: Custom dashboards, IDE integrations, build automation, trend tracking

---

## Configuration Best Practices

### When to Use Environment Variables vs CLI Flags

**Environment Variables**:
- **Use for**: Persistent, project-wide configuration (team standards, infrastructure constraints)
- **Examples**: `MAX_WORKERS`, `METRICS_CONFIG_PATH`, `ANALYSIS_OUTPUT_DIR`
- **Storage**: `.env` file in project root (add to `.gitignore` if environment-specific)

**CLI Flags**:
- **Use for**: One-off overrides, exploratory analysis, quick experiments
- **Examples**: `--language python`, `-vv`, `--show-detailed-metrics`
- **Storage**: Not persisted (command-line only)

**Example Workflow**:
```bash
# Team-wide defaults in .env
MAX_WORKERS=8
CHUNK_SIZE=200
METRICS_CONFIG_PATH=metricsConfig.json

# Individual developer overrides via CLI
uv run analyze ./src --language python -vv  # Override language, verbosity
```

### Version Controlling metricsConfig.json

**Best Practices**:

1. **Commit Default Config**: Version control `metricsConfig.json` as the team's agreed-upon quality standards
2. **Use Examples**: Provide `examples/metricsConfig.strict.json` and `examples/metricsConfig.relaxed.json` for reference
3. **Document Changes**: Include rationale in commit messages when adjusting thresholds
4. **Review Threshold Changes**: Treat threshold adjustments like code changes (require peer review)
5. **Avoid Local Overrides**: Don't commit developer-specific configurations (use `METRICS_CONFIG_PATH` env var instead)

**Example**:
```bash
# .gitignore
.env                          # Environment-specific configuration
metricsConfig.local.json      # Developer overrides

# Committed files
metricsConfig.json            # Team standards
examples/metricsConfig.strict.json
examples/metricsConfig.relaxed.json
```

### Team-Wide Configuration Standards

**Recommendations**:

1. **Document Configuration**: Maintain a `docs/CONFIGURATION.md` explaining team's choices
2. **Align with Standards**: Match thresholds to team's existing coding standards
3. **Gradual Adoption**: Start with relaxed thresholds, tighten over time
4. **Metric Weights**: Prioritize metrics aligned with team values (e.g., weight `documentation_coverage` highly if docs are important)
5. **CI/CD Integration**: Enforce thresholds in CI/CD pipelines to prevent regressions

**Example Team Standards Document**:
```markdown
# Code Quality Standards

## Metrics Configuration
- **Configuration File**: `metricsConfig.json`
- **Philosophy**: Balanced quality, prioritize maintainability over strictness

## Key Thresholds
- Average Cyclomatic Complexity: ≤10 (warning at 10, critical at 50)
- Method Length: ≤20 lines average (warning at 20, critical at 50)
- Comment Density: 20-40% ideal
- Dead Methods: 0 ideal (warning at 1, critical at 10)

## CI/CD Enforcement
- All PRs must pass analysis (no critical issues)
- High severity issues require justification
- Warnings tracked but don't block merges
```

### Incremental Threshold Tightening for Legacy Code

**Strategy for Gradual Improvement**:

1. **Establish Baseline**: Run analysis with `metricsConfig.relaxed.json` to measure current state
2. **Fix Critical Issues**: Address critical severity issues first (security, dead code, extreme complexity)
3. **Set Achievable Targets**: Adjust thresholds to slightly better than current baseline
4. **Iterate**: Every sprint or release, tighten thresholds by 10-20%
5. **Measure Progress**: Track metrics over time (use `scripts/self_analysis.py` for trending)

**Example Progression** (over 6 months):

| Metric | Month 0 (Baseline) | Month 2 | Month 4 | Month 6 (Target) |
|--------|-------------------|---------|---------|------------------|
| Avg Cyclomatic Complexity (warning) | 20 | 18 | 15 | 12 |
| Avg Method Length (warning) | 40 | 35 | 30 | 25 |
| Dead Methods (critical) | 30 | 25 | 20 | 15 |
| Duplication Ratio (warning) | 15% | 12% | 10% | 8% |

**Configuration Files**:
```bash
# Month 0
cp examples/metricsConfig.relaxed.json metricsConfig.json

# Month 2 (custom adjustments)
# Manually edit metricsConfig.json to tighten thresholds by 10%

# Month 6
cp metricsConfig.json metricsConfig.json  # Approaching default standards
```

---

## Schema Validation

### How Validation Works

Mercator validates `metricsConfig.json` against `metricsConfig.schema.json` automatically when the `jsonschema` package is installed. Validation ensures:

- All required fields are present
- Types are correct (numbers, strings, booleans)
- Severity definitions are valid (single values or ranges)
- Metric types are one of: `"average"`, `"total"`, `"percentage"`

**Installation**:
```bash
uv sync  # jsonschema is included in dependencies
```

**Validation Behavior**:
- Automatically performed when loading metrics configuration (`AnalysisConfig.load_metrics_config()`)
- Raises `ConfigurationError` with detailed error messages on validation failure
- Gracefully skips validation if `jsonschema` is unavailable (logs warning)

### Common Validation Errors

#### 1. Invalid Metric Type

**Error**:
```
ConfigurationError: Invalid metrics configuration at 'metrics -> avg_cyclomatic_complexity -> type':
'total' is not one of ['average', 'total', 'percentage']
Schema path: properties -> metrics -> patternProperties -> .* -> properties -> type -> enum
```

**Cause**: Typo in `type` field (e.g., `"totall"` instead of `"total"`)

**Fix**:
```json
{
  "avg_cyclomatic_complexity": {
    "type": "average"  // Correct: "average", "total", or "percentage"
  }
}
```

#### 2. Missing Required Field

**Error**:
```
ConfigurationError: Invalid metrics configuration at 'metrics -> loc':
'description' is a required property
Schema path: properties -> metrics -> patternProperties -> .* -> required
```

**Cause**: Omitted required field (e.g., missing `description`)

**Fix**:
```json
{
  "loc": {
    "min": 200,
    "max": 400,
    "type": "total",
    "severity": { ... },
    "description": "Total lines of code"  // Add missing field
  }
}
```

#### 3. Invalid Severity Format

**Error**:
```
ConfigurationError: Invalid metrics configuration at 'metrics -> comment_density -> severity -> warning':
[15] is not valid under any of the given schemas
Schema path: properties -> metrics -> patternProperties -> .* -> properties -> severity -> patternProperties -> .* -> anyOf
```

**Cause**: Incorrect severity format (single value instead of range, or vice versa)

**Fix**:
```json
{
  "comment_density": {
    "severity": {
      "warning": [15, 45]  // Use range format for "sweet spot" metrics
      // OR
      "warning": 15  // Use single value for "higher is worse" metrics
    }
  }
}
```

#### 4. Invalid Number Type

**Error**:
```
ConfigurationError: Invalid metrics configuration at 'weights -> avg_cyclomatic_complexity':
'10.5' is not of type 'integer'
Schema path: properties -> weights -> patternProperties -> .* -> type
```

**Cause**: Weight value is not an integer

**Fix**:
```json
{
  "weights": {
    "avg_cyclomatic_complexity": 10  // Use integer, not float
  }
}
```

### How to Fix Configuration Issues

1. **Read the Error Message**: Identifies the exact location of the issue (`metrics -> avg_cyclomatic_complexity -> type`)
2. **Check Schema**: Review `metricsConfig.schema.json` for expected format
3. **Validate Manually**: Use a JSON schema validator (e.g., https://www.jsonschemavalidator.net/)
4. **Compare to Examples**: Reference `examples/metricsConfig.strict.json` or `metricsConfig.json` for correct format
5. **Re-run Analysis**: Test configuration with `uv run analyze ./src`

**Example Debugging Workflow**:
```bash
# 1. Validate configuration manually
python -c "from code_analysis.config import get_default_config; get_default_config().load_metrics_config()"

# 2. If validation fails, fix configuration
# Edit metricsConfig.json

# 3. Re-validate
python -c "from code_analysis.config import get_default_config; get_default_config().load_metrics_config()"

# 4. Run analysis
uv run analyze ./src
```

---

## Troubleshooting Configuration

### Configuration Not Taking Effect

**Symptom**: Changed configuration settings, but analysis uses old values.

**Possible Causes**:

1. **Wrong `.env` Location**: `.env` file not in project root
   - **Fix**: Move `.env` to project root (same directory as `metricsConfig.json`)

2. **CLI Flags Override Env Vars**: CLI flags have higher precedence
   - **Fix**: Remove conflicting CLI flags, or accept CLI override

3. **Cached Configuration**: Singleton configuration loaded before changes
   - **Fix**: Restart analysis (exit and re-run `uv run analyze`)

4. **Typo in Variable Name**: Environment variable name misspelled
   - **Fix**: Check exact variable names in [Environment Variables Reference](#environment-variables-reference)

**Debugging**:
```bash
# Verify environment variables are loaded
python -c "from code_analysis.config import get_default_config; print(get_default_config().__dict__)"

# Check which configuration file is being used
python -c "import os; print(os.path.abspath('metricsConfig.json'))"
```

### Performance Issues

#### Analysis Too Slow

**Symptoms**: Analysis takes hours for moderate-sized repositories.

**Possible Causes**:

1. **Too Few Workers**: `max_workers` is too low
   - **Fix**: Increase `MAX_WORKERS` to match CPU count

2. **Small Chunk Size**: Processing too few files per batch
   - **Fix**: Increase `--chunk-size` to 200-500

3. **Disk I/O Bottleneck**: Slow HDD or network drive
   - **Fix**: Copy repository to local SSD before analysis

4. **Verbose Logging**: Debug logging slows down analysis
   - **Fix**: Reduce verbosity (`LOG_LEVEL=WARNING` or no `-v` flag)

**Performance Tuning**:
```bash
# Before tuning
uv run analyze ./src  # Baseline: 10 minutes for 5,000 files

# After tuning (increase workers and chunk size)
MAX_WORKERS=16
CHUNK_SIZE=500
uv run analyze ./src  # Improved: 2-3 minutes for 5,000 files
```

#### Analysis Runs Out of Memory

**Symptoms**: Python crashes with `MemoryError` or OS kills process (OOM).

**Possible Causes**:

1. **Too Many Workers**: Parallel processing exceeds available RAM
   - **Fix**: Decrease `MAX_WORKERS` to 2-4

2. **Large Chunk Size**: Loading too many files into memory at once
   - **Fix**: Decrease `--chunk-size` to 25-50

3. **High Streaming Threshold**: Large files loaded entirely into memory
   - **Fix**: Decrease `STREAMING_THRESHOLD` to 512KB or 256KB

**Memory-Constrained Configuration**:
```bash
MAX_WORKERS=2
CHUNK_SIZE=25
STREAMING_THRESHOLD=524288  # 512KB
uv run analyze ./src
```

### Threshold Tuning Strategies

#### Too Many False Positives (Warnings/Errors)

**Symptom**: Analysis flags many issues, but they don't reflect actual problems.

**Strategies**:

1. **Use Relaxed Config**: Start with `examples/metricsConfig.relaxed.json`
2. **Adjust Specific Metrics**: Increase thresholds for noisy metrics
3. **Review `higherIsBetter`**: Ensure inverted metrics (e.g., `maintainability_index`) have correct flag
4. **Increase Severity Thresholds**: Make warnings less sensitive

**Example Adjustment**:
```json
{
  "avg_cyclomatic_complexity": {
    "severity": {
      "warning": 15,   // Increase from 10
      "high": 25,      // Increase from 20
      "critical": 60   // Increase from 50
    }
  }
}
```

#### Too Few Warnings (Missing Real Issues)

**Symptom**: Analysis passes, but code has obvious quality problems.

**Strategies**:

1. **Use Strict Config**: Switch to `examples/metricsConfig.strict.json`
2. **Lower Thresholds**: Make warnings more sensitive
3. **Increase Metric Weights**: Prioritize important metrics in quality score
4. **Enable More Metrics**: Add metrics that weren't previously tracked

**Example Adjustment**:
```json
{
  "duplication_ratio": {
    "severity": {
      "warning": 3,    // Decrease from 5
      "high": 6,       // Decrease from 10
      "critical": 12   // Decrease from 20
    }
  },
  "weights": {
    "duplication_ratio": 10  // Increase weight from 9
  }
}
```

### Common Mistakes

1. **Setting `max_workers` Too High**: Causes memory exhaustion
   - **Fix**: Don't exceed 2x CPU count

2. **Using Single Value for Range Metrics**: `comment_density` requires `[min, max]` format
   - **Fix**: Use range format: `"warning": [15, 45]`

3. **Forgetting `higherIsBetter`**: Inverted metrics (maintainability index) need this flag
   - **Fix**: Add `"higherIsBetter": true`

4. **Inconsistent Metric Names**: Weights section uses different metric names than metrics section
   - **Fix**: Ensure exact name match between sections

5. **Decimal Weights**: Schema expects integers for weights
   - **Fix**: Use whole numbers (e.g., `10` not `10.5`)

---

## Additional Resources

- **User Guide**: See `docs/USER_GUIDE.md` for end-to-end usage instructions
- **Metrics Reference**: See `docs/METRICS_REFERENCE.md` for detailed metric definitions
- **Schema**: See `metricsConfig.schema.json` for JSON schema validation rules
- **Examples**: See `examples/` directory for pre-configured setups
- **CLAUDE.md**: See project root for developer-focused configuration guidance

---

## Quick Reference Card

### Common Commands

```bash
# Basic analysis
uv run analyze .

# Language-specific
uv run analyze ./src --language python

# Performance-tuned (large repo)
MAX_WORKERS=16 CHUNK_SIZE=500 uv run analyze ./monorepo

# CI/CD mode
uv run analyze ./src --no-progress --log-file build.log

# Debugging
uv run analyze ./src -vvv --show-detailed-metrics
```

### Configuration Files

| File | Purpose | Location |
|------|---------|----------|
| `metricsConfig.json` | Default metrics thresholds | Project root |
| `examples/metricsConfig.strict.json` | Strict quality standards | examples/ |
| `examples/metricsConfig.relaxed.json` | Legacy code tolerances | examples/ |
| `.env` | Environment variables | Project root |
| `metricsConfig.schema.json` | Schema validation | Project root |

### Key Environment Variables

```bash
MAX_WORKERS=8                    # Parallel workers
CHUNK_SIZE=200                   # Files per batch
STREAMING_THRESHOLD=1048576      # 1MB streaming threshold
METRICS_CONFIG_PATH=metricsConfig.json
LOG_LEVEL=WARNING
```

### Tuning Cheat Sheet

| Scenario | max_workers | chunk_size | streaming_threshold |
|----------|-------------|------------|---------------------|
| Default | cpu_count | 100 | 1MB |
| Large Repo | 16 | 500 | 5MB |
| Low Memory | 2 | 25 | 512KB |
| CI/CD | 4 | 100 | 1MB |
| Debug | 1 | 10 | 1MB |

---

**Version**: 1.0.0
**Last Updated**: 2025-01-14
**Maintainer**: Mercator Development Team
