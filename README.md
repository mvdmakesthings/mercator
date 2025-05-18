# Mercator - Code Analysis Toolkit

Mercator is a modular, extensible toolkit for analyzing source code repositories using Abstract Syntax Trees (ASTs) powered by Tree-Sitter. It is designed to generate comprehensive developer documentation, architectural diagrams, and actionable code quality metrics. Mercator is ideal for onboarding developers and improving code quality across multiple languages.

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
# Using Poetry
poetry install
```

### Python Environment Setup

1. **Install Python 3.11.8**
   ```zsh
   pyenv install 3.11.8
   pyenv local 3.11.8
   ```
2. **Install Poetry**
   ```zsh
   curl -sSL https://install.python-poetry.org | python3 -
   ```
3. **Install Project Dependencies**
   ```zsh
   poetry install
   ```
4. **Activate the Poetry Shell**
   ```zsh
   poetry shell
   ```
5. **Verify Installation**
   ```zsh
   python --version
   poetry run pytest
   poetry run pylint code_analysis
   ```

---

## Usage

### CLI Usage

Analyze a directory (default: current directory):

```zsh
poetry run analyze [DIRECTORY]
```

- Example: `poetry run analyze ./src`
- Output: Results are written to `analysis_results/` as JSON files, with a summary printed to the console.

#### CLI Options
- `DIRECTORY` (positional): Directory to analyze (default: current directory)
- `--language`: Only analyze files of this language (e.g. `csharp`)
- `--output-format`: Output format (default: `json`)

### As a Python Module

```python
from code_analysis.cli import main
main()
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
- `LOG_LEVEL`: Logging level (default: `INFO`)
- `RESUME`: Skip already-analyzed files (default: `True`)

Set environment variables in your shell or `.env` file:
```zsh
export ANALYSIS_OUTPUT_DIR=custom_results
export MAX_WORKERS=8
```

---

## Development & Automation

- **Linting:**
  ```zsh
  poetry run lint
  ```
- **Testing:**
  ```zsh
  poetry run test
  ```
- **Run Analysis:**
  ```zsh
  poetry run analyze [DIRECTORY]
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
- [ ] Visualization of dependency graphs (optional)
- [ ] REST/gRPC API integration (optional)
- [ ] Incremental analysis & caching
- [ ] Custom rules/plugins

---

## License

MIT License

---

## Example Workflow

1. **Install dependencies:**
   ```zsh
   poetry install
   ```
2. **Run analysis:**
   ```zsh
   poetry run analyze ./my_project
   ```
3. **View results:**
   - Check the console for a summary and metrics.
   - Inspect the `analysis_results/` directory for per-file and summary JSON outputs.

---

## Contributing

Contributions, bug reports, and feature requests are welcome! Please open an issue or submit a pull request.

---

## Contact

For questions or support, contact [Michael VanDyke](mailto:me@mjvandyke.com).