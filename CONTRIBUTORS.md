# Contributing to Mercator

Thank you for your interest in contributing to Mercator! We welcome contributions from the community to improve the toolkit, add new features, and fix bugs. Please read the following guidelines to help you get started and ensure a smooth contribution process.

## Developer Environment Setup

Before contributing, set up your development environment:

1. **Install Python 3.11.8**
   - Use [pyenv](https://github.com/pyenv/pyenv) or your preferred method:
     ```zsh
     pyenv install 3.11.8
     pyenv local 3.11.8
     ```
2. **Install UV**
   - UV is a fast Python package installer and resolver. Install using:
     ```zsh
     # macOS/Linux (recommended)
     curl -LsSf https://astral.sh/uv/install.sh | sh

     # Or via pip
     pip install uv

     # Or via Homebrew (macOS)
     brew install uv
     ```
   - Or see [UV installation docs](https://docs.astral.sh/uv/).
3. **Install Project Dependencies**
   - From the project root:
     ```zsh
     uv sync
     ```
   - This will create a virtual environment and install all dependencies (including dev dependencies).
4. **Verify Installation**
   - Check that you can run Python and the test suite:
     ```zsh
     python --version
     uv run pytest
     uv run pylint code_analysis
     ```

## How to Contribute

1. **Fork the Repository**
   - Click the "Fork" button on GitHub and clone your fork locally.

2. **Create a Branch**
   - Create a new branch for your feature or bugfix:
     ```zsh
     git checkout -b my-feature
     ```

3. **Install Dependencies**
   - Use UV to install dependencies:
     ```zsh
     uv sync
     ```

4. **Write Code**
   - Follow the existing code style and structure.
   - Add or update tests for your changes (see the `tests/` directory).
   - Ensure your code passes linting:
     ```zsh
     uv run pylint code_analysis
     ```
   - Run all tests:
     ```zsh
     uv run pytest
     ```

5. **Document Your Changes**
   - Update the `README.md` or add docstrings as needed.
   - If you add a new module or feature, provide usage examples.

6. **Commit and Push**
   - Write clear, descriptive commit messages.
   - Push your branch to your fork:
     ```zsh
     git push origin my-feature
     ```

7. **Open a Pull Request (PR)**
   - Go to the main Mercator repository and open a PR from your branch.
   - Fill out the PR template, describing your changes and why they are needed.
   - Link any related issues.

## Pull Request Rules

- **Tests and Linting:** All PRs must pass the test suite and linting checks before merging.
- **Small, Focused PRs:** Keep PRs focused on a single feature or fix. Large PRs are harder to review.
- **Code Review:** All PRs require at least one approval from a maintainer.
- **Documentation:** PRs that add new features or modules must include documentation updates.
- **No Breaking Changes:** Avoid breaking backward compatibility unless discussed with maintainers.
- **Descriptive Commits:** Use clear, meaningful commit messages.

## Best Practices

- Follow PEP8 and project linting rules.
- Write clear, concise docstrings and comments.
- Add or update tests for all new features and bugfixes.
- Use environment variables for configuration (see `code_analysis/config.py`).
- Keep code modular and extensible.
- Use structured logging for new modules.

## Getting Help

- If you have questions, open an issue or start a discussion on GitHub.
- For major changes, open an issue to discuss your proposal before starting work.

## Code of Conduct

Please be respectful and inclusive. See the [Contributor Covenant](https://www.contributor-covenant.org/) for guidelines.

## Private Distribution Instructions

### Overview
This project is not intended for public distribution. All code, documentation, and related materials are to be treated as proprietary and confidential.

### Distribution Guidelines
1. **Access Control**: Only authorized team members with proper credentials should have access to the repository.
2. **Sharing Code**: Do not share code snippets, screenshots, or any project-related materials outside the authorized team.
3. **Local Development**: Ensure your local environment is secure when working with project files.
4. **Credentials**: Never commit or share API keys, passwords, or other credentials.
5. **Client Materials**: Any client-specific materials must follow additional confidentiality requirements as specified in relevant contracts.

### When in Doubt
If you are uncertain about sharing any aspect of the project, please consult with the project lead or repository maintainer first.

---

Thank you for helping make Mercator better!
