"""
Metric Context and Explanations for LLM-Optimized Reports.

Provides human and LLM-readable explanations for code quality metrics,
including what they measure, why they matter, and how to interpret them.
"""

from typing import Any, Dict, cast

METRIC_EXPLANATIONS = {
    "avg_cyclomatic_complexity": {
        "name": "Avg Cyclomatic Complexity",
        "measures": "Average number of independent paths through code (decision points like if/for/while)",
        "why_matters": "Higher complexity makes code harder to test, understand, and maintain",
        "good_range": "< 5",
        "acceptable_range": "5-10",
        "needs_attention": "> 10",
        "interpretation": {
            "low": "Simple, easy-to-test methods. Excellent maintainability.",
            "medium": "Moderate complexity. Consider refactoring methods above 10.",
            "high": "Complex methods. Break down into smaller functions."
        },
        "actions": {
            "good": "Keep it up! Maintain simple, focused functions.",
            "warning": "Refactor complex methods. Extract helper functions.",
            "critical": "Urgent: Break down overly complex methods immediately."
        }
    },
    "avg_method_length": {
        "name": "Avg Method Length",
        "measures": "Average lines of code per method/function",
        "why_matters": "Long methods are harder to understand, test, and maintain",
        "good_range": "≤ 20 lines",
        "acceptable_range": "21-50 lines",
        "needs_attention": "> 50 lines",
        "interpretation": {
            "low": "Concise, focused methods. Easy to understand at a glance.",
            "medium": "Reasonable length. Some methods could be simplified.",
            "high": "Long methods detected. Extract smaller helper functions."
        },
        "actions": {
            "good": "Excellent! Keep methods short and focused.",
            "warning": "Break down longer methods into smaller functions.",
            "critical": "Urgent: Refactor very long methods (>100 lines)."
        }
    },
    "comment_density": {
        "name": "Comment Density",
        "measures": "Percentage of lines that are comments",
        "why_matters": "Balances documentation needs with code readability",
        "good_range": "20-40%",
        "acceptable_range": "15-45%",
        "needs_attention": "< 15% or > 45%",
        "interpretation": {
            "low": "Under-documented. Add docstrings and explanatory comments.",
            "medium": "Healthy documentation level. Good balance of code and comments.",
            "high": "Over-commented. May indicate unclear code or outdated comments."
        },
        "actions": {
            "good": "Good documentation balance. Keep it up!",
            "warning_low": "Add documentation for public APIs and complex logic.",
            "warning_high": "Remove redundant comments. Let code be self-documenting.",
            "critical": "Review documentation strategy."
        }
    },
    "maintainability_index": {
        "name": "Maintainability Index",
        "measures": "Composite metric combining complexity, length, and volume (0-100 scale)",
        "why_matters": "Overall estimate of how easy code is to maintain",
        "good_range": "≥ 35",
        "acceptable_range": "25-35",
        "needs_attention": "< 25",
        "interpretation": {
            "low": "Low maintainability. Significant refactoring needed.",
            "medium": "Acceptable for modern Python with type hints. This is normal.",
            "high": "Excellent maintainability. Easy to modify and extend."
        },
        "actions": {
            "good": "Excellent! Code is easy to maintain.",
            "warning": "Monitor trends. 25-35 is normal for modern Python with type hints.",
            "critical": "Focus on reducing complexity and improving documentation."
        },
        "note": "Modern Python with type hints naturally scores lower than the 1992 formula expects. "
                "Values of 25-35 are healthy for well-typed Python code. Focus on trends, not absolute values."
    },
    "avg_nesting_depth": {
        "name": "Avg Nesting Depth",
        "measures": "Average level of nested blocks (if/for/while inside each other)",
        "why_matters": "Deep nesting makes code harder to follow and increases cognitive load",
        "good_range": "≤ 3",
        "acceptable_range": "3-4",
        "needs_attention": "> 4",
        "interpretation": {
            "low": "Flat, readable code structure. Easy to follow logic.",
            "medium": "Moderate nesting. Some complex control flow.",
            "high": "Deep nesting detected. Flatten structure with early returns."
        },
        "actions": {
            "good": "Excellent flat structure! Keep it up.",
            "warning": "Consider using early returns or extracting nested logic.",
            "critical": "Refactor deeply nested code immediately."
        }
    },
    "total_lines": {
        "name": "Total Lines",
        "measures": "Total lines including code, comments, and blank lines",
        "why_matters": "Indicates codebase size and maintenance burden",
        "interpretation": {
            "small": "< 10K lines: Small codebase, easy to maintain",
            "medium": "10K-50K lines: Medium codebase, needs good organization",
            "large": "50K-200K lines: Large codebase, requires strong architecture",
            "very_large": "> 200K lines: Very large codebase, consider modularization"
        }
    },
    "code_lines": {
        "name": "Code Lines",
        "measures": "Lines of actual code (excluding comments and blank lines)",
        "why_matters": "More accurate measure of codebase size than total lines",
        "interpretation": {
            "small": "< 5K lines: Small, focused codebase",
            "medium": "5K-30K lines: Medium-sized project",
            "large": "30K-100K lines: Large project",
            "very_large": "> 100K lines: Very large project"
        }
    },
    "comment_lines": {
        "name": "Comment Lines",
        "measures": "Lines containing comments or documentation",
        "why_matters": "Indicates documentation coverage",
        "interpretation": {
            "low": "< 15% of total: Under-documented",
            "good": "20-40% of total: Well-documented",
            "high": "> 45% of total: Possibly over-commented"
        }
    }
}

def get_metric_explanation(metric_name: str) -> Dict[str, Any]:
    """
    Get the explanation for a given metric.

    Args:
        metric_name: Name of the metric (e.g., 'avg_cyclomatic_complexity')

    Returns:
        Dictionary containing metric explanation details
    """
    return METRIC_EXPLANATIONS.get(metric_name, {
        "name": metric_name,
        "measures": "Unknown metric",
        "why_matters": "No explanation available"
    })

def get_metric_status_emoji(metric_name: str, value: float, thresholds: Dict[str, float]) -> str:
    """
    Get emoji status indicator for a metric value.

    Args:
        metric_name: Name of the metric
        value: Current value
        thresholds: Dictionary with 'min' and 'max' thresholds

    Returns:
        Emoji string: ✅ (good), ⚠️ (warning), or ❌ (critical)
    """
    METRIC_EXPLANATIONS.get(metric_name, {})

    # Special handling for comment_density (range-based)
    if metric_name == "comment_density":
        if 20 <= value <= 40:
            return "✅"
        elif 15 <= value <= 45:
            return "⚠️"
        else:
            return "❌"

    # Special handling for maintainability_index (higher is better)
    if metric_name == "maintainability_index":
        if value >= 35:
            return "✅"
        elif value >= 25:
            return "⚠️"
        else:
            return "❌"

    # Special handling for avg_nesting_depth
    if metric_name == "avg_nesting_depth":
        if value <= 3:
            return "✅"
        elif value <= 4:
            return "⚠️"
        else:
            return "❌"

    # Default: lower is better
    good_threshold = thresholds.get('min', 0)
    warning_threshold = thresholds.get('max', float('inf'))

    if value <= good_threshold:
        return "✅"
    elif value <= warning_threshold:
        return "⚠️"
    else:
        return "❌"

def get_metric_interpretation(metric_name: str, value: float) -> str:
    """
    Get interpretation text for a metric value.

    Args:
        metric_name: Name of the metric
        value: Current value

    Returns:
        Human-readable interpretation string
    """
    explanation = METRIC_EXPLANATIONS.get(metric_name, {})
    interpretations: dict[str, str] = cast(dict[str, str], explanation.get("interpretation", {}))

    # Metric-specific logic
    if metric_name == "avg_cyclomatic_complexity":
        if value <= 5:
            return interpretations.get("low", "")
        elif value <= 10:
            return interpretations.get("medium", "")
        else:
            return interpretations.get("high", "")

    elif metric_name == "avg_method_length":
        if value <= 20:
            return interpretations.get("low", "")
        elif value <= 50:
            return interpretations.get("medium", "")
        else:
            return interpretations.get("high", "")

    elif metric_name == "comment_density":
        if value < 15 or value > 45:
            return interpretations.get("low" if value < 15 else "high", "")
        else:
            return interpretations.get("medium", "")

    elif metric_name == "maintainability_index":
        if value < 25:
            return interpretations.get("low", "")
        elif value < 35:
            return interpretations.get("medium", "")
        else:
            return interpretations.get("high", "")

    elif metric_name == "avg_nesting_depth":
        if value <= 3:
            return interpretations.get("low", "")
        elif value <= 4:
            return interpretations.get("medium", "")
        else:
            return interpretations.get("high", "")

    return ""

def get_metric_action(metric_name: str, value: float) -> str:
    """
    Get recommended action for a metric value.

    Args:
        metric_name: Name of the metric
        value: Current value

    Returns:
        Recommended action string
    """
    explanation = METRIC_EXPLANATIONS.get(metric_name, {})
    actions: dict[str, str] = cast(dict[str, str], explanation.get("actions", {}))

    # Metric-specific logic
    if metric_name == "avg_cyclomatic_complexity":
        if value <= 5:
            return actions.get("good", "")
        elif value <= 10:
            return actions.get("warning", "")
        else:
            return actions.get("critical", "")

    elif metric_name == "avg_method_length":
        if value <= 20:
            return actions.get("good", "")
        elif value <= 50:
            return actions.get("warning", "")
        else:
            return actions.get("critical", "")

    elif metric_name == "comment_density":
        if 20 <= value <= 40:
            return actions.get("good", "")
        elif value < 15:
            return actions.get("warning_low", actions.get("warning", ""))
        elif value > 45:
            return actions.get("warning_high", actions.get("warning", ""))
        else:
            return actions.get("critical", "")

    elif metric_name == "maintainability_index":
        if value >= 35:
            return actions.get("good", "")
        elif value >= 25:
            return actions.get("warning", "")
        else:
            return actions.get("critical", "")

    elif metric_name == "avg_nesting_depth":
        if value <= 3:
            return actions.get("good", "")
        elif value <= 4:
            return actions.get("warning", "")
        else:
            return actions.get("critical", "")

    return ""
