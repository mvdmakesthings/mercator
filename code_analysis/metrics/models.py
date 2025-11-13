"""
Data models for the metrics system.

This module defines Pydantic models for type-safe metric data structures,
including configuration, results, and evaluations.
"""

from typing import Any, Dict, List, Literal, Optional, Union

from pydantic import BaseModel, Field, field_validator


class MetricConfig(BaseModel):
    """
    Configuration for a single metric.

    This defines the acceptable range, type, thresholds, and other
    metadata for a metric.

    Attributes:
        min: Minimum acceptable value
        max: Maximum acceptable value
        type: Metric type (average, total, or percentage)
        severity: Dict mapping severity levels to threshold values
        higher_is_better: Whether higher values indicate better quality
        description: Human-readable description of the metric
    """

    min: float = Field(..., description="Minimum acceptable value")
    max: float = Field(..., description="Maximum acceptable value")
    type: Literal["average", "total", "percentage"] = Field(
        ..., description="Type of metric aggregation"
    )
    severity: Dict[str, Union[float, List[float]]] = Field(
        ..., description="Severity thresholds (warning, high, critical)"
    )
    higher_is_better: bool = Field(
        default=False,
        alias="higherIsBetter",
        description="Whether higher values are better",
    )
    description: str = Field(..., description="Human-readable description")

    model_config = {"populate_by_name": True}

    @field_validator("severity")
    @classmethod
    def validate_severity(cls, v: Dict[str, Any]) -> Dict[str, Any]:
        """Validate that severity dict contains expected keys."""
        expected_keys = {"warning", "high", "critical"}
        if not expected_keys.issubset(v.keys()):
            missing = expected_keys - v.keys()
            raise ValueError(f"Missing severity levels: {missing}")
        return v


class MetricsConfiguration(BaseModel):
    """
    Complete configuration for all metrics.

    This represents the entire metricsConfig.json structure.
    """

    metrics: Dict[str, MetricConfig] = Field(
        default_factory=dict, description="Metric configurations by name"
    )
    weights: Dict[str, float] = Field(
        default_factory=dict, description="Metric weights for scoring"
    )


class MetricEvaluation(BaseModel):
    """
    Result of evaluating a metric against thresholds.

    Contains the calculated value, assigned severity, and contextual information.

    Attributes:
        name: Metric name
        value: Calculated value
        severity: Assigned severity level based on thresholds
        within_bounds: Whether value is within min/max bounds
        message: Optional explanatory message
        threshold_exceeded: Specific threshold that was exceeded, if any
    """

    name: str = Field(..., description="Metric name")
    value: float = Field(..., description="Calculated metric value")
    severity: Literal["normal", "warning", "high", "critical", "unknown"] = Field(
        ..., description="Assigned severity level"
    )
    within_bounds: bool = Field(
        ..., description="Whether value is within configured bounds"
    )
    message: Optional[str] = Field(
        default=None, description="Optional explanatory message"
    )
    threshold_exceeded: Optional[str] = Field(
        default=None, description="Threshold level that was exceeded"
    )


class FileMetricsResult(BaseModel):
    """
    Complete metrics result for a single file.

    Contains all calculated metrics, their evaluations, and any errors
    that occurred during extraction.

    Attributes:
        filepath: Path to the analyzed file
        metrics: Dictionary of metric name -> value
        evaluations: List of threshold evaluations for each metric
        errors: List of error messages from failed extractors
        metadata: Optional additional metadata
    """

    filepath: str = Field(..., description="Path to analyzed file")
    metrics: Dict[str, Any] = Field(
        default_factory=dict, description="Calculated metrics (numeric or dict values)"
    )
    evaluations: List[MetricEvaluation] = Field(
        default_factory=list, description="Metric evaluations"
    )
    errors: List[str] = Field(
        default_factory=list, description="Errors during extraction"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional metadata"
    )


class MetricDistribution(BaseModel):
    """
    Statistical distribution of a metric across files.

    Attributes:
        metric_name: Name of the metric
        min: Minimum value
        max: Maximum value
        mean: Average value
        median: Median value
        p75: 75th percentile
        p90: 90th percentile
        p95: 95th percentile
        std_dev: Standard deviation
    """

    metric_name: str
    min: float
    max: float
    mean: float
    median: float
    p75: float = Field(..., description="75th percentile")
    p90: float = Field(..., description="90th percentile")
    p95: float = Field(..., description="95th percentile")
    std_dev: float = Field(..., description="Standard deviation")


class CodebaseMetricsResult(BaseModel):
    """
    Aggregated metrics for the entire codebase.

    Contains summary statistics, evaluations, and distributions
    for all metrics across all analyzed files.

    Attributes:
        total_files: Number of files analyzed
        metrics: Aggregated metric values
        evaluations: Evaluations of aggregated metrics
        distributions: Statistical distributions for each metric
        errors: List of errors that occurred during aggregation
    """

    total_files: int = Field(..., description="Number of files analyzed")
    metrics: Dict[str, float] = Field(
        default_factory=dict, description="Aggregated metric values"
    )
    evaluations: List[MetricEvaluation] = Field(
        default_factory=list, description="Evaluations of aggregated metrics"
    )
    distributions: Dict[str, MetricDistribution] = Field(
        default_factory=dict, description="Statistical distributions per metric"
    )
    errors: List[str] = Field(
        default_factory=list, description="Aggregation errors"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional metadata"
    )


class MetricCalculationError(Exception):
    """Exception raised when metric calculation fails."""

    def __init__(self, metric_name: str, message: str, original_error: Optional[Exception] = None):
        self.metric_name = metric_name
        self.original_error = original_error
        super().__init__(f"Failed to calculate metric '{metric_name}': {message}")
