"""
Metrics system for Mercator code analysis.

This package provides a modular, extensible system for calculating and
evaluating code quality metrics.

Quick Start:
    >>> from code_analysis.metrics import MetricsPipeline
    >>> pipeline = MetricsPipeline()
    >>> result = pipeline.calculate_file_metrics(code, classes, functions)

Main Components:
    - MetricsPipeline: Orchestrates metric calculation
    - MetricsRegistry: Manages metric extractors
    - MetricExtractor: Protocol for implementing new metrics
    - ConfigLoader: Loads metrics configuration
    - MetricEvaluator: Evaluates metrics against thresholds

For more details, see docs/metrics_architecture.md
"""

from code_analysis.metrics.aggregator import MetricsAggregator
from code_analysis.metrics.config import ConfigLoader, get_config_loader
from code_analysis.metrics.evaluator import MetricEvaluator
from code_analysis.metrics.models import (
    CodebaseMetricsResult,
    FileMetricsResult,
    MetricCalculationError,
    MetricConfig,
    MetricDistribution,
    MetricEvaluation,
    MetricsConfiguration,
)
from code_analysis.metrics.pipeline import MetricsPipeline
from code_analysis.metrics.protocols import MetricAggregator as MetricAggregatorProtocol
from code_analysis.metrics.protocols import MetricExtractor
from code_analysis.metrics.registry import MetricsRegistry

__all__ = [
    # Core components
    "MetricsPipeline",
    "MetricsRegistry",
    "MetricEvaluator",
    "MetricsAggregator",
    "ConfigLoader",
    "get_config_loader",
    # Protocols
    "MetricExtractor",
    "MetricAggregatorProtocol",
    # Models
    "MetricConfig",
    "MetricsConfiguration",
    "MetricEvaluation",
    "FileMetricsResult",
    "CodebaseMetricsResult",
    "MetricDistribution",
    "MetricCalculationError",
]

__version__ = "2.0.0"
