# Mercator Configuration Examples

This directory contains example configurations for Mercator that demonstrate different use cases and quality standards.

## Available Examples

### 1. metricsConfig.strict.json

**Use Case**: New projects with high quality standards

**Characteristics**:
- Low complexity thresholds (max avg cyclomatic complexity: 5)
- Short method lengths (max avg: 15 lines)
- High comment requirements (25-35%)
- Low coupling (max avg CBO: 3)
- Zero tolerance for dead code
- Minimal duplication allowed (max 2%)

**When to Use**:
- Greenfield projects
- Microservices with strict quality gates
- Critical systems requiring high maintainability
- Teams practicing TDD/BDD
- Code that will be maintained long-term

**Example**:
```bash
cp examples/metricsConfig.strict.json metricsConfig.json
uv run analyze ./src
```

### 2. metricsConfig.relaxed.json

**Use Case**: Legacy codebases and brownfield projects

**Characteristics**:
- Higher complexity tolerance (max avg cyclomatic complexity: 15)
- Longer method lengths allowed (max avg: 30 lines)
- Flexible comment requirements (10-50%)
- Higher coupling tolerance (max avg CBO: 10)
- Allows some dead code and duplication
- Lower maintainability index thresholds

**When to Use**:
- Brownfield projects with technical debt
- Legacy systems undergoing refactoring
- Initial codebase assessment
- Gradual quality improvement initiatives
- Third-party code integration

**Example**:
```bash
cp examples/metricsConfig.relaxed.json metricsConfig.json
uv run analyze ./legacy-code
```

### 3. .env.example

**Use Case**: Environment-specific configuration template

**Contents**:
- Output directory configuration
- Worker thread settings
- Logging configuration
- Caching options
- File processing thresholds
- Chunk size tuning

**Setup**:
```bash
cp examples/.env.example .env
# Edit .env with your preferred settings
uv run analyze ./src
```

## Customizing Configurations

### Creating Your Own Configuration

1. Start with an example that matches your needs:
   ```bash
   cp examples/metricsConfig.strict.json metricsConfig.json
   ```

2. Adjust thresholds based on your codebase:
   - Review initial analysis results
   - Identify metrics that need adjustment
   - Gradually tighten thresholds as code quality improves

3. Validate your configuration:
   - Configuration is automatically validated against `metricsConfig.schema.json`
   - Invalid configurations will produce helpful error messages

### Configuration Strategy by Project Phase

**Initial Assessment** (Week 1):
- Use `metricsConfig.relaxed.json`
- Establish baseline metrics
- Identify major quality issues

**Improvement Phase** (Weeks 2-8):
- Create custom configuration between strict and relaxed
- Set achievable targets
- Track progress over time

**Maintenance Phase** (Ongoing):
- Gradually move toward `metricsConfig.strict.json`
- Lock in quality gains
- Prevent regression

## Metric Explanations

### Complexity Metrics
- **avg_cyclomatic_complexity**: Measures code branching complexity (if/else, loops, etc.)
- **avg_nesting_depth**: How deeply code blocks are nested
- **max_cyclomatic_complexity**: Worst-case complexity in codebase

### Size Metrics
- **avg_method_length**: Average lines per method
- **loc**: Total lines of code
- **sloc**: Source lines (excluding comments/blanks)

### Coupling Metrics
- **avg_cbo**: Coupling Between Objects - how many classes depend on each other
- **max_cbo**: Worst-case coupling in codebase

### Cohesion Metrics
- **avg_lcom**: Lack of Cohesion of Methods - measures how related class methods are

### Maintainability
- **maintainability_index**: Composite score (0-100) indicating overall maintainability
- **comment_density**: Percentage of code that is comments
- **duplication_ratio**: Percentage of duplicated code

### Dead Code
- **dead_methods**: Count of methods that are never called
- **percent_dead_methods**: Percentage of methods that are dead code

## Severity Thresholds

Each metric has three severity levels:

1. **Warning**: Minor concern, should be addressed soon
2. **High**: Significant issue, needs attention
3. **Critical**: Major problem, requires immediate action

Thresholds can be:
- **Single value**: `"warning": 10` - triggers when metric exceeds 10
- **Range**: `"warning": [15, 45]` - triggers when metric is outside 15-45 range

## Metric Weights

Weights (0-10) determine importance in overall quality score:
- **10**: Critical metrics (complexity, maintainability_index, dead_methods)
- **7-9**: Important metrics (coupling, duplication)
- **4-6**: Supporting metrics (API surface, inheritance)
- **1-3**: Informational metrics (Halstead metrics)

## Additional Resources

- Main documentation: `../CLAUDE.md`
- JSON Schema: `../metricsConfig.schema.json`
- Configuration reference: `../code_analysis/config.py`

## Questions?

For detailed information on configuration options, see the **Configuration Guide** section in `CLAUDE.md`.
