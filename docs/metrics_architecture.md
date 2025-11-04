# Metrics System Architecture

## Overview

The Mercator metrics system has been redesigned from a monolithic calculator into a modular, plugin-based architecture that enables extensibility, maintainability, and testability.

## Design Principles

1. **Single Responsibility**: Each component has one clear purpose
2. **Open/Closed**: Open for extension (new metrics), closed for modification (core logic)
3. **Dependency Inversion**: Depend on abstractions (Protocol), not concrete implementations
4. **Type Safety**: Comprehensive type hints enable static analysis with mypy
5. **Testability**: Small, focused components are easy to unit test

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Analysis Entry Point                      │
│                    (analyzers/base.py, core.py)                  │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MetricsPipeline                             │
│  • Orchestrates metric calculation                               │
│  • Manages dependencies between metrics                          │
│  • Provides: calculate_file_metrics(), calculate_codebase_metrics()│
└───────┬───────────────────────┬───────────────────────┬─────────┘
        │                       │                       │
        ▼                       ▼                       ▼
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│ConfigLoader  │       │MetricsRegistry│       │MetricEvaluator│
│              │       │              │       │              │
│• Loads       │       │• Discovers   │       │• Evaluates   │
│  metricsConfig│      │  extractors  │       │  thresholds  │
│• Validates   │       │• Provides    │       │• Assigns     │
│  thresholds  │       │  registry    │       │  severity    │
└──────────────┘       └───────┬──────┘       └──────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  MetricExtractor     │
                    │  (Protocol/Interface)│
                    └──────────┬───────────┘
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
    ┌───────────────┐  ┌───────────────┐  ┌───────────────┐
    │CyclomaticMetric│ │HalsteadMetric │ │    LCOMMetric │
    │               │  │               │  │               │
    │implements     │  │implements     │  │implements     │
    │MetricExtractor│  │MetricExtractor│  │MetricExtractor│
    └───────────────┘  └───────────────┘  └───────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  MetricsAggregator   │
                    │  • File → Codebase   │
                    │  • Consolidation     │
                    └──────────────────────┘
```

## Core Components

### 1. MetricExtractor Protocol

**File**: `code_analysis/metrics/protocols.py`

Defines the interface that all metric extractors must implement.

```python
from typing import Protocol, Dict, Any, Optional
from code_analysis.models import ClassInfo, FunctionInfo

class MetricExtractor(Protocol):
    """Protocol defining the interface for metric extractors."""

    name: str  # Unique metric identifier
    depends_on: list[str]  # List of metric names this depends on

    def extract(
        self,
        code: str,
        classes: list[ClassInfo],
        functions: list[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Extract metrics from code.

        Args:
            code: Source code string
            classes: Extracted class information
            functions: Extracted function information
            ast_root: Optional AST root node
            context: Optional context with pre-calculated metrics

        Returns:
            Dictionary of metric name -> value
        """
        ...
```

### 2. MetricsRegistry

**File**: `code_analysis/metrics/registry.py`

Central registry for discovering and accessing metric extractors.

**Responsibilities:**
- Register metric extractors (manual or auto-discovery)
- Provide access to registered metrics
- Validate metric dependencies
- Resolve calculation order based on dependencies

**Key Methods:**
```python
class MetricsRegistry:
    @classmethod
    def register(cls, extractor: MetricExtractor) -> None:
        """Register a metric extractor."""

    @classmethod
    def get(cls, name: str) -> Optional[MetricExtractor]:
        """Get a metric extractor by name."""

    @classmethod
    def get_all(cls) -> List[MetricExtractor]:
        """Get all registered extractors."""

    @classmethod
    def resolve_order(cls, metrics: List[str]) -> List[str]:
        """Resolve calculation order based on dependencies."""
```

### 3. ConfigLoader

**File**: `code_analysis/metrics/config.py`

Centralized configuration management for the metrics system.

**Responsibilities:**
- Load and parse `metricsConfig.json`
- Validate configuration structure
- Provide typed access to metric configs
- Cache configuration to avoid repeated I/O

**Configuration Structure:**
```json
{
  "metrics": {
    "metric_name": {
      "min": 0,
      "max": 100,
      "type": "average|total|percentage",
      "severity": {
        "warning": 10,
        "high": 20,
        "critical": 50
      },
      "higherIsBetter": false,
      "description": "Human-readable description"
    }
  },
  "weights": {
    "metric_name": 10
  }
}
```

### 4. MetricEvaluator

**File**: `code_analysis/metrics/evaluator.py`

Evaluates calculated metrics against configured thresholds.

**Responsibilities:**
- Compare metric values to thresholds
- Assign severity levels (normal, warning, high, critical)
- Handle special cases (range-based severity, higherIsBetter)
- Return evaluation results

**Key Methods:**
```python
class MetricEvaluator:
    def evaluate(
        self,
        metric_name: str,
        value: float,
        config: MetricConfig
    ) -> MetricEvaluation:
        """Evaluate a metric value.

        Returns:
            MetricEvaluation with severity, within_bounds, etc.
        """
```

### 5. MetricsPipeline

**File**: `code_analysis/metrics/pipeline.py`

Main orchestrator that coordinates the metrics calculation process.

**Responsibilities:**
- Accept analysis inputs (code, AST, classes, functions)
- Resolve metric calculation order
- Execute extractors in correct sequence
- Manage context passing between dependent metrics
- Coordinate evaluation of results
- Handle errors gracefully

**Key Methods:**
```python
class MetricsPipeline:
    def calculate_file_metrics(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None
    ) -> FileMetricsResult:
        """Calculate all metrics for a single file."""

    def calculate_codebase_metrics(
        self,
        file_metrics: List[Dict[str, Any]]
    ) -> CodebaseMetricsResult:
        """Aggregate file-level metrics to codebase-level."""
```

### 6. MetricsAggregator

**File**: `code_analysis/metrics/aggregator.py`

Consolidates file-level metrics into codebase-level aggregated metrics.

**Responsibilities:**
- Sum, average, max, min calculations
- Handle different metric types appropriately
- Compute percentiles and distributions
- Generate summary statistics

**Aggregation Strategies:**
- **Total**: Sum across all files (e.g., loc, sloc)
- **Average**: Mean across files (e.g., avg_cyclomatic_complexity)
- **Max**: Maximum value (e.g., max_method_length)
- **Min**: Minimum value (e.g., min_method_length)
- **Weighted Average**: Average weighted by metric importance

### 7. Data Models

**File**: `code_analysis/metrics/models.py`

Pydantic models for type-safe metric data structures.

**Models:**
```python
class MetricConfig(BaseModel):
    """Configuration for a single metric."""
    min: float
    max: float
    type: Literal["average", "total", "percentage"]
    severity: Dict[str, Union[float, List[float]]]
    higher_is_better: bool = False
    description: str

class MetricEvaluation(BaseModel):
    """Result of evaluating a metric."""
    name: str
    value: float
    severity: Literal["normal", "warning", "high", "critical"]
    within_bounds: bool
    message: Optional[str] = None

class FileMetricsResult(BaseModel):
    """Complete metrics for a single file."""
    filepath: str
    metrics: Dict[str, float]
    evaluations: List[MetricEvaluation]
    errors: List[str] = []

class CodebaseMetricsResult(BaseModel):
    """Aggregated metrics for entire codebase."""
    total_files: int
    metrics: Dict[str, float]
    evaluations: List[MetricEvaluation]
    distribution: Dict[str, Dict[str, float]]  # metric -> {p50, p75, p95}
```

## Metric Calculation Flow

### File-Level Metrics

```
1. Analyzer calls pipeline.calculate_file_metrics(code, classes, functions, ast)
2. Pipeline loads configuration via ConfigLoader
3. Pipeline gets all registered extractors from MetricsRegistry
4. Pipeline resolves dependency order
5. For each extractor in order:
   a. Execute extractor with code, classes, functions, ast, and context
   b. Add results to context for dependent metrics
6. MetricEvaluator evaluates each calculated metric
7. Return FileMetricsResult with metrics and evaluations
```

### Codebase-Level Metrics

```
1. Core calls pipeline.calculate_codebase_metrics(file_metrics_list)
2. MetricsAggregator processes file metrics:
   a. Group by metric name
   b. Apply aggregation strategy (sum/avg/max/min)
   c. Calculate distributions
3. MetricEvaluator evaluates aggregated metrics
4. Return CodebaseMetricsResult with aggregated data
```

## Metric Dependencies

Some metrics depend on others. The system automatically resolves these:

```
halstead_difficulty ← depends on ← halstead_vocabulary, halstead_length
maintainability_index ← depends on ← cyclomatic_complexity, halstead_volume, loc
avg_cyclomatic_complexity ← depends on ← cyclomatic_complexity_per_method
```

The registry's `resolve_order()` method performs topological sorting to ensure metrics are calculated in the correct sequence.

## Extending the System

### Adding a New Metric

1. **Create Extractor Class**
```python
# code_analysis/metrics/extractors/my_metric.py
from typing import Dict, Any, List
from code_analysis.models import ClassInfo, FunctionInfo

class MyMetricExtractor:
    name = "my_metric"
    depends_on = ["loc"]  # List dependencies

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Any = None,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        loc = context.get("loc", 0) if context else 0
        # Calculate your metric
        value = some_calculation(code, loc)
        return {"my_metric": value}
```

2. **Register Extractor**
```python
# code_analysis/metrics/registry.py
from code_analysis.metrics.extractors.my_metric import MyMetricExtractor

MetricsRegistry.register(MyMetricExtractor())
```

3. **Add Configuration**
```json
// metricsConfig.json
{
  "metrics": {
    "my_metric": {
      "min": 0,
      "max": 100,
      "type": "total",
      "severity": {
        "warning": 50,
        "high": 75,
        "critical": 90
      },
      "description": "Description of my metric"
    }
  }
}
```

4. **Write Tests**
```python
# tests/metrics/test_my_metric.py
def test_my_metric_calculation():
    extractor = MyMetricExtractor()
    result = extractor.extract(sample_code, [], [], None, {"loc": 100})
    assert "my_metric" in result
    assert result["my_metric"] > 0
```

## Migration from Old System

### Import Changes

**Old:**
```python
from code_analysis.extractors.metrics_extractors.metrics_calculator import calculate_metrics
```

**New:**
```python
from code_analysis.metrics import MetricsPipeline

pipeline = MetricsPipeline()
result = pipeline.calculate_file_metrics(code, classes, functions, ast)
```

### API Changes

**Old:**
```python
metrics = calculate_metrics(code, ast, language, classes, functions)
# Returns flat dict
```

**New:**
```python
result = pipeline.calculate_file_metrics(code, classes, functions, ast)
# Returns FileMetricsResult with:
# - result.metrics: Dict[str, float]
# - result.evaluations: List[MetricEvaluation]
# - result.errors: List[str]
```

## Benefits of New Architecture

1. **Maintainability**: Each component has a single, clear responsibility
2. **Extensibility**: Add new metrics without modifying core code
3. **Testability**: Small, focused units are easy to test
4. **Type Safety**: Comprehensive type hints catch errors at development time
5. **Performance**: Dependencies enable calculation optimization
6. **Consistency**: Standardized interface for all metrics
7. **Documentation**: Self-documenting through types and protocols

## Performance Considerations

1. **Lazy Evaluation**: Metrics only calculated if requested
2. **Dependency Caching**: Context passed between extractors avoids recalculation
3. **AST Reuse**: Single AST parse shared across all metrics
4. **Parallel Aggregation**: File-level metrics can be aggregated in parallel

## Error Handling

The system handles errors gracefully:

1. **Extractor Failures**: Caught and logged, don't stop other metrics
2. **Configuration Errors**: Validated at load time with clear messages
3. **Dependency Errors**: Detected during registration
4. **Type Errors**: Caught by mypy before runtime

## Future Enhancements

1. **Metric Plugins**: Load extractors from external packages
2. **Caching**: Cache expensive calculations across runs
3. **Streaming**: Process large files in chunks
4. **Visualization**: Generate charts and graphs from metrics
5. **ML Integration**: Predict code quality based on metrics
6. **Custom Aggregations**: User-defined aggregation strategies
