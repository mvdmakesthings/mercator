# Mercator - Code Analysis Toolkit

A modular, extensible toolkit for analyzing source code repositories using Abstract Syntax Trees (ASTs) powered by Tree-Sitter. Designed to generate comprehensive developer documentation and architectural diagrams, this toolkit is ideal for onboarding developers and improving code quality across multiple languages.

## Features

- **Dependency Graphs:** Analyze and represent dependencies between modules, classes, and functions, including external dependencies.
- **Documentation Extraction:** Extract docstrings, comments, and documentation blocks.
- **Class/Function Extraction:** Identify and extract classes, functions, and their signatures.
- **Metrics:** Calculate cyclomatic complexity, maintainability index, and other code quality metrics.
- **Code Smells:** Detect common code smells (e.g., long methods, large classes).
- **Parallel Analysis:** Analyze files in parallel for speed.
- **Structured Output:** All results are structured as Pydantic models and serialized to JSON.
- **CLI and Module Support:** Use as a standalone CLI or import as a Python module.
- **Extensible:** Plugin/registry pattern for analyzers and extractors.
- **Configurable:** Configure via environment variables.
- **Structured Logging:** Uses Python logging best practices.
- **Resumable:** Skips already-analyzed files for efficient re-runs.

## Supported Languages

- Python
- JavaScript / TypeScript
- C#
- Ruby

## Installation

```bash
# Using Poetry
poetry install
```

## Usage

### CLI

```bash
poetry run python -m code_analysis.cli
```

### As a Module

```python
from code_analysis.cli import main
main()
```

## Configuration

Configuration is managed via environment variables. See `code_analysis/config.py` for available options.

## Development

- Linting: `poetry run pylint code_analysis`
- Testing: `poetry run pytest`

## Project Structure

- `code_analysis/` - Core package modules
- `tests/` - Pytest-based tests and fixtures

## License

MIT License

---

**Note:** This project is under active development. Contributions and feedback are welcome!
