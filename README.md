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

# Setting Up the Python Environment

Follow these steps to set up your Python environment for this project:

1. **Install Python 3.11.8**  
   Use [pyenv](https://github.com/pyenv/pyenv) or your preferred method to install Python 3.11.8.

   ```bash
   pyenv install 3.11.8
   pyenv local 3.11.8
   ```

2. **Install Poetry**  
   If you don't have Poetry, install it:

   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

   Or see [Poetry installation docs](https://python-poetry.org/docs/#installation).

3. **Install Project Dependencies**  
   From the project root (`/Users/michael.vandyke/Dev/mercator`):

   ```bash
   poetry install
   ```

4. **Activate the Poetry Shell**  
   This ensures you are using the correct environment:

   ```bash
   poetry env activate
   ```

5. **Verify Installation**  
   Check that you can run Python, pytest, and pylint:

   ```bash
   python --version
   poetry run pytest
   poetry run pylint code_analysis
   ```

6. **Troubleshooting**  
   - If you get `ModuleNotFoundError`, ensure you are inside the poetry shell or use `poetry run`.
   - If you change dependencies in `pyproject.toml`, run `poetry install` again.

---

**Note:**  
- For VS Code, select the Poetry environment as your Python interpreter (`.venv/bin/python` inside your project).
- If you need to rebuild the environment, you can remove `.venv` and run `poetry install` again.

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

## Project Plan

Step-by-Step Plan
Core Structure

Create a code_analysis package with submodules for analyzers, extractors, metrics, code smells, models, config, logging, and CLI.
Use a plugin/registry pattern for analyzers and extractors.
Support C#, Python, Ruby, JavaScript, and TypeScript (TypeScript as JS superset).
AST Integration

Integrate with Tree-Sitter via the provided ASTParser (#sym:ASTParser).
Analysis Features

Implement dependency graph analysis (including external dependency resolution).
Implement documentation extraction.
Implement class/function extraction.
Implement metrics (cyclomatic complexity, maintainability index, etc.).
Implement code smell detection.
Output & Persistence

Use Pydantic models for all outputs.
Serialize results to JSON and keep in memory.
Write results to disk, supporting resumability (skip analyzed files).
Integration

All analyzers and extractors are importable as modules.
Provide CLI entry points with progress bars and summary reports.
Extensibility

Use a plugin/registry pattern for easy addition of new languages and analysis types.
Testing

Use pytest with real code samples for all supported languages.
Provide fixtures for sample repositories and files.
Error Handling

Collect and report all issues at the end of analysis.
Configuration

Use environment variables for configuration.
Logging

Use structured logging with Python logging best practices.
Parallelism

Support parallel analysis of files.

## Additional Features
Incremental Analysis & Caching

Should we implement file hashing or timestamp checks to skip unchanged files, in addition to persisting results?
Plugin System

Should plugins be loaded dynamically (e.g., via entry points or config), or is static registration sufficient for now?
Schema Versioning

Should the output Pydantic models include a schema version for future compatibility?
Visualization

Should we include optional graph visualization (e.g., Graphviz output) for dependency graphs?
API Integration

Should the package expose a REST/gRPC API for remote analysis, or is CLI/module import sufficient for now?
Security

Should we sandbox or restrict code execution in any way, especially for dynamic analysis or metric calculation?
Language Detection

Should the analyzer auto-detect language per file, or require explicit configuration?
Custom Rules

Should users be able to define custom code smells or metrics via config or plugins?
Output Storage

Should results be stored in a specific directory structure (e.g., mirroring repo layout), or is a flat structure sufficient?
Resource Limits

Should there be configurable resource limits (memory, CPU) for parallel analysis?

## Example Output

After running the CLI, you will see output similar to:

```
===== Analysis Summary =====
Analyzed files: 35
Failed files: 0
No errors.
```

Each analyzed file will have a corresponding JSON file in the `analysis_results/` directory, e.g.:

```
analysis_results/sample.cs.json
```

A summary file is also written:

```
analysis_results/summary.json
```

## Sample Workflow

1. **Install dependencies:**
   ```zsh
   poetry install
   ```
2. **Run analysis:**
   ```zsh
   poetry run python -m code_analysis.cli
   ```
3. **View results:**
   - Check the console for a summary.
   - Inspect the `analysis_results/` directory for per-file and summary JSON outputs.

## Original Prompt:
Create a code analysis package. The responsibility of this package is to provide tools for analyzing source code repositories using Abstract Syntax Trees (ASTs). The ASTs are created using Tree-Sitter in the #sym:ASTParser file. This functionality is a part of a larger application that generates comprehensive developer documentation and architectual diagrams used by developers onboarding into a project for the first time. Follow the following rules:

When refactoring, ensure that the code is compartmentalized, modular, and clean. The code should contain unit tests and should have no linting errors as reported by pylint. Use pytest and use real code samples.
The code analyzer should support the following languages: C#, Python, Ruby, and Javascript/Typescript. Typescript should be handled as a superset of Javascript.
I would like the following analysis features in this priority order: Dependency graphs, documentation extraction, class/function extraction, metrics, and code smells. For metrics: Cyclomatic complexity, maintainability index, and other "code quality" metrics are more important.
I could like the output to be in structured objects, such as Pydantic models. The output should be written to disk to preserve and in memory, I want to ensure that if the script fails we do not have to analyze all of the files again, just to analyze the files that we haven't analyzed yet.
The integration points should be callable as standalone scripts and imported as modules.
The design should make it easy to support new languages and analysis types in the future.
For error handling when the analyzers fail to analyze a file, collect the failures and report the issues at the end.
The code analysis should be configurable, using environment variables.
There should be structured logging, using python logging best practices.
The design should allow for parallel analysis to increase the speed of the analysis.
The dependency graphs should attempt to resolve external dependencies, because some of the codebases that we will be analyzing will reference other microservices or apis from across the company.
CLI features like progress bars and summary reports would be nice.
Here's a rough idea for the package design plan:

Features (Priority Order)
Dependency Graphs:
Analyze and represent dependencies between modules, classes, and functions, including attempts to resolve external (third-party, microservice, or API) dependencie
s.
Documentation Extraction:
Extract docstrings, comments, and documentation blocks.
Class/Function Extraction:
Identify and extract classes, functions, and their signatures.
Metrics:
Focus on cyclomatic complexity, maintainability index, and other code quality metrics.
** Code Smells:**
Detect a standard set of common code smells (e.g., long methods, large classes).
Output
All outputs are structured as Pydantic models.
Results are serialized to JSON and Python objects. Results are written to disk (for persistence and resumability) and kept in memory.
Integration
All analyzers and extractors are importable as modules.
CLI entry points for standalone analysis, with progress bars and summary reports.
Extensibility
Plugin/registry pattern for analyzers and extractors.
Easy to add new languages and analysis types.
Testing
Use pytest.
Use real code samples for all supported languages.
Test fixtures for sample repositories and files.
Error Handling
Collect and report all issues (errors, warnings) at the end of analysis.
Configuration
Configuration is done via environment variables.
Logging
Structured logging using Python logging best practices.
Parallelism
Design supports parallel analysis of files to improve speed.
Language Support
C#, Python, Ruby, JavaScript, and TypeScript (TypeScript handled as a superset of JavaScript).
Before continuing consider other ideas that I have not considered and ask me questions, once the plan is approved by me we can continue.