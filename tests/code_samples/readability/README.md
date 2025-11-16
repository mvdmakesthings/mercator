# Readability Metrics Test Fixtures

This directory contains test fixtures for the ReadabilityExtractor, organized by the dimension of readability being tested.

## Directory Structure

```
readability/
├── identifiers/     # Identifier quality tests
├── comments/        # Comment quality tests (TODO ratio, commented code)
├── strings/         # String literal usage tests (f-strings, template literals)
└── integration/     # Multi-language, complex integration tests
```

## Fixture Guidelines

### Identifiers Directory

Test cases for identifier naming quality:
- **Good identifiers**: `good_python_names.py`, `good_javascript_names.js`
  - Meaningful names (calculate_total, UserAccount)
  - Appropriate length (4-20 characters)
  - Consistent conventions (snake_case for Python, camelCase for JS)
- **Poor identifiers**: `poor_single_letter.py`, `poor_abbreviations.js`
  - Single letters (x, y, z)
  - Generic names (temp, data, obj)
  - Meaningless prefixes (my_variable, the_function)
- **Mixed quality**: `mixed_identifiers.py`

### Comments Directory

Test cases for comment quality:
- **TODO markers**: `high_todo_ratio.py` (many TODO/FIXME)
- **Commented code**: `commented_out_code.py` (dead code in comments)
- **Clean comments**: `good_documentation.py` (no TODOs, no commented code)
- **Mixed**: `mixed_comment_quality.py`

### Strings Directory

Test cases for string literal formatting:
- **Python f-strings**: `python_fstrings.py` (modern f"..." formatting)
- **Python old style**: `python_old_format.py` (% and .format())
- **JavaScript template literals**: `javascript_templates.js` (backtick syntax)
- **JavaScript concatenation**: `javascript_concat.js` (+ operator)
- **C# interpolation**: `csharp_interpolation.cs` ($"..." syntax)

### Integration Directory

Complete, realistic code samples:
- **High quality**: `high_quality_python.py` (all metrics score >80)
- **Low quality**: `low_quality_javascript.js` (all metrics score <40)
- **Mixed**: `mixed_quality_csharp.cs`
- **Multi-language**: Various language examples

## Naming Conventions

- Use descriptive names: `good_python_names.py` not `test1.py`
- Include language extension: `.py`, `.js`, `.ts`, `.cs`, `.rb`
- Prefix with quality indicator: `good_`, `poor_`, `mixed_`, `high_`, `low_`
- Group related tests: `python_fstrings.py`, `python_old_format.py`

## Usage in Tests

Reference these fixtures in `test_readability_extractor.py`:

```python
import os
FIXTURES_DIR = "tests/code_samples/readability"

def load_fixture(subdir: str, filename: str) -> str:
    path = os.path.join(FIXTURES_DIR, subdir, filename)
    with open(path) as f:
        return f.read()

# Example usage
def test_good_identifiers():
    code = load_fixture("identifiers", "good_python_names.py")
    result = extractor.extract(code, classes, functions, ast_root)
    assert result["identifier_quality_score"] > 80
```

## Expected Metrics by Quality Level

### High Quality (>80 score)
- identifier_quality_score: 80-100
- todo_comment_ratio: 0-5%
- commented_code_lines: 0
- fstring_usage_percent: 80-100% (Python)

### Medium Quality (50-80 score)
- identifier_quality_score: 50-80
- todo_comment_ratio: 5-15%
- commented_code_lines: 1-5
- fstring_usage_percent: 50-80%

### Low Quality (<50 score)
- identifier_quality_score: <50
- todo_comment_ratio: >15%
- commented_code_lines: >5
- fstring_usage_percent: <50%
