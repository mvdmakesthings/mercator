# Mercator Examples and Tutorials

This guide provides step-by-step tutorials and real-world examples showing how to use Mercator in different scenarios. Each tutorial includes complete commands, expected output, and interpretation guidance.

## Table of Contents

1. [Introduction](#introduction)
2. [Tutorial 1: Analyzing a New Python Project](#tutorial-1-analyzing-a-new-python-project)
3. [Tutorial 2: Analyzing a Legacy JavaScript Codebase](#tutorial-2-analyzing-a-legacy-javascript-codebase)
4. [Tutorial 3: Setting Up Quality Gates for CI/CD](#tutorial-3-setting-up-quality-gates-for-cicd)
5. [Tutorial 4: TypeScript Codebase with Strict Type Safety](#tutorial-4-typescript-codebase-with-strict-type-safety)
6. [Tutorial 5: Identifying Security Issues with SAST](#tutorial-5-identifying-security-issues-with-sast)
7. [Tutorial 6: Tracking Technical Debt with SQALE](#tutorial-6-tracking-technical-debt-with-sqale)
8. [Programmatic API Usage Examples](#programmatic-api-usage-examples)
9. [Advanced Examples](#advanced-examples)
10. [Common Patterns and Recipes](#common-patterns-and-recipes)

---

## Introduction

### How to Use This Guide

This guide is organized as a series of hands-on tutorials, each focusing on a specific use case. You can work through them sequentially or jump to the scenario that best matches your needs.

Each tutorial includes:
- **Scenario**: The problem you're trying to solve
- **Step-by-step instructions**: Complete commands with explanations
- **Sample output**: What you should see (formatted for clarity)
- **Interpretation guidance**: How to understand the results
- **Troubleshooting tips**: Common issues and solutions
- **What's next**: Follow-up actions and related tutorials

### Prerequisites

Before starting, ensure you have:

1. **Mercator installed** via UV:
   ```bash
   cd /path/to/mercator
   uv sync
   ```

2. **Python 3.11.8** available:
   ```bash
   python --version
   # Should output: Python 3.11.8
   ```

3. **Verify installation**:
   ```bash
   uv run pytest
   # Should see: 1,639+ tests passing
   ```

### Example Repository Setup (Optional)

Some tutorials reference sample code. You can use Mercator's own codebase as an example:

```bash
# Clone Mercator (if not already)
git clone https://github.com/your-org/mercator.git
cd mercator
uv sync

# Or use your own project
cd /path/to/your/project
```

---

## Tutorial 1: Analyzing a New Python Project

### Scenario

You've just started a greenfield Python project and want to establish quality baselines. You want to:
- Understand current code quality metrics
- Identify any early issues before they become technical debt
- Set up strict quality standards for the team
- Create a quality baseline to track improvements

### Step 1: Project Setup

For this tutorial, we'll analyze a sample Python project. Create a simple Python module:

```bash
mkdir -p ~/demo-project/myapp
cd ~/demo-project
```

Create a sample Python file `myapp/calculator.py`:

```python
"""Calculator module for basic arithmetic operations."""

from typing import Union


def add(a: Union[int, float], b: Union[int, float]) -> Union[int, float]:
    """Add two numbers.

    Args:
        a: First number
        b: Second number

    Returns:
        Sum of a and b
    """
    return a + b


def divide(a: Union[int, float], b: Union[int, float]) -> float:
    """Divide two numbers.

    Args:
        a: Numerator
        b: Denominator

    Returns:
        Result of a / b

    Raises:
        ValueError: If b is zero
    """
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


class Calculator:
    """Simple calculator class."""

    def __init__(self):
        """Initialize calculator with empty history."""
        self.history = []

    def calculate(self, a: float, b: float, operation: str) -> float:
        """Perform calculation and store in history.

        Args:
            a: First operand
            b: Second operand
            operation: Operation to perform (add, subtract, multiply, divide)

        Returns:
            Result of the operation
        """
        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            result = divide(a, b)
        else:
            raise ValueError(f"Unknown operation: {operation}")

        self.history.append({
            'a': a,
            'b': b,
            'operation': operation,
            'result': result
        })
        return result
```

### Step 2: Run Basic Analysis

Run Mercator on your project:

```bash
cd ~/demo-project
uv run analyze ./myapp
```

**Expected Console Output:**

```
Analyzing files in ./myapp...
Progress: 100%|████████████████████████████| 1/1 [00:00<00:00, 25.3 files/s]

===== Analysis Summary =====
Analyzed files: 1
Failed files: 0
No errors.

===== Metrics Summary =====
Files Analyzed: 1
Total Classes: 1
Total Functions: 3
Total Lines: 60

Key Metrics:
  avg_cyclomatic_complexity: 2.33 ✅ (threshold: <10)
  avg_method_length: 8.67 lines ✅ (threshold: <20)
  comment_density: 45.0% ✅ (threshold: 20-40%)
  maintainability_index: 38.2 ✅ (threshold: >35)
  documentation_coverage: 100.0% ✅ (threshold: >80%)
  type_coverage_overall: 100.0% ✅ (threshold: >80%)

Code Smells: 0 detected
Security Issues: 0 detected

Results written to: analysis_results/
```

**What This Tells You:**
- ✅ **Good complexity**: Average of 2.33 per method is excellent (simple, testable code)
- ✅ **Short methods**: 8.67 lines average is very maintainable
- ✅ **Well documented**: 45% comment density shows thorough documentation
- ✅ **Full type coverage**: 100% type hints on parameters and returns
- ✅ **No issues**: Clean codebase with no smells or security concerns

### Step 3: Examine JSON Results

The analysis created a directory `analysis_results/` with detailed JSON files:

```bash
ls analysis_results/
# Output:
# calculator.py.json
# summary.json
```

**View the summary**:

```bash
cat analysis_results/summary.json | python -m json.tool | head -50
```

**Sample JSON Structure** (annotated with explanations):

```json
{
  "analyzed_files": 1,              // Total files processed
  "failed_files": 0,                // Files that couldn't be analyzed
  "errors": [],                     // Any errors encountered
  "results": [                      // Per-file results
    {
      "filepath": "/path/to/calculator.py",
      "language": "python",
      "classes": [                  // Extracted classes
        {
          "name": "Calculator",
          "doc": {
            "summary": "Simple calculator class.",
            "details": null
          },
          "methods": [              // Methods in the class
            {
              "name": "calculate",
              "parameters": ["self", "a", "b", "operation"],
              "return_type": "float",
              "doc": {
                "summary": "Perform calculation and store in history.",
                "parameters": {
                  "a": {
                    "name": "a",
                    "type": "float",
                    "description": "First operand"
                  },
                  // ... more parameters
                },
                "returns": {
                  "type": "float",
                  "description": "Result of the operation"
                }
              },
              "metrics": {
                "cyclomatic_complexity": 5,  // Number of decision points
                "cognitive_complexity": 4,    // Human understandability score
                "method_length": 15,          // Lines of code
                "nesting_depth": 2            // Max indentation levels
              }
            }
          ]
        }
      ],
      "functions": [                // Top-level functions
        {
          "name": "add",
          "parameters": ["a", "b"],
          "return_type": "Union[int, float]",
          "metrics": {
            "cyclomatic_complexity": 1,
            "method_length": 4
          }
        }
      ],
      "metrics": {                  // File-level metrics
        "loc": 60,
        "sloc": 33,
        "comment_lines": 27,
        "comment_density": 45.0,
        "avg_cyclomatic_complexity": 2.33,
        "avg_method_length": 8.67,
        "maintainability_index": 38.2,
        "type_coverage_overall": 100.0
      },
      "code_smells": [],            // Detected issues
      "dependencies": {
        "internal": [],
        "external": ["typing"]
      }
    }
  ],
  "codebase_metrics": {             // Aggregated metrics across all files
    "total_files": 1,
    "total_classes": 1,
    "total_functions": 3,
    "total_lines": 60,
    "avg_cyclomatic_complexity": 2.33,
    "max_cyclomatic_complexity": 5,
    // ... more aggregated metrics
  }
}
```

**Key Sections Explained:**

1. **`results[].classes`**: Extracted class information with methods, documentation, and metrics
2. **`results[].functions`**: Top-level functions outside classes
3. **`results[].metrics`**: File-level quality metrics
4. **`results[].code_smells`**: Detected issues (long methods, high complexity, etc.)
5. **`codebase_metrics`**: Aggregated metrics across the entire codebase

### Step 4: Identify High-Priority Issues

Even in clean code, you might find areas for improvement. Let's say the analysis detected some issues:

```bash
# Check for code smells in summary
cat analysis_results/summary.json | python -c "
import json, sys
data = json.load(sys.stdin)
smells = []
for result in data.get('results', []):
    for smell in result.get('code_smells', []):
        smells.append({
            'file': result['filepath'].split('/')[-1],
            'type': smell['type'],
            'message': smell['message'],
            'severity': smell.get('severity', 'info')
        })

if smells:
    print(f'Found {len(smells)} code smell(s):')
    for s in sorted(smells, key=lambda x: x['severity']):
        print(f\"  [{s['severity'].upper()}] {s['file']}: {s['message']}\")
else:
    print('No code smells detected! ✅')
"
```

**Sample Output:**

```
No code smells detected! ✅
```

Or, if issues were found:

```
Found 2 code smell(s):
  [INFO] calculator.py: Method 'calculate' has 4 conditional branches
  [WARNING] calculator.py: Method 'calculate' has cyclomatic complexity of 5
```

### Step 5: Set Up Strict Quality Thresholds

To maintain high quality standards for your new project, configure strict thresholds:

```bash
# Copy strict configuration
cp /path/to/mercator/examples/metricsConfig.strict.json metricsConfig.json

# Or create your own
cat > metricsConfig.json << 'EOF'
{
  "metrics": {
    "avg_cyclomatic_complexity": {
      "min": 1,
      "max": 5,
      "type": "average",
      "severity": {
        "warning": 5,
        "high": 10,
        "critical": 15
      },
      "description": "Average cyclomatic complexity - strict for new code"
    },
    "avg_method_length": {
      "min": 3,
      "max": 15,
      "type": "average",
      "severity": {
        "warning": 15,
        "high": 20,
        "critical": 30
      }
    },
    "documentation_coverage": {
      "min": 90,
      "max": 100,
      "type": "percentage",
      "severity": {
        "warning": 80,
        "high": 70,
        "critical": 60
      },
      "higherIsBetter": true
    },
    "type_coverage_overall": {
      "min": 90,
      "max": 100,
      "type": "percentage",
      "severity": {
        "warning": 80,
        "high": 70,
        "critical": 60
      },
      "higherIsBetter": true
    }
  }
}
EOF
```

**Re-run with strict thresholds**:

```bash
uv run analyze ./myapp
```

### Step 6: Fix Identified Issues

If the strict thresholds flag the `calculate` method for high complexity (5), refactor it:

**Before** (complexity: 5):
```python
def calculate(self, a: float, b: float, operation: str) -> float:
    if operation == "add":
        result = a + b
    elif operation == "subtract":
        result = a - b
    elif operation == "multiply":
        result = a * b
    elif operation == "divide":
        result = divide(a, b)
    else:
        raise ValueError(f"Unknown operation: {operation}")

    self.history.append({'a': a, 'b': b, 'operation': operation, 'result': result})
    return result
```

**After** (complexity: 2 using strategy pattern):
```python
def calculate(self, a: float, b: float, operation: str) -> float:
    operations = {
        'add': lambda x, y: x + y,
        'subtract': lambda x, y: x - y,
        'multiply': lambda x, y: x * y,
        'divide': divide
    }

    if operation not in operations:
        raise ValueError(f"Unknown operation: {operation}")

    result = operations[operation](a, b)
    self.history.append({'a': a, 'b': b, 'operation': operation, 'result': result})
    return result
```

### Step 7: Re-run and Verify Improvements

```bash
# Re-analyze after refactoring
uv run analyze ./myapp

# Compare metrics
echo "Before: avg_cyclomatic_complexity = 2.33, calculate() complexity = 5"
echo "After:  avg_cyclomatic_complexity = 1.67, calculate() complexity = 2"
```

**Before vs After Comparison:**

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| Avg Cyclomatic Complexity | 2.33 | 1.67 | -28% ✅ |
| Max Cyclomatic Complexity | 5 | 2 | -60% ✅ |
| Maintainability Index | 38.2 | 42.5 | +11% ✅ |

### What's Next

- **Integrate with CI/CD**: See [Tutorial 3](#tutorial-3-setting-up-quality-gates-for-cicd)
- **Track metrics over time**: Run analysis weekly and export metrics to a dashboard
- **Team standards**: Share `metricsConfig.json` with your team in version control
- **Documentation**: Ensure all new code meets the 90% documentation coverage threshold

---

## Tutorial 2: Analyzing a Legacy JavaScript Codebase

### Scenario

You've inherited a 5-year-old JavaScript project with:
- No tests
- Minimal documentation
- Unknown code quality
- Mixed ES5/ES6 syntax
- Potentially many issues

Your goals:
1. Assess current state without being overwhelmed
2. Prioritize what needs fixing first
3. Create an improvement roadmap
4. Track progress over time

### Step 1: Initial Analysis with Default Settings

```bash
cd /path/to/legacy-app
uv run analyze ./src --language javascript
```

**Expected Output (Legacy Codebase):**

```
Analyzing files in ./src...
Progress: 100%|████████████████████████████| 127/127 [00:05<00:00, 25.1 files/s]

===== Analysis Summary =====
Analyzed files: 127
Failed files: 3
Errors:
  - src/vendor/legacy.js: Parse error (ES3 syntax)
  - src/old/jquery-plugin.js: Unrecognized syntax

===== Metrics Summary =====
Files Analyzed: 124
Total Classes: 45
Total Functions: 823
Total Lines: 28,453

Key Metrics:
  avg_cyclomatic_complexity: 8.4 ⚠️ (threshold: <10)
  max_cyclomatic_complexity: 47 ❌ (threshold: <15)
  avg_method_length: 32.1 lines ❌ (threshold: <20)
  max_method_length: 287 lines ❌ (threshold: <50)
  comment_density: 8.2% ❌ (threshold: 20-40%)
  maintainability_index: 18.3 ❌ (threshold: >35)
  documentation_coverage: 12.4% ❌ (threshold: >80%)
  type_coverage_overall: 0.0% ❌ (threshold: >80%)
  const_let_ratio: 23.1% ❌ (threshold: >80%)
  arrow_function_usage: 8 ⚠️ (low modern adoption)
  duplication_ratio: 18.3% ❌ (threshold: <5%)

Code Smells: 234 detected (12 critical, 87 warning, 135 info)
Security Issues: 7 detected (2 critical, 5 high)

Results written to: analysis_results/
```

### Step 2: Understanding the "Sea of Red"

**Don't panic!** Legacy codebases typically violate many thresholds. The key is prioritization.

**What these metrics mean:**

- **High Complexity (8.4 avg, 47 max)**: Code is hard to test and modify
- **Long Methods (32 avg, 287 max)**: Functions doing too much
- **Low Documentation (12.4%)**: Minimal comments/docs
- **No Type Coverage (0%)**: Plain JavaScript without TypeScript/JSDoc
- **Low Modern Adoption (23% const/let)**: Mostly using `var` (ES5 style)
- **High Duplication (18.3%)**: Copy-paste code

### Step 3: Configuring Relaxed Thresholds

For legacy code, use relaxed thresholds to focus on critical issues:

```bash
# Copy relaxed configuration from Mercator
cp /path/to/mercator/examples/metricsConfig.relaxed.json metricsConfig.json

# Re-run analysis with relaxed thresholds
uv run analyze ./src --language javascript
```

**Output with Relaxed Thresholds:**

```
===== Metrics Summary =====
Key Metrics:
  avg_cyclomatic_complexity: 8.4 ✅ (relaxed threshold: <15)
  avg_method_length: 32.1 lines ⚠️ (relaxed threshold: <50)
  comment_density: 8.2% ❌ (relaxed threshold: 10-50%)
  maintainability_index: 18.3 ❌ (relaxed threshold: >20)
  duplication_ratio: 18.3% ❌ (relaxed threshold: <20%)

Code Smells: 52 detected (2 critical, 12 warning, 38 info)
Security Issues: 7 detected (2 critical, 5 high)
```

**Much more manageable!** Now focus on:
1. 2 critical code smells
2. 7 security issues
3. Top 10 most complex files

### Step 4: Filtering and Prioritizing Issues

**Find the most critical files:**

```bash
# Extract files with critical issues
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)
issues = []

for result in data.get('results', []):
    filepath = result['filepath'].split('/')[-1]
    metrics = result.get('metrics', {})
    smells = result.get('code_smells', [])

    # Flag critical metrics
    complexity = metrics.get('max_cyclomatic_complexity', 0)
    length = metrics.get('max_method_length', 0)

    critical_smells = [s for s in smells if s.get('severity') == 'critical']

    if complexity > 20 or length > 100 or critical_smells:
        issues.append({
            'file': filepath,
            'complexity': complexity,
            'length': length,
            'critical_smells': len(critical_smells)
        })

# Sort by complexity descending
issues.sort(key=lambda x: x['complexity'], reverse=True)

print('Top 10 Files Needing Attention:')
print(f\"{'File':<30} {'Max Complexity':<15} {'Max Length':<12} {'Critical Smells'}\")
print('-' * 75)
for issue in issues[:10]:
    print(f\"{issue['file']:<30} {issue['complexity']:<15} {issue['length']:<12} {issue['critical_smells']}\")
"
```

**Sample Output:**

```
Top 10 Files Needing Attention:
File                           Max Complexity  Max Length   Critical Smells
---------------------------------------------------------------------------
UserService.js                 47              287          2
DataProcessor.js               38              156          1
FormValidator.js               29              198          0
RouteHandler.js                24              142          1
ApiClient.js                   22              89           0
EventManager.js                21              134          0
StateManager.js                19              76           0
UtilityHelper.js               18              245          0
ConfigLoader.js                17              67           0
CacheManager.js                16              103          0
```

### Step 5: Examining Security Issues

Security issues should be addressed first:

```bash
# List all security findings
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)
findings = data.get('codebase_metrics', {}).get('security_findings', [])

print(f'Total Security Findings: {len(findings)}')
print()

# Group by severity
by_severity = {}
for finding in findings:
    severity = finding.get('severity', 'unknown')
    by_severity.setdefault(severity, []).append(finding)

for severity in ['critical', 'high', 'medium', 'low']:
    items = by_severity.get(severity, [])
    if items:
        print(f'{severity.upper()} ({len(items)}):')
        for item in items:
            print(f\"  - {item['file']}: {item['message']}\")
        print()
"
```

**Sample Output:**

```
Total Security Findings: 7

CRITICAL (2):
  - AuthService.js: Hardcoded API key detected (line 45)
  - DbConfig.js: Database password in source code (line 12)

HIGH (5):
  - UserInput.js: Potential XSS vulnerability - unescaped user input (line 89)
  - ApiClient.js: eval() usage detected (security risk) (line 234)
  - DataLoader.js: Unvalidated redirect (line 156)
  - FileUpload.js: Path traversal vulnerability (line 78)
  - QueryBuilder.js: Potential SQL injection (line 134)
```

**Immediate Actions:**

1. **Remove hardcoded secrets** (CRITICAL):
   - Move API keys to environment variables
   - Use `.env` files with `dotenv` package

2. **Fix XSS vulnerabilities** (HIGH):
   - Sanitize user input before rendering
   - Use a library like DOMPurify

3. **Remove `eval()` usage** (HIGH):
   - Refactor to use safe alternatives

### Step 6: Creating an Improvement Roadmap

**Priority 1: Security (Week 1-2)**
- Fix 2 critical secrets
- Fix 5 high severity vulnerabilities
- Re-scan to verify fixes

**Priority 2: Quick Wins (Week 3-4)**
- Add JSDoc comments to top 20 most complex functions
- Split the 287-line method in UserService.js
- Fix obvious code duplication (copy-paste functions)

**Priority 3: Modernization (Month 2)**
- Convert `var` to `const`/`let` (use automated tools)
- Add ESLint with recommended rules
- Gradually add JSDoc type annotations

**Priority 4: Structural Improvements (Month 3+)**
- Refactor high-complexity files (complexity > 20)
- Break down long methods (> 100 lines)
- Add unit tests for critical paths

### Step 7: Tracking Progress Over Time

Create a baseline report:

```bash
# Save initial metrics
cat analysis_results/summary.json | python -c "
import json, sys
from datetime import datetime

data = json.load(sys.stdin)
metrics = data.get('codebase_metrics', {})

report = {
    'date': datetime.now().isoformat(),
    'total_files': metrics.get('total_files', 0),
    'avg_complexity': metrics.get('avg_cyclomatic_complexity', 0),
    'max_complexity': metrics.get('max_cyclomatic_complexity', 0),
    'documentation_coverage': metrics.get('documentation_coverage', 0),
    'duplication_ratio': metrics.get('duplication_ratio', 0),
    'security_findings': len(metrics.get('security_findings', [])),
    'code_smells': len(metrics.get('code_smells', []))
}

with open('metrics_baseline.json', 'w') as f:
    json.dump(report, f, indent=2)

print('Baseline saved to metrics_baseline.json')
print(json.dumps(report, indent=2))
"
```

**Track monthly progress**:

```bash
# After improvements, compare
uv run analyze ./src --language javascript

# Compare to baseline
cat analysis_results/summary.json metrics_baseline.json | python -c "
import json, sys

current = json.load(sys.stdin)
baseline = json.load(sys.stdin)

cm = current.get('codebase_metrics', {})
bm = baseline

print('Progress Report:')
print(f\"{'Metric':<30} {'Baseline':<15} {'Current':<15} {'Change'}\")
print('-' * 75)

def compare(name, baseline_val, current_val, lower_is_better=True):
    change = current_val - baseline_val
    pct = (change / baseline_val * 100) if baseline_val != 0 else 0
    direction = '↓' if (change < 0 and lower_is_better) or (change > 0 and not lower_is_better) else '↑'
    emoji = '✅' if (change < 0 and lower_is_better) or (change > 0 and not lower_is_better) else '❌'
    print(f\"{name:<30} {baseline_val:<15.1f} {current_val:<15.1f} {direction}{abs(pct):.1f}% {emoji}\")

compare('Avg Complexity', bm['avg_complexity'], cm.get('avg_cyclomatic_complexity', 0))
compare('Max Complexity', bm['max_complexity'], cm.get('max_cyclomatic_complexity', 0))
compare('Documentation %', bm['documentation_coverage'], cm.get('documentation_coverage', 0), lower_is_better=False)
compare('Duplication %', bm['duplication_ratio'], cm.get('duplication_ratio', 0))
compare('Security Findings', bm['security_findings'], len(cm.get('security_findings', [])))
"
```

**Sample Progress Report (After 1 Month):**

```
Progress Report:
Metric                         Baseline        Current         Change
---------------------------------------------------------------------------
Avg Complexity                 8.4             7.2             ↓14.3% ✅
Max Complexity                 47              38              ↓19.1% ✅
Documentation %                12.4            28.7            ↑131.5% ✅
Duplication %                  18.3            14.1            ↓23.0% ✅
Security Findings              7               2               ↓71.4% ✅
```

### Troubleshooting

**Issue**: Parse errors on legacy files

**Solution**:
```bash
# Exclude problematic directories
echo "vendor/" >> .gitignore
echo "node_modules/" >> .gitignore
uv run analyze ./src --language javascript
# Mercator respects .gitignore by default
```

**Issue**: Analysis too slow on large codebase

**Solution**:
```bash
# Increase parallelism
MAX_WORKERS=8 uv run analyze ./src --language javascript

# Or analyze incrementally
uv run analyze ./src/critical --language javascript
uv run analyze ./src/features --language javascript
```

### What's Next

- Set up automated analysis in CI (see [Tutorial 3](#tutorial-3-setting-up-quality-gates-for-cicd))
- Consider migrating to TypeScript for better type safety
- Implement ESLint integration with Mercator's SAST findings

---

## Tutorial 3: Setting Up Quality Gates for CI/CD

### Scenario

You want to integrate Mercator into your CI/CD pipeline to:
- Prevent new code quality issues from being merged
- Fail builds on critical security findings
- Track quality trends across commits
- Generate reports for code review

### Step 1: Creating CI-Friendly Configuration

Create a configuration optimized for CI environments:

```bash
# Create CI-specific config
cat > metricsConfig.ci.json << 'EOF'
{
  "metrics": {
    "avg_cyclomatic_complexity": {
      "max": 10,
      "type": "average",
      "severity": {
        "warning": 10,
        "high": 15,
        "critical": 25
      }
    },
    "critical_secrets": {
      "max": 0,
      "type": "total",
      "severity": {
        "warning": 1,
        "high": 2,
        "critical": 3
      }
    },
    "critical_findings": {
      "max": 0,
      "type": "total",
      "severity": {
        "warning": 1,
        "high": 2,
        "critical": 3
      }
    },
    "type_coverage_overall": {
      "min": 70,
      "type": "percentage",
      "severity": {
        "warning": 60,
        "high": 50,
        "critical": 40
      },
      "higherIsBetter": true
    }
  }
}
EOF
```

### Step 2: Setting Up Environment Variables

Create `.env.ci` for CI environment:

```bash
cat > .env.ci << 'EOF'
# CI-specific Mercator configuration
ANALYSIS_OUTPUT_DIR=ci_results
MAX_WORKERS=4
LOG_LEVEL=WARNING
CACHE_ANALYSIS=False
METRICS_CONFIG_PATH=metricsConfig.ci.json
EOF
```

### Step 3: GitHub Actions Workflow

Create `.github/workflows/code-quality.yml`:

```yaml
name: Code Quality Check

on:
  pull_request:
    branches: [ main, develop ]
  push:
    branches: [ main ]

jobs:
  analyze:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v3
        with:
          fetch-depth: 0  # Full history for behavioral analysis

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11.8'

      - name: Install UV
        run: |
          curl -LsSf https://astral.sh/uv/install.sh | sh
          echo "$HOME/.cargo/bin" >> $GITHUB_PATH

      - name: Clone Mercator
        run: |
          git clone https://github.com/your-org/mercator.git /tmp/mercator
          cd /tmp/mercator
          uv sync

      - name: Run Mercator Analysis
        id: analysis
        run: |
          cd /tmp/mercator
          uv run analyze ${{ github.workspace }}/src \
            --output-dir=${{ github.workspace }}/ci_results \
            --language=python
        env:
          METRICS_CONFIG_PATH: ${{ github.workspace }}/metricsConfig.ci.json
        continue-on-error: true

      - name: Check for Critical Issues
        id: check_critical
        run: |
          python3 << 'PYTHON'
          import json
          import sys

          with open('ci_results/summary.json') as f:
              data = json.load(f)

          metrics = data.get('codebase_metrics', {})

          # Define failure conditions
          critical_secrets = metrics.get('critical_secrets', 0)
          critical_findings = metrics.get('critical_findings', 0)
          avg_complexity = metrics.get('avg_cyclomatic_complexity', 0)

          failed = False
          messages = []

          if critical_secrets > 0:
              failed = True
              messages.append(f"❌ FAIL: {critical_secrets} critical secret(s) found")

          if critical_findings > 0:
              failed = True
              messages.append(f"❌ FAIL: {critical_findings} critical security finding(s)")

          if avg_complexity > 15:
              failed = True
              messages.append(f"❌ FAIL: Average complexity {avg_complexity:.1f} exceeds threshold of 15")

          if failed:
              print("Quality Gate: FAILED")
              for msg in messages:
                  print(msg)
              sys.exit(1)
          else:
              print("✅ Quality Gate: PASSED")
              print(f"Average complexity: {avg_complexity:.1f}")
              print(f"Security: No critical issues")
          PYTHON

      - name: Generate PR Comment
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v6
        with:
          script: |
            const fs = require('fs');
            const summary = JSON.parse(fs.readFileSync('ci_results/summary.json', 'utf8'));
            const metrics = summary.codebase_metrics || {};

            const comment = `## 📊 Code Quality Report

            **Metrics Summary:**
            - Avg Cyclomatic Complexity: ${metrics.avg_cyclomatic_complexity?.toFixed(2) || 'N/A'}
            - Documentation Coverage: ${metrics.documentation_coverage?.toFixed(1) || 'N/A'}%
            - Type Coverage: ${metrics.type_coverage_overall?.toFixed(1) || 'N/A'}%
            - Security Findings: ${metrics.total_security_findings || 0}

            **Code Smells:** ${summary.results?.reduce((sum, r) => sum + (r.code_smells?.length || 0), 0) || 0}

            **Status:** ${metrics.critical_secrets > 0 || metrics.critical_findings > 0 ? '❌ Failed' : '✅ Passed'}

            <details>
            <summary>View Detailed Results</summary>

            Full analysis results available in CI artifacts.
            </details>
            `;

            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });

      - name: Upload Analysis Results
        uses: actions/upload-artifact@v3
        if: always()
        with:
          name: code-quality-results
          path: ci_results/
          retention-days: 30

      - name: Fail on Critical Issues
        if: steps.check_critical.outcome == 'failure'
        run: exit 1
```

### Step 4: GitLab CI Example

Create `.gitlab-ci.yml`:

```yaml
stages:
  - quality

code_quality:
  stage: quality
  image: python:3.11

  before_script:
    - curl -LsSf https://astral.sh/uv/install.sh | sh
    - export PATH="$HOME/.cargo/bin:$PATH"
    - git clone https://github.com/your-org/mercator.git /tmp/mercator
    - cd /tmp/mercator && uv sync

  script:
    - cd /tmp/mercator
    - uv run analyze $CI_PROJECT_DIR/src
        --output-dir=$CI_PROJECT_DIR/ci_results
        --language=python
    - python3 $CI_PROJECT_DIR/.gitlab/check_quality.py

  artifacts:
    paths:
      - ci_results/
    reports:
      junit: ci_results/quality-report.xml
    expire_in: 1 week

  only:
    - merge_requests
    - main
```

### Step 5: Quality Check Script

Create `.gitlab/check_quality.py`:

```python
#!/usr/bin/env python3
"""Quality gate checker for CI/CD."""

import json
import sys
from pathlib import Path


def check_quality_gate(results_path: str) -> bool:
    """Check if code meets quality standards.

    Args:
        results_path: Path to summary.json

    Returns:
        True if quality gate passed, False otherwise
    """
    with open(results_path) as f:
        data = json.load(f)

    metrics = data.get('codebase_metrics', {})

    # Define thresholds
    thresholds = {
        'critical_secrets': 0,
        'critical_findings': 0,
        'avg_cyclomatic_complexity': 15,
        'documentation_coverage': 60,
        'type_coverage_overall': 70
    }

    failures = []
    warnings = []

    # Check critical issues (hard fail)
    if metrics.get('critical_secrets', 0) > thresholds['critical_secrets']:
        failures.append(
            f"Critical secrets found: {metrics['critical_secrets']}"
        )

    if metrics.get('critical_findings', 0) > thresholds['critical_findings']:
        failures.append(
            f"Critical security findings: {metrics['critical_findings']}"
        )

    # Check quality metrics (soft fail / warning)
    complexity = metrics.get('avg_cyclomatic_complexity', 0)
    if complexity > thresholds['avg_cyclomatic_complexity']:
        warnings.append(
            f"High complexity: {complexity:.1f} (threshold: {thresholds['avg_cyclomatic_complexity']})"
        )

    doc_coverage = metrics.get('documentation_coverage', 0)
    if doc_coverage < thresholds['documentation_coverage']:
        warnings.append(
            f"Low documentation: {doc_coverage:.1f}% (threshold: {thresholds['documentation_coverage']}%)"
        )

    type_coverage = metrics.get('type_coverage_overall', 0)
    if type_coverage < thresholds['type_coverage_overall']:
        warnings.append(
            f"Low type coverage: {type_coverage:.1f}% (threshold: {thresholds['type_coverage_overall']}%)"
        )

    # Print results
    print("\n" + "="*60)
    print("CODE QUALITY GATE RESULTS")
    print("="*60)

    if failures:
        print("\n❌ CRITICAL FAILURES:")
        for failure in failures:
            print(f"  - {failure}")

    if warnings:
        print("\n⚠️  WARNINGS:")
        for warning in warnings:
            print(f"  - {warning}")

    if not failures and not warnings:
        print("\n✅ All quality checks passed!")

    print("\nMetrics Summary:")
    print(f"  Avg Complexity: {complexity:.2f}")
    print(f"  Documentation: {doc_coverage:.1f}%")
    print(f"  Type Coverage: {type_coverage:.1f}%")
    print(f"  Security Findings: {metrics.get('total_security_findings', 0)}")
    print("="*60 + "\n")

    # Return exit code
    if failures:
        print("Quality gate: FAILED")
        return False

    if warnings:
        print("Quality gate: PASSED (with warnings)")
    else:
        print("Quality gate: PASSED")

    return True


if __name__ == '__main__':
    results_path = sys.argv[1] if len(sys.argv) > 1 else 'ci_results/summary.json'

    if not Path(results_path).exists():
        print(f"Error: Results file not found: {results_path}")
        sys.exit(1)

    passed = check_quality_gate(results_path)
    sys.exit(0 if passed else 1)
```

Make it executable:

```bash
chmod +x .gitlab/check_quality.py
```

### Step 6: Interpreting Exit Codes

Mercator's exit codes in CI:

- **0**: Analysis completed successfully, no critical issues
- **1**: Analysis failed or critical quality issues found
- **2**: Configuration error

**Handle in CI**:

```yaml
# Allow warnings but fail on critical
- name: Run Analysis
  run: uv run analyze ./src
  continue-on-error: true

- name: Check Exit Code
  run: |
    if [ $? -eq 2 ]; then
      echo "Configuration error"
      exit 1
    fi
```

### Step 7: Generating CI Artifacts

**JUnit XML format** (for test reporting integration):

```python
# Add to check_quality.py
def generate_junit_xml(results_path: str, output_path: str):
    """Generate JUnit XML report from analysis results."""
    import xml.etree.ElementTree as ET
    from datetime import datetime

    with open(results_path) as f:
        data = json.load(f)

    metrics = data.get('codebase_metrics', {})

    # Create test suite
    testsuite = ET.Element('testsuite', {
        'name': 'Code Quality',
        'tests': '5',
        'failures': '0',
        'errors': '0',
        'timestamp': datetime.now().isoformat()
    })

    # Test: No critical secrets
    test = ET.SubElement(testsuite, 'testcase', {
        'name': 'No critical secrets',
        'classname': 'security'
    })
    if metrics.get('critical_secrets', 0) > 0:
        failure = ET.SubElement(test, 'failure', {
            'message': f"Found {metrics['critical_secrets']} critical secret(s)"
        })

    # Test: No critical findings
    test = ET.SubElement(testsuite, 'testcase', {
        'name': 'No critical security findings',
        'classname': 'security'
    })
    if metrics.get('critical_findings', 0) > 0:
        failure = ET.SubElement(test, 'failure', {
            'message': f"Found {metrics['critical_findings']} critical finding(s)"
        })

    # Test: Complexity threshold
    test = ET.SubElement(testsuite, 'testcase', {
        'name': 'Average complexity below 15',
        'classname': 'quality'
    })
    complexity = metrics.get('avg_cyclomatic_complexity', 0)
    if complexity > 15:
        failure = ET.SubElement(test, 'failure', {
            'message': f"Complexity {complexity:.1f} exceeds 15"
        })

    # Write XML
    tree = ET.ElementTree(testsuite)
    ET.indent(tree, space="  ")
    tree.write(output_path, encoding='utf-8', xml_declaration=True)
```

### Step 8: Tracking Quality Trends

Store metrics over time:

```bash
# In CI, after each run
cat ci_results/summary.json | python3 << 'PYTHON'
import json
import sys
from datetime import datetime

data = json.load(sys.stdin)
metrics = data.get('codebase_metrics', {})

trend_point = {
    'timestamp': datetime.now().isoformat(),
    'commit': sys.argv[1] if len(sys.argv) > 1 else 'unknown',
    'avg_complexity': metrics.get('avg_cyclomatic_complexity', 0),
    'documentation': metrics.get('documentation_coverage', 0),
    'security_findings': metrics.get('total_security_findings', 0),
    'code_smells': sum(len(r.get('code_smells', [])) for r in data.get('results', []))
}

# Append to trends file
try:
    with open('quality_trends.jsonl', 'a') as f:
        f.write(json.dumps(trend_point) + '\n')
except:
    pass

print(json.dumps(trend_point, indent=2))
PYTHON $CI_COMMIT_SHA
```

**Visualize trends** (external dashboard or simple plot):

```python
import json
import matplotlib.pyplot as plt
from datetime import datetime

# Load trends
trends = []
with open('quality_trends.jsonl') as f:
    for line in f:
        trends.append(json.loads(line))

# Extract data
dates = [datetime.fromisoformat(t['timestamp']) for t in trends]
complexity = [t['avg_complexity'] for t in trends]
security = [t['security_findings'] for t in trends]

# Plot
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

ax1.plot(dates, complexity, marker='o')
ax1.set_ylabel('Avg Cyclomatic Complexity')
ax1.set_title('Code Complexity Trend')
ax1.grid(True)

ax2.plot(dates, security, marker='o', color='red')
ax2.set_ylabel('Security Findings')
ax2.set_title('Security Issues Trend')
ax2.grid(True)

plt.tight_layout()
plt.savefig('quality_trend.png')
```

### What's Next

- Integrate with SonarQube or other quality dashboards
- Set up automated refactoring suggestions
- Create team quality metrics dashboard
- Implement pre-commit hooks for local quality checks

---

## Tutorial 4: TypeScript Codebase with Strict Type Safety

### Scenario

You're working on a TypeScript project and want to ensure 100% type coverage. Goals:
- Identify untyped functions and parameters
- Eliminate usage of `any` type
- Ensure all public APIs have type annotations
- Track type safety metrics over time

### Step 1: Analyzing TypeScript Files

```bash
cd /path/to/typescript-project
uv run analyze ./src --language typescript
```

**Expected Output:**

```
===== Metrics Summary =====
Files Analyzed: 45
Total Classes: 28
Total Interfaces: 15
Total Functions: 156

Key Metrics:
  type_coverage_overall: 67.3% ⚠️ (threshold: >80%)
  type_coverage_params: 72.1% ⚠️ (threshold: >80%)
  type_coverage_returns: 89.4% ✅ (threshold: >80%)
  any_type_usage: 23 ❌ (threshold: <5)
  const_let_ratio: 94.2% ✅ (threshold: >80%)
  arrow_function_usage: 142 ✅ (modern TypeScript)
```

**What this means:**
- **67.3% overall type coverage**: About 1/3 of code lacks types
- **72.1% parameter coverage**: Many function parameters untyped
- **89.4% return coverage**: Most functions have return types (good!)
- **23 uses of `any`**: Too many type safety escapes

### Step 2: Examining Type Safety Metrics

**Find untyped functions:**

```bash
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)

untyped_funcs = []

for result in data.get('results', []):
    filepath = result['filepath'].split('/')[-1]

    for func in result.get('functions', []):
        params_typed = func.get('parameters_typed', [])
        has_return_type = func.get('return_type') is not None

        # Check for missing types
        untyped_params = [p for p in func.get('parameters', []) if p not in params_typed]

        if untyped_params or not has_return_type:
            untyped_funcs.append({
                'file': filepath,
                'function': func['name'],
                'untyped_params': untyped_params,
                'missing_return': not has_return_type
            })

print(f'Found {len(untyped_funcs)} function(s) with type issues:')
print()

for func in untyped_funcs[:10]:
    issues = []
    if func['untyped_params']:
        issues.append(f\"params: {', '.join(func['untyped_params'])}\")
    if func['missing_return']:
        issues.append('return type')

    print(f\"  {func['file']}::{func['function']}()\")
    print(f\"    Missing: {', '.join(issues)}\")
    print()
"
```

**Sample Output:**

```
Found 18 function(s) with type issues:

  UserService.ts::createUser()
    Missing: params: email, role, return type

  DataProcessor.ts::processData()
    Missing: params: data, options

  ApiClient.ts::fetchResource()
    Missing: return type

  Validator.ts::validateInput()
    Missing: params: input, schema, return type

  ...
```

### Step 3: Identifying `any` Type Usage

```bash
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)

any_usages = []

for result in data.get('results', []):
    filepath = result['filepath'].split('/')[-1]

    # Check metrics for any_type_usage
    metrics = result.get('metrics', {})
    any_count = metrics.get('any_type_usage', 0)

    if any_count > 0:
        any_usages.append({
            'file': filepath,
            'count': any_count
        })

any_usages.sort(key=lambda x: x['count'], reverse=True)

print(f'Files using \`any\` type ({len(any_usages)} files):')
print(f\"{'File':<40} {'Count'}\")
print('-' * 50)

for usage in any_usages:
    print(f\"{usage['file']:<40} {usage['count']}\")
"
```

**Sample Output:**

```
Files using `any` type (12 files):
File                                     Count
--------------------------------------------------
DataProcessor.ts                         8
ApiClient.ts                             5
EventHandler.ts                          4
ConfigLoader.ts                          3
UtilityHelper.ts                         2
StateManager.ts                          1
```

### Step 4: Configuring Strict Type Safety Thresholds

Create TypeScript-specific metrics configuration:

```bash
cat > metricsConfig.typescript.json << 'EOF'
{
  "metrics": {
    "type_coverage_overall": {
      "min": 95,
      "max": 100,
      "type": "percentage",
      "severity": {
        "warning": 90,
        "high": 80,
        "critical": 70
      },
      "higherIsBetter": true,
      "description": "Strict type coverage requirement for TypeScript"
    },
    "type_coverage_params": {
      "min": 95,
      "max": 100,
      "type": "percentage",
      "severity": {
        "warning": 90,
        "high": 80,
        "critical": 70
      },
      "higherIsBetter": true
    },
    "type_coverage_returns": {
      "min": 98,
      "max": 100,
      "type": "percentage",
      "severity": {
        "warning": 95,
        "high": 90,
        "critical": 80
      },
      "higherIsBetter": true
    },
    "any_type_usage": {
      "min": 0,
      "max": 0,
      "type": "total",
      "severity": {
        "warning": 3,
        "high": 10,
        "critical": 20
      },
      "higherIsBetter": false,
      "description": "Zero tolerance for 'any' type in production code"
    }
  }
}
EOF

# Re-analyze with strict config
METRICS_CONFIG_PATH=metricsConfig.typescript.json uv run analyze ./src --language typescript
```

### Step 5: Fixing Type Coverage Issues

**Example 1: Untyped Function Parameters**

**Before:**
```typescript
function createUser(name, email, role) {
  return {
    id: generateId(),
    name,
    email,
    role,
    createdAt: new Date()
  };
}
```

**After:**
```typescript
interface User {
  id: string;
  name: string;
  email: string;
  role: 'admin' | 'user' | 'guest';
  createdAt: Date;
}

function createUser(
  name: string,
  email: string,
  role: 'admin' | 'user' | 'guest'
): User {
  return {
    id: generateId(),
    name,
    email,
    role,
    createdAt: new Date()
  };
}
```

**Example 2: Replacing `any` with Proper Types**

**Before:**
```typescript
function processData(data: any): any {
  // Process data
  return data.map((item: any) => ({
    ...item,
    processed: true
  }));
}
```

**After:**
```typescript
interface DataItem {
  id: string;
  value: number;
  metadata?: Record<string, unknown>;
}

interface ProcessedItem extends DataItem {
  processed: boolean;
}

function processData(data: DataItem[]): ProcessedItem[] {
  return data.map(item => ({
    ...item,
    processed: true
  }));
}
```

**Example 3: Generic Types Instead of `any`**

**Before:**
```typescript
class Cache {
  private data: Map<string, any> = new Map();

  get(key: string): any {
    return this.data.get(key);
  }

  set(key: string, value: any): void {
    this.data.set(key, value);
  }
}
```

**After:**
```typescript
class Cache<T> {
  private data: Map<string, T> = new Map();

  get(key: string): T | undefined {
    return this.data.get(key);
  }

  set(key: string, value: T): void {
    this.data.set(key, value);
  }
}

// Usage with type safety
const userCache = new Cache<User>();
const user = userCache.get('user-123'); // Type: User | undefined
```

### Step 6: Using Detailed Metrics to Find Violations

If Mercator supports detailed output mode:

```bash
uv run analyze ./src --language typescript --detailed
```

Or query specific files:

```bash
cat analysis_results/DataProcessor.ts.json | python -c "
import json, sys

data = json.load(sys.stdin)

print('Type Coverage Report for DataProcessor.ts')
print('=' * 60)

for func in data.get('functions', []):
    print(f\"\nFunction: {func['name']}\")
    print(f\"  Parameters: {', '.join(func.get('parameters', []))}\")
    print(f\"  Typed Parameters: {', '.join(func.get('parameters_typed', []))}\")
    print(f\"  Return Type: {func.get('return_type', 'MISSING')}\")

    # Calculate function-level type coverage
    total_params = len(func.get('parameters', []))
    typed_params = len(func.get('parameters_typed', []))
    has_return = 1 if func.get('return_type') else 0

    if total_params > 0:
        param_coverage = (typed_params / total_params) * 100
        print(f\"  Parameter Coverage: {param_coverage:.0f}%\")

    print(f\"  Return Type Coverage: {'100%' if has_return else '0%'}\")
"
```

### Step 7: Achieving 100% Type Coverage

**Track progress incrementally:**

```bash
#!/bin/bash
# track_types.sh - Monitor type coverage improvement

echo "TypeScript Type Coverage Progress"
echo "=================================="

# Get current metrics
CURRENT=$(cat analysis_results/summary.json | python -c "
import json, sys
data = json.load(sys.stdin)
metrics = data.get('codebase_metrics', {})
print(f\"{metrics.get('type_coverage_overall', 0):.1f}\")
")

# Get target
TARGET=100.0

# Calculate progress
PROGRESS=$(python -c "print(f'{$CURRENT / $TARGET * 100:.1f}')")

echo "Current Coverage: $CURRENT%"
echo "Target: $TARGET%"
echo "Progress: $PROGRESS%"

# Files remaining
REMAINING=$(cat analysis_results/summary.json | python -c "
import json, sys
data = json.load(sys.stdin)
count = 0
for result in data.get('results', []):
    metrics = result.get('metrics', {})
    if metrics.get('type_coverage_overall', 100) < 100:
        count += 1
print(count)
")

echo "Files needing work: $REMAINING"
```

### Verification

After fixing all type issues:

```bash
uv run analyze ./src --language typescript

# Verify 100% coverage
cat analysis_results/summary.json | python -c "
import json, sys
data = json.load(sys.stdin)
metrics = data.get('codebase_metrics', {})

coverage = metrics.get('type_coverage_overall', 0)
any_usage = metrics.get('any_type_usage', 999)

if coverage >= 100 and any_usage == 0:
    print('✅ SUCCESS: 100% type coverage achieved!')
    print(f'   Type Coverage: {coverage:.1f}%')
    print(f'   Any Type Usage: {any_usage}')
else:
    print(f'❌ Not quite there yet:')
    print(f'   Type Coverage: {coverage:.1f}% (target: 100%)')
    print(f'   Any Type Usage: {any_usage} (target: 0)')
"
```

### What's Next

- Enable TypeScript's `strict` mode in `tsconfig.json`
- Add ESLint rules: `@typescript-eslint/no-explicit-any`, `@typescript-eslint/explicit-function-return-type`
- Integrate with pre-commit hooks to prevent new `any` types
- Document complex types in JSDoc comments

---

## Tutorial 5: Identifying Security Issues with SAST

### Scenario

You want to scan your codebase for security vulnerabilities and hardcoded secrets before deployment. Goals:
- Detect SQL injection, XSS, command injection
- Find hardcoded API keys, passwords, tokens
- Prioritize security fixes by severity
- Verify remediation

### Step 1: Running Analysis with SAST Enabled

Mercator's SAST integration runs automatically. Analyze your codebase:

```bash
# Python project with Bandit
uv run analyze ./src --language python

# JavaScript/TypeScript with ESLint Security
uv run analyze ./src --language javascript
```

**Expected Output:**

```
===== Security Metrics =====
Total Security Findings: 12
  Critical: 2
  High: 4
  Medium: 5
  Low: 1

Total Secrets Found: 3
  Critical Secrets: 2
  High Confidence: 3

Security Score: 62/100 ❌
```

### Step 2: Understanding Security Metrics

**Key Metrics Explained:**

1. **`total_security_findings`**: All SAST-detected vulnerabilities
   - SQL injection, command injection, XSS, insecure deserialization
   - Detected by Bandit (Python) or ESLint Security (JS/TS)

2. **`critical_findings`**: Severity level "high" or "critical"
   - Must be fixed before deployment
   - Examples: SQL injection, eval() with user input, hardcoded credentials

3. **`total_secrets_found`**: Hardcoded secrets detected
   - API keys, passwords, tokens, private keys
   - Uses pattern matching + entropy analysis

4. **`critical_secrets`**: High-risk secrets
   - AWS keys, private keys, production database passwords
   - Should never be in source code

5. **`high_entropy_secrets`**: Random-looking strings (likely real secrets)
   - Entropy > 4.0 indicates cryptographic material
   - Higher priority than low-entropy strings

6. **`security_score`**: Composite 0-100 score
   - 100 = no issues
   - Decreases: -20 per critical, -10 per high, -5 per medium, -2 per low

### Step 3: Examining Security Findings

**List all security issues:**

```bash
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)

findings = []

for result in data.get('results', []):
    filepath = result['filepath'].split('/')[-1]

    # Extract SAST findings from code_smells or dedicated field
    for smell in result.get('code_smells', []):
        if 'security' in smell.get('type', '').lower() or 'eval' in smell.get('message', '').lower():
            findings.append({
                'file': filepath,
                'line': smell.get('line', 'unknown'),
                'severity': smell.get('severity', 'info'),
                'type': smell.get('type', 'unknown'),
                'message': smell['message']
            })

# Sort by severity: critical > high > medium > low
severity_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3, 'info': 4}
findings.sort(key=lambda x: severity_order.get(x['severity'], 5))

print(f'Security Findings: {len(findings)}')
print()

current_severity = None
for finding in findings:
    severity = finding['severity'].upper()

    if severity != current_severity:
        print(f'\n{severity}:')
        current_severity = severity

    print(f\"  [{finding['file']}:{finding['line']}] {finding['message']}\")
"
```

**Sample Output:**

```
Security Findings: 12

CRITICAL:
  [AuthService.py:45] Hardcoded AWS access key detected
  [DbConfig.py:12] Hardcoded database password

HIGH:
  [UserInput.py:89] eval() usage with user-controlled input (code injection)
  [ApiClient.py:234] Potential command injection via subprocess.call
  [QueryBuilder.py:134] SQL query construction with string concatenation
  [FileHandler.py:78] Path traversal vulnerability - no sanitization

MEDIUM:
  [Crypto.py:56] Use of weak cryptographic algorithm (MD5)
  [SessionManager.py:23] Insecure random number generator (random.random)
  [PasswordValidator.py:45] Weak password requirements
  [ConfigLoader.py:67] YAML load() without safe_load()
  [ResponseBuilder.py:91] Potential XSS - unescaped HTML output

LOW:
  [Logger.py:23] Logging sensitive data (password field)
```

### Step 4: Examining Secret Detection

**List all detected secrets:**

```bash
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)

secrets = []

# Secrets may be in codebase_metrics or individual results
codebase_metrics = data.get('codebase_metrics', {})
secret_details = codebase_metrics.get('secrets_details', [])

if secret_details:
    for secret in secret_details:
        secrets.append(secret)
else:
    # Fall back to extracting from results
    for result in data.get('results', []):
        filepath = result['filepath'].split('/')[-1]
        for smell in result.get('code_smells', []):
            if 'secret' in smell.get('type', '').lower() or 'password' in smell.get('message', '').lower():
                secrets.append({
                    'file': filepath,
                    'line': smell.get('line', 'unknown'),
                    'type': smell.get('type', 'secret'),
                    'message': smell['message'],
                    'entropy': smell.get('entropy', 0)
                })

# Sort by entropy (higher = more likely real secret)
secrets.sort(key=lambda x: x.get('entropy', 0), reverse=True)

print(f'Detected Secrets: {len(secrets)}')
print(f\"{'File:Line':<40} {'Type':<25} {'Entropy':<10} {'Message'}\")
print('-' * 120)

for secret in secrets:
    loc = f\"{secret.get('file', 'unknown')}:{secret.get('line', '?')}\"
    stype = secret.get('type', 'unknown')[:24]
    entropy = f\"{secret.get('entropy', 0):.2f}\"
    message = secret.get('message', '')[:60]
    print(f\"{loc:<40} {stype:<25} {entropy:<10} {message}\")
"
```

**Sample Output:**

```
Detected Secrets: 3
File:Line                                Type                      Entropy    Message
------------------------------------------------------------------------------------------------------------------------
AuthService.py:45                        aws_access_key            5.23       Hardcoded AWS access key detected
DbConfig.py:12                           password                  4.87       Hardcoded database password
ApiClient.py:78                          api_token                 3.12       Potential API token in source
```

**Entropy Interpretation:**
- **> 5.0**: Very likely a real secret (random cryptographic material)
- **4.0 - 5.0**: Probably a real secret (investigate)
- **3.0 - 4.0**: Possibly a secret or placeholder
- **< 3.0**: Likely a false positive (e.g., "password123")

### Step 5: Prioritizing Security Fixes

**Triage Strategy:**

1. **Immediate (Block Deployment):**
   - Critical secrets (AWS keys, private keys)
   - Critical findings (SQL injection, RCE)

2. **High Priority (This Sprint):**
   - High-confidence secrets
   - High severity findings (XSS, command injection)

3. **Medium Priority (Next Sprint):**
   - Medium severity findings
   - Weak crypto, insecure configs

4. **Low Priority (Backlog):**
   - Low severity findings
   - Logging sensitive data

### Step 6: Remediation Guidance

**Issue 1: Hardcoded AWS Keys**

**Before:**
```python
# AuthService.py
AWS_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"

s3_client = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY
)
```

**After:**
```python
# AuthService.py
import os

# Use environment variables
s3_client = boto3.client(
    's3',
    aws_access_key_id=os.environ['AWS_ACCESS_KEY_ID'],
    aws_secret_access_key=os.environ['AWS_SECRET_ACCESS_KEY']
)
```

**.env file (NOT committed to git):**
```bash
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

**.gitignore:**
```
.env
.env.local
.env.production
secrets/
```

**Issue 2: SQL Injection**

**Before:**
```python
# QueryBuilder.py
def get_user(username):
    query = f"SELECT * FROM users WHERE username = '{username}'"
    cursor.execute(query)  # VULNERABLE!
    return cursor.fetchone()
```

**After:**
```python
# QueryBuilder.py
def get_user(username):
    query = "SELECT * FROM users WHERE username = %s"
    cursor.execute(query, (username,))  # Parameterized query
    return cursor.fetchone()
```

**Issue 3: eval() Usage**

**Before:**
```python
# Calculator.py
def calculate(expression):
    return eval(expression)  # DANGEROUS!

result = calculate(user_input)  # RCE vulnerability
```

**After:**
```python
# Calculator.py
import ast
import operator

ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv
}

def calculate(expression):
    tree = ast.parse(expression, mode='eval')

    def eval_node(node):
        if isinstance(node, ast.Num):
            return node.n
        elif isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in ALLOWED_OPS:
                raise ValueError(f"Unsupported operation: {op_type}")
            return ALLOWED_OPS[op_type](eval_node(node.left), eval_node(node.right))
        else:
            raise ValueError(f"Unsupported node type: {type(node)}")

    return eval_node(tree.body)

# Safe to use with user input
result = calculate(user_input)
```

**Issue 4: Command Injection**

**Before:**
```python
# FileProcessor.py
import os

def convert_file(filename):
    os.system(f"convert {filename} output.png")  # VULNERABLE!
```

**After:**
```python
# FileProcessor.py
import subprocess
from pathlib import Path

def convert_file(filename):
    # Validate filename
    filepath = Path(filename).resolve()
    if not filepath.exists():
        raise ValueError("File not found")

    # Use subprocess with list (not shell=True)
    subprocess.run(
        ['convert', str(filepath), 'output.png'],
        check=True,
        capture_output=True
    )
```

### Step 7: Verifying Fixes

After remediation, re-run analysis:

```bash
uv run analyze ./src --language python

# Check security score improvement
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)
metrics = data.get('codebase_metrics', {})

print('Security Status:')
print(f\"  Security Score: {metrics.get('security_score', 0)}/100\")
print(f\"  Total Findings: {metrics.get('total_security_findings', 0)}\")
print(f\"  Critical Findings: {metrics.get('critical_findings', 0)}\")
print(f\"  Total Secrets: {metrics.get('total_secrets_found', 0)}\")
print(f\"  Critical Secrets: {metrics.get('critical_secrets', 0)}\")

# Success criteria
if (metrics.get('critical_findings', 999) == 0 and
    metrics.get('critical_secrets', 999) == 0):
    print('\n✅ PASS: No critical security issues!')
else:
    print('\n❌ FAIL: Critical issues remain')
"
```

**Before vs After:**

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| Security Score | 62/100 | 94/100 | +52% ✅ |
| Total Findings | 12 | 3 | -75% ✅ |
| Critical Findings | 2 | 0 | -100% ✅ |
| Total Secrets | 3 | 0 | -100% ✅ |

### What's Next

- Integrate secret scanning in pre-commit hooks (e.g., git-secrets, trufflehog)
- Set up SAST in CI/CD to block merges with critical findings
- Regular security audits (quarterly)
- Developer training on secure coding practices

---

## Tutorial 6: Tracking Technical Debt with SQALE

### Scenario

You want to quantify and track technical debt across sprints using the SQALE (Software Quality Assessment based on Lifecycle Expectations) methodology. Goals:
- Calculate current technical debt in hours/days
- Understand debt ratio (% of development cost)
- Track debt paydown progress
- Report to stakeholders

### Step 1: Understanding SQALE Metrics

Mercator calculates two key SQALE metrics:

1. **`sqale_debt_minutes`**: Total remediation time in minutes
   - Sum of estimated time to fix all quality issues
   - Based on industry-standard remediation costs

2. **`sqale_debt_ratio`**: Debt as % of development cost
   - Formula: `(debt_minutes / development_minutes) × 100`
   - Development minutes = total_lines × 0.06 (average 1 hour per 1000 lines)

**SQALE Rating Scale:**
- **A**: ≤5% (Excellent - minimal debt)
- **B**: 6-10% (Good - manageable debt)
- **C**: 11-20% (Fair - needs attention)
- **D**: 21-50% (Poor - significant debt)
- **E**: >50% (Very Poor - critical debt)

### Step 2: Baseline Analysis

Run analysis to establish baseline:

```bash
uv run analyze ./src --language python

# Extract SQALE metrics
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)
metrics = data.get('codebase_metrics', {})

debt_minutes = metrics.get('sqale_debt_minutes', 0)
debt_ratio = metrics.get('sqale_debt_ratio', 0)
total_lines = metrics.get('total_lines', 0)

# Convert to human-readable
debt_hours = debt_minutes / 60
debt_days = debt_hours / 8  # 8-hour workday

# Determine rating
if debt_ratio <= 5:
    rating = 'A (Excellent)'
elif debt_ratio <= 10:
    rating = 'B (Good)'
elif debt_ratio <= 20:
    rating = 'C (Fair)'
elif debt_ratio <= 50:
    rating = 'D (Poor)'
else:
    rating = 'E (Very Poor)'

print('SQALE Technical Debt Report')
print('=' * 60)
print(f'Total Lines of Code: {total_lines:,}')
print(f'Technical Debt: {debt_minutes:,.0f} minutes ({debt_hours:.1f} hours, {debt_days:.1f} days)')
print(f'Debt Ratio: {debt_ratio:.1f}%')
print(f'SQALE Rating: {rating}')
print('=' * 60)
"
```

**Sample Output:**

```
SQALE Technical Debt Report
============================================================
Total Lines of Code: 28,453
Technical Debt: 1,247 minutes (20.8 hours, 2.6 days)
Debt Ratio: 8.3%
SQALE Rating: B (Good)
============================================================
```

### Step 3: Interpreting Debt Ratios

**What does 8.3% debt ratio mean?**

- You wrote ~28,500 lines of code (estimated 28.5 dev hours)
- It would take ~21 hours to fix all quality issues
- Debt is 8.3% of the development cost
- Rating: B (Good) - manageable, but room for improvement

**Acceptable Thresholds:**
- **New projects**: Aim for A (≤5%)
- **Active projects**: B-C (6-20%) is common
- **Legacy projects**: D (21-50%) acceptable if improving
- **Critical systems**: Should not exceed 10%

### Step 4: Understanding Debt Breakdown

SQALE debt comes from various issue types:

```bash
cat analysis_results/summary.json | python -c "
import json, sys

data = json.load(sys.stdin)

# Aggregate issues by type
issue_costs = {}

for result in data.get('results', []):
    for smell in result.get('code_smells', []):
        smell_type = smell.get('type', 'unknown')
        # Estimate remediation time based on type
        if 'complexity' in smell_type.lower():
            time_minutes = 30  # 30 min to refactor complex method
        elif 'documentation' in smell_type.lower():
            time_minutes = 10  # 10 min to add docs
        elif 'duplication' in smell_type.lower():
            time_minutes = 20  # 20 min to deduplicate
        elif 'dead code' in smell_type.lower():
            time_minutes = 5   # 5 min to remove dead code
        else:
            time_minutes = 15  # 15 min generic

        issue_costs.setdefault(smell_type, {'count': 0, 'minutes': 0})
        issue_costs[smell_type]['count'] += 1
        issue_costs[smell_type]['minutes'] += time_minutes

# Sort by total time
sorted_issues = sorted(issue_costs.items(), key=lambda x: x[1]['minutes'], reverse=True)

print('Technical Debt Breakdown:')
print(f\"{'Issue Type':<40} {'Count':<10} {'Time (hrs)':<12} {'% of Debt'}\")
print('-' * 80)

total_minutes = sum(v['minutes'] for v in issue_costs.values())

for issue_type, data in sorted_issues[:10]:
    hours = data['minutes'] / 60
    pct = (data['minutes'] / total_minutes * 100) if total_minutes > 0 else 0
    print(f\"{issue_type:<40} {data['count']:<10} {hours:<12.1f} {pct:.1f}%\")

print('-' * 80)
print(f\"{'TOTAL':<40} {sum(v['count'] for v in issue_costs.values()):<10} {total_minutes / 60:<12.1f} 100.0%\")
"
```

**Sample Output:**

```
Technical Debt Breakdown:
Issue Type                               Count      Time (hrs)   % of Debt
--------------------------------------------------------------------------------
High cyclomatic complexity               23         11.5         55.2%
Missing documentation                    45         7.5          36.0%
Code duplication                         8          2.7          12.8%
Dead code detected                       12         1.0          4.8%
Long method                              7          3.5          16.8%
--------------------------------------------------------------------------------
TOTAL                                    95         20.8         100.0%
```

**Insight**: 55% of debt is from complex methods - refactoring focus area!

### Step 5: Creating a Debt Paydown Plan

**Goal**: Reduce debt ratio from 8.3% (B) to 5% (A) over 2 sprints

**Sprint 1 Plan (Target: 7%)**
- Refactor top 5 most complex methods (save 2.5 hours)
- Remove all dead code (save 1.0 hour)
- **Total savings**: 3.5 hours → New ratio: ~6.8%

**Sprint 2 Plan (Target: 5%)**
- Add documentation to 20 undocumented functions (save 3.3 hours)
- Deduplicate code in 4 modules (save 1.3 hours)
- **Total savings**: 4.6 hours → New ratio: ~4.9% (A rating!)

### Step 6: Tracking Debt Reduction

Create a tracking script:

```bash
#!/bin/bash
# track_debt.sh - Monitor SQALE debt over time

RESULTS_FILE="analysis_results/summary.json"
TRACKING_FILE="debt_tracking.csv"

# Initialize tracking file if it doesn't exist
if [ ! -f "$TRACKING_FILE" ]; then
    echo "Date,Commit,Total_Lines,Debt_Minutes,Debt_Ratio,Rating" > "$TRACKING_FILE"
fi

# Extract current metrics
python3 << 'PYTHON'
import json
import sys
from datetime import datetime

with open(sys.argv[1]) as f:
    data = json.load(f)

metrics = data.get('codebase_metrics', {})

debt_minutes = metrics.get('sqale_debt_minutes', 0)
debt_ratio = metrics.get('sqale_debt_ratio', 0)
total_lines = metrics.get('total_lines', 0)

# Determine rating
if debt_ratio <= 5:
    rating = 'A'
elif debt_ratio <= 10:
    rating = 'B'
elif debt_ratio <= 20:
    rating = 'C'
elif debt_ratio <= 50:
    rating = 'D'
else:
    rating = 'E'

# Get git commit (if available)
import subprocess
try:
    commit = subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD']).decode().strip()
except:
    commit = 'unknown'

# Output CSV row
date = datetime.now().strftime('%Y-%m-%d')
print(f"{date},{commit},{total_lines},{debt_minutes},{debt_ratio:.1f},{rating}")

# Append to tracking file
with open(sys.argv[2], 'a') as f:
    f.write(f"{date},{commit},{total_lines},{debt_minutes},{debt_ratio:.1f},{rating}\n")

PYTHON "$RESULTS_FILE" "$TRACKING_FILE"

echo "Debt tracking updated in $TRACKING_FILE"
```

Make it executable:

```bash
chmod +x track_debt.sh
```

**Run after each sprint:**

```bash
uv run analyze ./src
./track_debt.sh
```

### Step 7: Reporting to Stakeholders

**Generate executive summary:**

```bash
cat debt_tracking.csv | python3 << 'PYTHON'
import csv
import sys
from datetime import datetime

rows = list(csv.DictReader(sys.stdin))

if len(rows) < 2:
    print("Not enough data for trend analysis")
    sys.exit(0)

# Latest vs baseline
baseline = rows[0]
latest = rows[-1]

baseline_debt = float(baseline['Debt_Minutes'])
latest_debt = float(latest['Debt_Minutes'])
debt_change = latest_debt - baseline_debt
debt_pct_change = (debt_change / baseline_debt * 100) if baseline_debt > 0 else 0

baseline_ratio = float(baseline['Debt_Ratio'])
latest_ratio = float(latest['Debt_Ratio'])
ratio_change = latest_ratio - baseline_ratio

print("Technical Debt Executive Summary")
print("=" * 60)
print(f"Tracking Period: {baseline['Date']} to {latest['Date']}")
print(f"Data Points: {len(rows)}")
print()
print("Current Status:")
print(f"  Debt: {latest_debt:.0f} minutes ({latest_debt / 60:.1f} hours)")
print(f"  Debt Ratio: {latest_ratio:.1f}%")
print(f"  SQALE Rating: {latest['Rating']}")
print()
print("Progress Since Baseline:")
print(f"  Debt Change: {debt_change:+.0f} minutes ({debt_pct_change:+.1f}%)")
print(f"  Ratio Change: {ratio_change:+.1f} percentage points")
print()

if debt_change < 0:
    print(f"✅ Trend: IMPROVING (reduced by {abs(debt_pct_change):.1f}%)")
elif debt_change > 0:
    print(f"❌ Trend: DEGRADING (increased by {debt_pct_change:.1f}%)")
else:
    print("➡️  Trend: STABLE")

print("=" * 60)

# Sprint-by-sprint breakdown
print("\nSprint History:")
print(f"{'Date':<12} {'Commit':<10} {'Debt (hrs)':<12} {'Ratio %':<10} {'Rating'}")
print('-' * 60)
for row in rows:
    debt_hrs = float(row['Debt_Minutes']) / 60
    print(f"{row['Date']:<12} {row['Commit']:<10} {debt_hrs:<12.1f} {row['Debt_Ratio']:<10} {row['Rating']}")

PYTHON
```

**Sample Executive Summary:**

```
Technical Debt Executive Summary
============================================================
Tracking Period: 2025-01-01 to 2025-02-15
Data Points: 4

Current Status:
  Debt: 897 minutes (15.0 hours)
  Debt Ratio: 4.8%
  SQALE Rating: A

Progress Since Baseline:
  Debt Change: -350 minutes (-28.1%)
  Ratio Change: -3.5 percentage points

✅ Trend: IMPROVING (reduced by 28.1%)
============================================================

Sprint History:
Date         Commit     Debt (hrs)   Ratio %    Rating
------------------------------------------------------------
2025-01-01   a1b2c3d    20.8         8.3        B
2025-01-15   e4f5g6h    17.3         7.1        B
2025-02-01   i7j8k9l    15.9         5.9        B
2025-02-15   m0n1o2p    15.0         4.8        A
```

**Stakeholder-friendly visualization** (optional):

```python
import matplotlib.pyplot as plt
import csv

# Load tracking data
with open('debt_tracking.csv') as f:
    reader = csv.DictReader(f)
    data = list(reader)

dates = [row['Date'] for row in data]
ratios = [float(row['Debt_Ratio']) for row in data]
ratings = [row['Rating'] for row in data]

# Plot
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(dates, ratios, marker='o', linewidth=2, markersize=8)

# SQALE rating zones
ax.axhspan(0, 5, alpha=0.2, color='green', label='A (Excellent)')
ax.axhspan(5, 10, alpha=0.2, color='yellow', label='B (Good)')
ax.axhspan(10, 20, alpha=0.2, color='orange', label='C (Fair)')
ax.axhspan(20, 50, alpha=0.2, color='red', label='D (Poor)')

ax.set_xlabel('Sprint')
ax.set_ylabel('Debt Ratio (%)')
ax.set_title('Technical Debt Trend (SQALE)')
ax.legend()
ax.grid(True, alpha=0.3)

plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('debt_trend.png', dpi=150)
print("Chart saved to debt_trend.png")
```

### What's Next

- Set debt ratio targets for each quarter
- Allocate 20% of sprint capacity to debt paydown
- Track debt by module/team
- Prevent new debt with CI quality gates

---

## Programmatic API Usage Examples

Mercator can be used as a Python library in your own scripts and applications.

### 8.1 Basic Programmatic Usage

```python
from code_analysis import core

# Analyze a directory
results = core.analyze_files(
    directory="./src",
    language="python"  # Optional: filter by language
)

# Iterate through results
for result in results:
    print(f"File: {result.filepath}")
    print(f"  Lines: {result.metrics.get('loc', 0)}")
    print(f"  Complexity: {result.metrics.get('avg_cyclomatic_complexity', 0):.2f}")
    print(f"  Classes: {len(result.classes)}")
    print(f"  Functions: {len(result.functions)}")

    # Check for issues
    if result.code_smells:
        print(f"  Code Smells: {len(result.code_smells)}")
        for smell in result.code_smells:
            print(f"    - {smell['type']}: {smell['message']}")

    print()
```

### 8.2 Custom Configuration

```python
from code_analysis.config import AnalysisConfig
from code_analysis import core

# Create custom configuration
config = AnalysisConfig(
    max_workers=8,              # Use 8 parallel workers
    chunk_size=200,             # Process 200 files per batch
    log_level="DEBUG",          # Verbose logging
    streaming_threshold=5 * 1024 * 1024,  # 5MB streaming threshold
    detailed_output=True        # Include detailed output
)

# Run analysis with custom config
results = core.analyze_files(
    directory="./large_project",
    config=config
)

print(f"Analyzed {len(results)} files")
```

### 8.3 Filtering and Processing Results

```python
from code_analysis import core

results = core.analyze_files(directory="./src", language="python")

# Find all high-complexity functions
print("High Complexity Functions (complexity > 15):")
for result in results:
    for func in result.functions:
        complexity = func.metrics.get('cyclomatic_complexity', 0)
        if complexity > 15:
            print(f"  {result.filepath}::{func.name} (complexity: {complexity})")

print()

# Find files with low documentation coverage
print("Poorly Documented Files (<50% coverage):")
for result in results:
    doc_coverage = result.metrics.get('documentation_coverage', 100)
    if doc_coverage < 50:
        print(f"  {result.filepath}: {doc_coverage:.1f}% documented")

print()

# Calculate codebase statistics
total_loc = sum(r.metrics.get('loc', 0) for r in results)
avg_complexity = sum(r.metrics.get('avg_cyclomatic_complexity', 0) for r in results) / len(results)
total_smells = sum(len(r.code_smells) for r in results)

print("Codebase Statistics:")
print(f"  Total LOC: {total_loc:,}")
print(f"  Average Complexity: {avg_complexity:.2f}")
print(f"  Total Code Smells: {total_smells}")
```

### 8.4 Custom Metric Threshold Checking

```python
from code_analysis.metrics.evaluator import MetricEvaluator
from code_analysis import core

# Load custom thresholds
evaluator = MetricEvaluator("metricsConfig.json")

# Analyze files
results = core.analyze_files(directory="./src")

# Evaluate metrics
critical_issues = []
warning_issues = []

for result in results:
    issues = evaluator.evaluate_metrics(result.metrics, "file")

    for issue in issues:
        if issue.severity == "critical":
            critical_issues.append({
                'file': result.filepath,
                'metric': issue.metric,
                'value': issue.value,
                'threshold': issue.threshold
            })
        elif issue.severity == "warning":
            warning_issues.append({
                'file': result.filepath,
                'metric': issue.metric,
                'value': issue.value
            })

# Report
print(f"Critical Issues: {len(critical_issues)}")
for issue in critical_issues[:5]:
    print(f"  {issue['file']}: {issue['metric']} = {issue['value']} (threshold: {issue['threshold']})")

print(f"\nWarning Issues: {len(warning_issues)}")

# Fail if critical issues found
if critical_issues:
    print("\n❌ FAIL: Critical quality issues detected")
    exit(1)
else:
    print("\n✅ PASS: No critical issues")
```

### 8.5 Exporting Results to Custom Formats

```python
import json
import csv
from code_analysis import core

results = core.analyze_files(directory="./src")

# Export to CSV
with open('metrics_report.csv', 'w', newline='') as csvfile:
    fieldnames = ['filepath', 'loc', 'complexity', 'documentation', 'smells']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    writer.writeheader()
    for result in results:
        writer.writerow({
            'filepath': result.filepath,
            'loc': result.metrics.get('loc', 0),
            'complexity': result.metrics.get('avg_cyclomatic_complexity', 0),
            'documentation': result.metrics.get('documentation_coverage', 0),
            'smells': len(result.code_smells)
        })

print("CSV report exported to metrics_report.csv")

# Export to custom JSON
custom_report = {
    'summary': {
        'total_files': len(results),
        'total_loc': sum(r.metrics.get('loc', 0) for r in results),
        'avg_complexity': sum(r.metrics.get('avg_cyclomatic_complexity', 0) for r in results) / len(results)
    },
    'files': [
        {
            'path': r.filepath,
            'metrics': r.metrics,
            'issues': len(r.code_smells)
        }
        for r in results
    ]
}

with open('custom_report.json', 'w') as f:
    json.dump(custom_report, f, indent=2)

print("Custom JSON report exported to custom_report.json")
```

### 8.6 Integrating with Other Tools

```python
from code_analysis import core
import requests

# Analyze code
results = core.analyze_files(directory="./src")

# Send metrics to monitoring system (e.g., Prometheus, Datadog)
metrics = {
    'codebase.loc': sum(r.metrics.get('loc', 0) for r in results),
    'codebase.complexity': sum(r.metrics.get('avg_cyclomatic_complexity', 0) for r in results) / len(results),
    'codebase.code_smells': sum(len(r.code_smells) for r in results),
    'codebase.security_findings': sum(r.metrics.get('security_findings', 0) for r in results)
}

# Post to monitoring API
response = requests.post(
    'https://api.datadog.com/api/v1/metrics',
    json={'metrics': [
        {
            'metric': f'mercator.{key}',
            'points': [[int(time.time()), value]],
            'type': 'gauge'
        }
        for key, value in metrics.items()
    ]},
    headers={'DD-API-KEY': os.environ['DATADOG_API_KEY']}
)

print(f"Metrics posted to Datadog: {response.status_code}")
```

---

## Advanced Examples

### 9.1 Analyzing Only Changed Files (Git Integration)

Incremental analysis for faster CI pipelines:

```bash
#!/bin/bash
# analyze_changed_files.sh - Only analyze files changed in last commit

# Get changed files from git
CHANGED_FILES=$(git diff --name-only HEAD~1 HEAD | grep -E '\.(py|js|ts|tsx|cs|rb)$')

if [ -z "$CHANGED_FILES" ]; then
    echo "No code files changed"
    exit 0
fi

echo "Analyzing changed files:"
echo "$CHANGED_FILES"

# Create temporary directory for results
mkdir -p changed_results

# Analyze each changed file
for file in $CHANGED_FILES; do
    if [ -f "$file" ]; then
        echo "Analyzing $file..."
        uv run analyze "$file" --output-dir=changed_results
    fi
done

# Aggregate results
echo ""
echo "Analysis complete for ${CHANGED_FILES} file(s)"
cat changed_results/summary.json | python -c "
import json, sys
data = json.load(sys.stdin)
metrics = data.get('codebase_metrics', {})
print(f\"Average Complexity: {metrics.get('avg_cyclomatic_complexity', 0):.2f}\")
print(f\"Code Smells: {sum(len(r.get('code_smells', [])) for r in data.get('results', []))}\")
"
```

### 9.2 Generating Custom HTML Reports

Create a visual HTML report from JSON results:

```python
#!/usr/bin/env python3
# generate_html_report.py - Create HTML report from analysis results

import json
import sys
from pathlib import Path
from datetime import datetime

def generate_html_report(summary_json_path: str, output_html_path: str):
    """Generate HTML report from Mercator analysis results."""

    with open(summary_json_path) as f:
        data = json.load(f)

    metrics = data.get('codebase_metrics', {})
    results = data.get('results', [])

    # HTML template
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Mercator Code Quality Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
            .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }}
            h1 {{ color: #333; border-bottom: 3px solid #007bff; padding-bottom: 10px; }}
            .metric-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; margin: 20px 0; }}
            .metric-card {{ background: #f8f9fa; border-left: 4px solid #007bff; padding: 15px; }}
            .metric-card h3 {{ margin: 0 0 10px 0; color: #555; font-size: 14px; }}
            .metric-card .value {{ font-size: 32px; font-weight: bold; color: #007bff; }}
            .metric-card .label {{ color: #777; font-size: 12px; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background: #007bff; color: white; }}
            tr:hover {{ background: #f5f5f5; }}
            .good {{ color: green; }}
            .warning {{ color: orange; }}
            .critical {{ color: red; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Code Quality Report</h1>
            <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>Files Analyzed:</strong> {len(results)}</p>

            <h2>Key Metrics</h2>
            <div class="metric-grid">
                <div class="metric-card">
                    <h3>Lines of Code</h3>
                    <div class="value">{metrics.get('total_lines', 0):,}</div>
                    <div class="label">Total lines</div>
                </div>
                <div class="metric-card">
                    <h3>Avg Complexity</h3>
                    <div class="value">{metrics.get('avg_cyclomatic_complexity', 0):.1f}</div>
                    <div class="label">Cyclomatic complexity</div>
                </div>
                <div class="metric-card">
                    <h3>Documentation</h3>
                    <div class="value">{metrics.get('documentation_coverage', 0):.1f}%</div>
                    <div class="label">Coverage</div>
                </div>
                <div class="metric-card">
                    <h3>Code Smells</h3>
                    <div class="value">{sum(len(r.get('code_smells', [])) for r in results)}</div>
                    <div class="label">Total issues</div>
                </div>
            </div>

            <h2>File Details</h2>
            <table>
                <thead>
                    <tr>
                        <th>File</th>
                        <th>LOC</th>
                        <th>Complexity</th>
                        <th>Documentation %</th>
                        <th>Issues</th>
                    </tr>
                </thead>
                <tbody>
    """

    # Add file rows
    for result in sorted(results, key=lambda r: r.get('metrics', {}).get('avg_cyclomatic_complexity', 0), reverse=True):
        filepath = Path(result['filepath']).name
        metrics = result.get('metrics', {})
        loc = metrics.get('loc', 0)
        complexity = metrics.get('avg_cyclomatic_complexity', 0)
        docs = metrics.get('documentation_coverage', 0)
        issues = len(result.get('code_smells', []))

        complexity_class = 'good' if complexity < 10 else ('warning' if complexity < 20 else 'critical')

        html += f"""
                    <tr>
                        <td>{filepath}</td>
                        <td>{loc}</td>
                        <td class="{complexity_class}">{complexity:.1f}</td>
                        <td>{docs:.1f}%</td>
                        <td>{issues}</td>
                    </tr>
        """

    html += """
                </tbody>
            </table>
        </div>
    </body>
    </html>
    """

    # Write HTML file
    with open(output_html_path, 'w') as f:
        f.write(html)

    print(f"HTML report generated: {output_html_path}")

if __name__ == '__main__':
    summary_path = sys.argv[1] if len(sys.argv) > 1 else 'analysis_results/summary.json'
    output_path = sys.argv[2] if len(sys.argv) > 2 else 'code_quality_report.html'

    generate_html_report(summary_path, output_path)
```

**Usage:**

```bash
# Generate HTML report
python generate_html_report.py analysis_results/summary.json report.html

# Open in browser
open report.html  # macOS
xdg-open report.html  # Linux
start report.html  # Windows
```

### 9.3 Comparing Two Versions

Compare code quality between releases:

```bash
#!/bin/bash
# compare_versions.sh - Compare metrics between two git commits

# Usage: ./compare_versions.sh <old_commit> <new_commit>

OLD_COMMIT=${1:-HEAD~10}
NEW_COMMIT=${2:-HEAD}

echo "Comparing $OLD_COMMIT vs $NEW_COMMIT"

# Analyze old version
git checkout $OLD_COMMIT
uv run analyze ./src --output-dir=./results_old
cp results_old/summary.json summary_old.json

# Analyze new version
git checkout $NEW_COMMIT
uv run analyze ./src --output-dir=./results_new
cp results_new/summary.json summary_new.json

# Compare metrics
python3 << 'PYTHON'
import json

with open('summary_old.json') as f:
    old = json.load(f)
with open('summary_new.json') as f:
    new = json.load(f)

old_m = old.get('codebase_metrics', {})
new_m = new.get('codebase_metrics', {})

print("\nMetrics Comparison:")
print(f"{'Metric':<35} {'Old':<15} {'New':<15} {'Change'}")
print('-' * 75)

metrics_to_compare = [
    ('total_lines', False),
    ('avg_cyclomatic_complexity', True),
    ('documentation_coverage', False),
    ('type_coverage_overall', False),
    ('security_findings', True),
    ('sqale_debt_ratio', True)
]

for metric, lower_is_better in metrics_to_compare:
    old_val = old_m.get(metric, 0)
    new_val = new_m.get(metric, 0)
    change = new_val - old_val
    pct = (change / old_val * 100) if old_val != 0 else 0

    if change == 0:
        emoji = '='
    elif (change < 0 and lower_is_better) or (change > 0 and not lower_is_better):
        emoji = '✅'
    else:
        emoji = '❌'

    print(f"{metric:<35} {old_val:<15.2f} {new_val:<15.2f} {change:+.2f} ({pct:+.1f}%) {emoji}")

PYTHON

# Cleanup
rm summary_old.json summary_new.json
```

**Usage:**

```bash
# Compare last 10 commits to current
./compare_versions.sh HEAD~10 HEAD

# Compare specific releases
./compare_versions.sh v1.0.0 v2.0.0
```

---

## Common Patterns and Recipes

### 10.1 Ignore False Positives

**Pattern**: Dead code in registry patterns

Mercator may flag registry methods as "dead code" when they're actually used through dynamic lookups.

**Solution**: Document known false positives

```python
# In your codebase documentation (e.g., CONTRIBUTING.md)
"""
## Known False Positives

The following patterns are flagged by Mercator but are intentional:

1. **Registry Pattern Methods** (`code_analysis/registry.py`)
   - `register()`, `get()`, `has()` methods appear unused
   - These are called dynamically via dictionary lookups
   - Safe to ignore

2. **Test Fixtures** (`tests/conftest.py`)
   - Fixtures may appear unused but are injected by pytest
   - Safe to ignore

3. **Abstract Base Classes** (`code_analysis/analyzers/base.py`)
   - Abstract methods flagged as unused
   - Implemented by subclasses
   - Safe to ignore
"""
```

**Or filter in reporting**:

```python
# Filter dead code warnings
def filter_false_positives(code_smells):
    """Remove known false positives from code smells."""
    false_positive_patterns = [
        ('registry.py', 'dead_method'),
        ('conftest.py', 'dead_method'),
        ('base.py', 'dead_method')
    ]

    filtered = []
    for smell in code_smells:
        is_false_positive = any(
            pattern in smell.get('file', '') and smell.get('type') == smell_type
            for pattern, smell_type in false_positive_patterns
        )

        if not is_false_positive:
            filtered.append(smell)

    return filtered
```

### 10.2 Gradual Quality Improvement

**Pattern**: Incremental threshold tightening

Don't try to fix everything at once. Gradually improve quality over time.

**Strategy**:

1. **Month 1**: Start with relaxed thresholds
   ```bash
   cp examples/metricsConfig.relaxed.json metricsConfig.json
   ```

2. **Month 2**: Fix critical issues, tighten slightly
   ```json
   {
     "avg_cyclomatic_complexity": {
       "max": 12,  // Was 15
       "severity": {
         "warning": 12,
         "high": 18,
         "critical": 25
       }
     }
   }
   ```

3. **Month 3**: Continue tightening
   ```json
   {
     "avg_cyclomatic_complexity": {
       "max": 10,  // Was 12
       "severity": {
         "warning": 10,
         "high": 15,
         "critical": 20
       }
     }
   }
   ```

4. **Month 6**: Reach target thresholds
   ```bash
   cp examples/metricsConfig.strict.json metricsConfig.json
   ```

**Track progress**:

```bash
# Save threshold history
git log --follow --all -p -- metricsConfig.json
```

### 10.3 Team Adoption Strategy

**Pattern**: Getting team buy-in for code quality tools

**Phase 1: Pilot** (Week 1-2)
- Run Mercator on 1-2 modules
- Share results in team meeting
- Get feedback on thresholds

**Phase 2: Team Training** (Week 3)
- Workshop: How to interpret metrics
- Live demo: Fixing code smells
- Document: Add to CONTRIBUTING.md

**Phase 3: Establish Standards** (Week 4)
- Team decides on `metricsConfig.json` thresholds
- Commit configuration to repo
- Add to README

**Phase 4: CI Integration** (Week 5)
- Add to CI pipeline (non-blocking)
- Monitor for 2 weeks
- Gather feedback

**Phase 5: Enforcement** (Week 7+)
- Make quality gates blocking
- Set up Slack notifications
- Monthly quality review meetings

**Communication Template**:

```markdown
# Code Quality Initiative

## Why?
- Reduce bugs in production
- Make codebase easier to maintain
- Establish consistent standards

## How?
- Automated analysis with Mercator
- Clear, measurable metrics
- Incremental improvement (not all at once)

## What's expected?
- New code meets quality standards
- Gradual improvement of existing code
- 20% of sprint capacity for debt paydown

## Support
- Training sessions every Friday
- Quality dashboard: https://quality.example.com
- Slack channel: #code-quality
```

### 10.4 Pre-Commit Hook Integration

Prevent bad code from being committed:

```bash
# .git/hooks/pre-commit
#!/bin/bash
# Pre-commit hook to check code quality

# Get staged files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM | grep -E '\.(py|js|ts)$')

if [ -z "$STAGED_FILES" ]; then
    exit 0
fi

echo "Running Mercator on staged files..."

# Create temp directory
TMP_DIR=$(mktemp -d)

# Analyze staged files
for file in $STAGED_FILES; do
    if [ -f "$file" ]; then
        uv run analyze "$file" --output-dir="$TMP_DIR" 2>/dev/null
    fi
done

# Check for critical issues
python3 << PYTHON
import json
import sys
from pathlib import Path

summary_path = Path("$TMP_DIR") / "summary.json"
if not summary_path.exists():
    sys.exit(0)

with open(summary_path) as f:
    data = json.load(f)

metrics = data.get('codebase_metrics', {})
critical_issues = []

# Check for critical problems
if metrics.get('critical_secrets', 0) > 0:
    critical_issues.append(f"❌ Critical secrets detected: {metrics['critical_secrets']}")

if metrics.get('critical_findings', 0) > 0:
    critical_issues.append(f"❌ Critical security findings: {metrics['critical_findings']}")

if metrics.get('avg_cyclomatic_complexity', 0) > 20:
    critical_issues.append(f"❌ Very high complexity: {metrics['avg_cyclomatic_complexity']:.1f}")

if critical_issues:
    print("\nPre-commit quality check FAILED:")
    for issue in critical_issues:
        print(f"  {issue}")
    print("\nPlease fix these issues before committing.")
    print("To bypass this check, use: git commit --no-verify\n")
    sys.exit(1)

print("✅ Code quality check passed")
PYTHON

exit_code=$?

# Cleanup
rm -rf "$TMP_DIR"

exit $exit_code
```

**Install hook**:

```bash
chmod +x .git/hooks/pre-commit
```

---

## Conclusion

This guide covered the most common Mercator usage scenarios:

1. **New projects**: Establish quality baselines
2. **Legacy code**: Prioritize and track improvements
3. **CI/CD**: Automate quality gates
4. **TypeScript**: Achieve 100% type coverage
5. **Security**: Detect vulnerabilities and secrets
6. **Technical debt**: Track and reduce SQALE debt
7. **Programmatic API**: Integrate with custom tools
8. **Advanced patterns**: Git integration, reporting, comparisons

For more information:
- **Architecture**: See `/Users/michael.vandyke@fidelitylife.com/Dev/mercator/CLAUDE.md`
- **Metrics Reference**: See `/Users/michael.vandyke@fidelitylife.com/Dev/mercator/metricsConfig.json`
- **API Documentation**: See `/Users/michael.vandyke@fidelitylife.com/Dev/mercator/docs/` (coming soon)

**Need help?** Open an issue at https://github.com/your-org/mercator/issues
