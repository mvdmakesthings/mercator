# Mercator - Code Analysis Toolkit

Mercator is a modular, extensible toolkit for analyzing source code repositories using Abstract Syntax Trees (ASTs) powered by Tree-Sitter. It is designed to generate actionable code quality metrics and code structure understanding.

---

## Features

- **Dependency Graphs:** Analyze and represent dependencies between modules, classes, and functions, including attempts to resolve external dependencies.
- **Documentation Extraction:** Extract docstrings, comments, and documentation blocks.
- **Class/Function Extraction:** Identify and extract classes, functions, and their signatures.
- **Metrics:** Calculate cyclomatic complexity, maintainability index, Halstead metrics, LCOM, RFC, CBO, method length, code churn, and more.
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

## Quick Setup

For a streamlined installation process, we've created a setup script that handles dependency checks, installation, and initial configuration.

### One-Command Installation

```bash
curl -fsSL https://raw.githubusercontent.com/internal/mercator/main/setup.sh | bash
```

Or, if you've already cloned the repository:

```bash
./setup.sh
```

The setup script will:

1. Check for required dependencies (Node.js v14+, npm, git)
2. Create a `.env` file from the example template
3. Install project dependencies
4. Set up the database
5. Build the project
6. Run verification tests

After running the setup script, you'll need to:

1. Update the `.env` file with your actual credentials
2. Run `npm start` to start the development server

### Manual Setup

If you prefer to set up manually, follow these steps:

1. Clone the repository
2. Copy `.env.example` to `.env` and update with your credentials
3. Run `npm install`
4. Run `npm run db:setup`
5. Run `npm run build`
6. Start the server with `npm start`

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
  - `analyzers/` - Language analyzers (e.g., CSharpAnalyzer)
  - `metrics_extractor/` - Metrics calculation modules
  - `extractors/` - Documentation and dependency extractors
  - `detectors/` - Code smell detectors
  - `models.py` - Pydantic models for structured output
  - `cli.py` - CLI entry point
  - `config.py` - Environment-based configuration
  - `registry.py` - Analyzer registry
- `analysis_results/` - Output directory for analysis results
- `tests/` - Pytest-based tests and fixtures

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
