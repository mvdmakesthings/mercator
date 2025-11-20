"""
LLM-Optimized Report Template Generator for Mercator Self-Analysis.

Generates token-efficient, semantically-structured analysis reports optimized
for consumption by LLMs like Claude Code.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from code_analysis.metrics.metric_explanations import get_metric_interpretation

# Metric categories for organized display
METRIC_CATEGORIES = {
    "Complexity Metrics": [
        "avg_cyclomatic_complexity", "max_cyclomatic_complexity",
        "avg_cognitive_complexity", "max_cognitive_complexity", "high_cognitive_functions_count",
        "avg_nesting_depth", "max_nesting_depth",
        "cyclomatic_complexity_per_class"
    ],
    "Size Metrics": [
        "total_lines", "sloc", "blank_lines", "comment_lines",
        "avg_method_length", "max_method_length", "min_method_length",
        "method_length_per_class"
    ],
    "Documentation Metrics": [
        "documentation_coverage", "documentation_completeness",
        "undocumented_public_items", "documented_items", "undocumented_items", "total_items"
    ],
    "Type Safety Metrics": [
        "type_coverage_overall", "type_coverage_params", "type_coverage_returns",
        "any_type_usage"
    ],
    "Maintainability Metrics": [
        "comment_density"
    ],
    "Design Metrics": [
        "avg_cbo", "max_cbo", "avg_fan_in", "max_fan_in", "avg_fan_out", "max_fan_out",
        "avg_lcom", "max_lcom",
        "max_inheritance_depth", "avg_children", "max_children",
        "api_surface_area_per_class", "total_api_surface_area",
        "avg_rfc", "max_rfc", "loc"
    ],
    "Halstead Complexity": [
        "halstead_vocabulary", "halstead_length", "halstead_volume",
        "halstead_difficulty", "halstead_effort"
    ],
    "Quality Metrics": [
        "dead_methods", "percent_dead_methods",
        "duplication_ratio", "duplicated_lines",
        "identifier_quality_score", "short_identifier_count", "long_identifier_count", "total_identifiers_analyzed",
        "todo_comment_ratio", "commented_code_lines"
    ],
    "Modern Language Patterns": [
        "async_functions", "dataclass_usage", "pattern_matching", "walrus_operator",
        "context_managers", "list_comprehensions", "dict_comprehensions", "set_comprehensions", "generator_expressions", "total_comprehensions",
        "arrow_function_usage", "const_let_ratio", "async_await_usage",
        "destructuring_usage", "optional_chaining", "spread_operator", "fstring_usage_percent",
        "string_interpolation", "safe_navigation", "symbol_to_proc", "frozen_strings", "keyword_args", "endless_methods",
        "modern_pattern_diversity", "modern_vs_legacy_ratio", "modernization_score"
    ],
    "Dependency Health": [
        "total_dependencies", "outdated_dependencies", "vulnerable_dependencies",
        "critical_vulnerabilities", "high_vulnerabilities", "medium_vulnerabilities", "low_vulnerabilities",
        "dependency_health_score",
        "python_dependencies", "javascript_dependencies", "ruby_dependencies"
    ],
    "Security & Secrets": [
        "total_secrets_found", "critical_secrets", "high_confidence_secrets",
        "avg_secret_entropy", "high_entropy_secrets",
        "total_security_findings", "critical_findings", "high_severity_findings",
        "medium_severity_findings", "low_severity_findings", "high_confidence_findings",
        "security_score"
    ],
    "Test Quality": [
        "test_count", "avg_assertions_per_test",
        "tests_without_assertions", "tests_with_excessive_assertions"
    ],
    "Technical Debt (SQALE)": [
        "sqale_debt_minutes", "sqale_debt_ratio"
    ],
    "Behavioral/Git Metrics": [
        "file_churn_6months", "contributor_count", "file_age_days", "commits_last_30days",
        "hotspot_score", "temporal_coupling_pairs"
    ]
}


def load_metrics_config(config_path: str = "metricsConfig.json") -> Dict[str, Any]:
    """
    Load metrics configuration from metricsConfig.json.

    Args:
        config_path: Path to metrics config file

    Returns:
        Dictionary containing metrics configuration
    """
    try:
        if not os.path.exists(config_path):
            return {}
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def extract_code_smells_from_results(results: List[Any]) -> List[Dict[str, Any]]:
    """
    Extract code smells from analysis results in format expected by LLM report generator.

    Args:
        results: List of FileAnalysisResult objects (or dictionaries)

    Returns:
        List of code smell dictionaries with file, type, and description
    """
    smells = []

    for result in results:
        # Handle both Pydantic models and dictionaries
        if hasattr(result, 'filepath'):
            file_path = result.filepath
            code_smells = result.code_smells
        else:
            file_path = result.get('filepath', result.get('file_path', 'unknown'))
            code_smells = result.get('code_smells', [])

        for smell in code_smells:
            # Code smells can be either strings or dicts
            if isinstance(smell, str):
                smells.append({
                    'file': file_path,
                    'type': 'code_smell',
                    'description': smell
                })
            elif isinstance(smell, dict):
                smells.append({
                    'file': file_path,
                    'type': smell.get('type', 'code_smell'),
                    'description': smell.get('description', smell.get('type', 'Unknown'))
                })

    return smells


def format_metric_value(metric_name: str, value: float, metric_config: Dict[str, Any]) -> str:
    """
    Format metric value for display based on metric type.

    Args:
        metric_name: Name of the metric
        value: Metric value
        metric_config: Metric configuration from metricsConfig.json

    Returns:
        Formatted string
    """
    metric_type = metric_config.get('type', 'total')

    if metric_type == 'percentage':
        return f"{value:.1f}%"
    elif metric_type == 'average':
        return f"{value:.2f}"
    else:  # total
        if value >= 1000:
            return f"{value:,.0f}"
        elif value == int(value):
            return f"{int(value)}"
        else:
            return f"{value:.1f}"


def get_metric_threshold_display(metric_config: Dict[str, Any]) -> str:
    """
    Get human-readable threshold display string showing ideal target.

    Args:
        metric_config: Metric configuration from metricsConfig.json

    Returns:
        Threshold display string (ideal target only, not all severity levels)
    """
    metric_type = metric_config.get('type', '')
    min_val = metric_config.get('min')
    max_val = metric_config.get('max')
    higherIsBetter = metric_config.get('higherIsBetter', False)

    # For percentage metrics
    if metric_type == 'percentage':
        if min_val is not None and max_val is not None:
            return f"{min_val}-{max_val}%"
        elif higherIsBetter and min_val is not None:
            return f"≥{min_val}%"
        elif not higherIsBetter and max_val is not None:
            return f"≤{max_val}%"
        elif min_val is not None:
            return f"≥{min_val}%"
        elif max_val is not None:
            return f"≤{max_val}%"

    # For higher-is-better metrics (show minimum ideal)
    elif higherIsBetter:
        if min_val is not None:
            return f"≥{min_val}"

    # For lower-is-better metrics (show maximum ideal)
    else:
        if max_val is not None:
            return f"≤{max_val}"

    # Fallback
    return "N/A"


def get_generic_status_emoji(metric_name: str, value: float, metric_config: Dict[str, Any]) -> str:
    """
    Get status emoji based on metric value and thresholds from config.

    Args:
        metric_name: Name of the metric
        value: Current value
        metric_config: Metric configuration from metricsConfig.json

    Returns:
        Emoji string: ✅ (good), ⚠️ (warning), or ❌ (critical)
    """
    severity = metric_config.get('severity', {})
    higherIsBetter = metric_config.get('higherIsBetter', False)
    min_ideal = metric_config.get('min')
    max_ideal = metric_config.get('max')

    # Get thresholds (these represent severity LEVELS, not ideal ranges)
    critical_threshold = severity.get('critical')
    high_threshold = severity.get('high')
    warning_threshold = severity.get('warning')

    # Handle range-based thresholds (e.g., comment_density with [min, max] format)
    if isinstance(warning_threshold, list):
        # Range format [min, max] - value should be WITHIN range for good status
        # Thresholds represent acceptable ranges, not severity levels

        # Check ideal range (min_ideal to max_ideal)
        if min_ideal is not None and max_ideal is not None:
            if min_ideal <= value <= max_ideal:
                return "✅"

        # Check warning range
        if len(warning_threshold) == 2:
            warning_min, warning_max = warning_threshold
            if warning_min <= value <= warning_max:
                return "⚠️" if not (min_ideal <= value <= max_ideal if min_ideal and max_ideal else False) else "✅"

        # Check high range
        if isinstance(high_threshold, list) and len(high_threshold) == 2:
            high_min, high_max = high_threshold
            if high_min <= value <= high_max:
                return "❌"

        # Check critical range
        if isinstance(critical_threshold, list) and len(critical_threshold) == 2:
            critical_min, critical_max = critical_threshold
            if critical_min <= value <= critical_max:
                return "❌"

        # Outside all ranges
        return "❌"

    # Handle higher-is-better metrics (e.g., type_coverage, security_score, documentation_coverage)
    # Thresholds are minimums: below threshold = worse
    if higherIsBetter:
        # Ideal: value >= min_ideal
        if min_ideal is not None and value >= min_ideal:
            return "✅"

        # Critical: value < critical_threshold (worst)
        if critical_threshold is not None and value < critical_threshold:
            return "❌"

        # High severity: value < high_threshold
        if high_threshold is not None and value < high_threshold:
            return "❌"

        # Warning: value < warning_threshold
        if warning_threshold is not None and value < warning_threshold:
            return "⚠️"

        # Between warning and ideal
        if min_ideal is not None and warning_threshold is not None:
            if warning_threshold <= value < min_ideal:
                return "⚠️"

        # Default: if above warning threshold or no thresholds defined
        return "✅"

    else:
        # Lower-is-better metrics (e.g., complexity, duplication, dead_methods)
        # Thresholds are maximums: above threshold = worse

        # Ideal: value <= max_ideal
        if max_ideal is not None and value <= max_ideal:
            return "✅"

        # Critical: value >= critical_threshold (worst)
        if critical_threshold is not None and value >= critical_threshold:
            return "❌"

        # High severity: value >= high_threshold
        if high_threshold is not None and value >= high_threshold:
            return "❌"

        # Warning: value >= warning_threshold
        if warning_threshold is not None and value >= warning_threshold:
            return "⚠️"

        # Between ideal and warning
        if max_ideal is not None and warning_threshold is not None:
            if max_ideal < value < warning_threshold:
                return "⚠️"

        # Default: if below warning threshold or no thresholds defined
        return "✅"


def get_metric_interpretation_generic(metric_name: str, value: float, metric_config: Dict[str, Any]) -> str:
    """
    Get interpretation for metric based on value and config.

    Args:
        metric_name: Name of the metric
        value: Current value
        metric_config: Metric configuration

    Returns:
        Interpretation string
    """
    # Try to get custom interpretation first
    custom_interpretation = get_metric_interpretation(metric_name, value)
    if custom_interpretation:
        return custom_interpretation

    # Fallback to generic interpretation based on description
    description = metric_config.get('description', '')
    if description:
        # Truncate if too long
        if len(description) > 80:
            return description[:77] + "..."
        return description

    return ""


def calculate_health_score(summary: Dict[str, Any]) -> int:
    """
    Calculate overall codebase health score (0-100).

    Weights:
    - Complexity: 40%
    - Maintainability: 25%
    - Code Smells: 20%
    - Documentation: 15%

    Args:
        summary: Analysis summary dictionary

    Returns:
        Health score from 0-100
    """
    scores = {}

    # Complexity score (40% weight) - lower is better
    avg_complexity = summary.get('avg_cyclomatic_complexity', 0)
    if avg_complexity <= 5:
        scores['complexity'] = 100
    elif avg_complexity <= 10:
        scores['complexity'] = 80
    elif avg_complexity <= 15:
        scores['complexity'] = 60
    else:
        scores['complexity'] = max(0, 40 - (avg_complexity - 15) * 5)

    # Code smell score (20% weight) - fewer is better
    total_files = summary.get('total_files', 1)
    files_with_smells = summary.get('files_with_code_smells', 0)
    smell_ratio = files_with_smells / total_files if total_files > 0 else 0

    if smell_ratio <= 0.1:  # < 10% files with smells
        scores['smells'] = 100
    elif smell_ratio <= 0.3:  # < 30% files with smells
        scores['smells'] = 75
    elif smell_ratio <= 0.5:  # < 50% files with smells
        scores['smells'] = 50
    else:
        scores['smells'] = max(0, 100 - smell_ratio * 100)

    # Documentation score (15% weight)
    comment_density = summary.get('comment_density', 0)
    if 20 <= comment_density <= 40:
        scores['documentation'] = 100
    elif 15 <= comment_density <= 45:
        scores['documentation'] = 75
    else:
        # Too low or too high
        deviation = min(abs(comment_density - 20), abs(comment_density - 40))
        scores['documentation'] = max(0, 75 - deviation * 3)

    # Calculate weighted average (redistributed after removing maintainability index)
    health_score = (
        scores.get('complexity', 0) * 0.50 +
        scores.get('smells', 0) * 0.30 +
        scores.get('documentation', 0) * 0.20
    )

    return int(health_score)


def assign_quality_grade(health_score: int) -> Tuple[str, str, str]:
    """
    Assign letter grade and emoji based on health score.

    Args:
        health_score: Score from 0-100

    Returns:
        Tuple of (grade, emoji, description)
    """
    if health_score >= 90:
        return "A", "✅", "Excellent"
    elif health_score >= 80:
        return "B", "✅", "Good"
    elif health_score >= 70:
        return "C", "⚠️", "Acceptable"
    elif health_score >= 60:
        return "D", "⚠️", "Needs Improvement"
    else:
        return "F", "❌", "Critical Issues"


def classify_issue_severity(smell: Dict[str, Any]) -> str:
    """
    Classify code smell severity.

    Args:
        smell: Code smell dictionary with 'type' and 'description'

    Returns:
        Severity level: 'critical', 'warning', or 'info'
    """
    smell_type = smell.get('type', '').lower()
    description = smell.get('description', '').lower()

    # Critical issues (security, correctness)
    critical_patterns = [
        'eval(',
        'exec(',
        'security',
        'sql injection',
        'code injection',
        'dead code in core',
        'unreachable code',
        'security risk'
    ]

    # Warning issues (maintainability, complexity)
    warning_patterns = [
        'long method',
        'long line',
        'complex method',
        'high complexity',
        'global statement',
        'god class',
        'too many',
        'catching generic exception',
        'broad exception'
    ]

    # Check for critical patterns
    for pattern in critical_patterns:
        if pattern in description or pattern in smell_type:
            return 'critical'

    # Check for warning patterns
    for pattern in warning_patterns:
        if pattern in description or pattern in smell_type:
            return 'warning'

    # Default to info
    return 'info'


def extract_top_issues(smells: List[Dict[str, Any]], limit: int = 5) -> Dict[str, List[Dict[str, Any]]]:
    """
    Extract top issues grouped by severity.

    Args:
        smells: List of code smell dictionaries
        limit: Maximum issues per severity level

    Returns:
        Dictionary with 'critical', 'warning', 'info' keys
    """
    classified = {'critical': [], 'warning': [], 'info': []}

    for smell in smells:
        severity = classify_issue_severity(smell)
        classified[severity].append(smell)

    # Limit each category
    return {
        'critical': classified['critical'][:limit],
        'warning': classified['warning'][:limit],
        'info': classified['info'][:limit]
    }


def get_code_example(file_path: str, line: int, context_lines: int = 3) -> Optional[str]:
    """
    Extract code example from file.

    Args:
        file_path: Path to source file
        line: Line number (1-indexed)
        context_lines: Number of lines before/after to include

    Returns:
        Formatted code snippet or None if file not found
    """
    try:
        if not os.path.exists(file_path):
            return None

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        if line < 1 or line > len(lines):
            return None

        # Get context (convert to 0-indexed)
        start = max(0, line - 1 - context_lines)
        end = min(len(lines), line + context_lines)

        snippet_lines = []
        for i in range(start, end):
            line_num = i + 1
            marker = " ← " if line_num == line else "   "
            snippet_lines.append(f"{line_num}: {lines[i].rstrip()}{marker}")

        return "\n".join(snippet_lines)
    except Exception:
        return None


def format_file_location(file_path: str) -> str:
    """
    Format file path to be more readable (relative to project root).

    Args:
        file_path: Absolute file path

    Returns:
        Formatted relative path
    """
    try:
        # Try to make it relative to 'mercator' directory
        if '/mercator/' in file_path:
            parts = file_path.split('/mercator/')
            if len(parts) > 1:
                return parts[1]
        return file_path
    except Exception:
        return file_path


def generate_recommendations(summary: Dict[str, Any], smells: List[Dict[str, Any]], health_score: int) -> Dict[str, List[str]]:
    """
    Generate actionable recommendations based on analysis.

    Args:
        summary: Analysis summary dictionary
        smells: List of code smells
        health_score: Overall health score

    Returns:
        Dictionary with 'immediate', 'short_term', 'long_term' recommendations
    """
    recommendations = {
        'immediate': [],
        'short_term': [],
        'long_term': []
    }

    # Classify smells by severity
    classified = extract_top_issues(smells, limit=100)  # Get all

    # Immediate actions (critical issues)
    for smell in classified['critical'][:3]:  # Top 3 critical
        desc = smell.get('description', '')
        file_path = smell.get('file', '')

        if 'eval' in desc.lower() or 'exec' in desc.lower():
            recommendations['immediate'].append(
                f"**Security Fix:** Replace eval/exec with safe alternatives in `{format_file_location(file_path)}`"
            )
        elif 'security' in desc.lower():
            recommendations['immediate'].append(
                f"**Security Issue:** Address {desc} in `{format_file_location(file_path)}`"
            )
        else:
            recommendations['immediate'].append(
                f"**Critical:** Fix {desc} in `{format_file_location(file_path)}`"
            )

    # Short-term improvements (warnings)
    warning_types = {}
    for smell in classified['warning']:
        desc = smell.get('description', '')
        warning_types[desc] = warning_types.get(desc, 0) + 1

    # Group similar warnings
    for desc, count in sorted(warning_types.items(), key=lambda x: -x[1])[:5]:
        if 'global' in desc.lower():
            recommendations['short_term'].append(
                f"**State Management:** Refactor {count} global statement(s) to use singleton or dependency injection pattern"
            )
        elif 'long method' in desc.lower() or 'long line' in desc.lower():
            recommendations['short_term'].append(
                f"**Code Organization:** Break down {count} long method(s)/line(s) into smaller components"
            )
        elif 'exception' in desc.lower():
            recommendations['short_term'].append(
                f"**Error Handling:** Improve {count} broad exception handler(s) with specific catches and logging"
            )
        else:
            recommendations['short_term'].append(
                f"**Code Quality:** Address {count} instance(s) of: {desc}"
            )

    # Long-term strategy
    summary.get('avg_cyclomatic_complexity', 0)
    avg_method_length = summary.get('avg_method_length', 0)

    if health_score < 70:
        recommendations['long_term'].append(
            "**Architecture Review:** Consider refactoring high-complexity modules for better maintainability"
        )

    if avg_method_length > 40:
        recommendations['long_term'].append(
            "**Method Decomposition:** Establish coding standard for maximum method length (e.g., 30 lines)"
        )

    # Add metric-specific recommendations
    if len(classified['warning']) > summary.get('total_files', 0) * 0.3:
        recommendations['long_term'].append(
            "**Quality Gates:** Implement CI checks to prevent new code smells"
        )

    return recommendations


def generate_llm_report(
    summary: Dict[str, Any],
    smells: List[Dict[str, Any]],
    analyzed_dir: str,
    output_path: str,
    summary_json_path: str = "code_analysis/analysis_output/summary.json"
) -> None:
    """
    Generate LLM-optimized self-analysis report.

    Args:
        summary: Analysis summary dictionary
        smells: List of code smells
        analyzed_dir: Directory that was analyzed
        output_path: Path to write report
        summary_json_path: Path to summary.json file for reference in report
    """
    # Calculate health metrics
    health_score = calculate_health_score(summary)
    grade, emoji, grade_desc = assign_quality_grade(health_score)

    # Extract top issues
    top_issues = extract_top_issues(smells, limit=5)

    # Generate recommendations
    recommendations = generate_recommendations(summary, smells, health_score)

    # Get key metrics
    total_files = summary.get('total_files', 0)
    failed_files = summary.get('failed_files', 0)
    total_classes = summary.get('total_classes', 0)
    total_methods = summary.get('total_methods', 0)
    total_lines = summary.get('total_total_lines', 0)
    code_lines = summary.get('total_sloc', 0)  # Source Lines of Code (actual code)
    comment_lines = summary.get('total_comment_lines', 0)

    summary.get('avg_cyclomatic_complexity', 0)
    summary.get('avg_method_length', 0)
    summary.get('comment_density', 0)
    summary.get('avg_nesting_depth', 0)

    total_smells = len(smells)
    critical_count = len(top_issues['critical'])
    warning_count = len(top_issues['warning'])
    info_count = len(top_issues['info'])

    # Build report
    report_lines = []

    # Metadata
    report_lines.append("<analysis_report>")
    report_lines.append("<metadata>")
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"Analysis Version: v2.0-LLM")
    report_lines.append(f"Analyzed: {analyzed_dir} ({total_files} files)")
    report_lines.append(f"Failed Files: {failed_files}")
    report_lines.append("</metadata>")
    report_lines.append("")

    # Executive Summary
    report_lines.append("<executive_summary>")
    report_lines.append(f"## Health Score: {health_score}/100 (Grade {grade}: {grade_desc}) {emoji}")
    report_lines.append("")
    report_lines.append("**Quick Stats:**")
    report_lines.append("| Metric | Value |")
    report_lines.append("|--------|-------|")
    report_lines.append(f"| Files Analyzed | {total_files} |")
    report_lines.append(f"| Total Classes | {total_classes} |")
    report_lines.append(f"| Total Methods | {total_methods} |")
    report_lines.append(f"| Total Lines | {total_lines:,} |")
    report_lines.append(f"| Code Lines (SLOC) | {code_lines:,} |")
    report_lines.append(f"| Comment Lines | {comment_lines:,} |")
    report_lines.append(f"| Code Smells | {total_smells} ({critical_count} critical, {warning_count} warning, {info_count} info) |")
    report_lines.append("")

    # Top priorities
    report_lines.append("**Top 3 Priorities:**")
    priority_num = 1

    for issue in top_issues['critical'][:3]:
        desc = issue.get('description', 'Unknown issue')
        file_path = format_file_location(issue.get('file', ''))
        report_lines.append(f"{priority_num}. 🔴 **Critical:** {desc} in `{file_path}`")
        priority_num += 1

    # Fill remaining with warnings if needed
    for issue in top_issues['warning'][:max(0, 3 - len(top_issues['critical']))]:
        desc = issue.get('description', 'Unknown issue')
        file_path = format_file_location(issue.get('file', ''))
        report_lines.append(f"{priority_num}. ⚠️ **Warning:** {desc} in `{file_path}`")
        priority_num += 1

    report_lines.append("</executive_summary>")
    report_lines.append("")

    # Metrics - Comprehensive categorized view
    report_lines.append("<metrics>")
    report_lines.append("## Codebase Metrics")
    report_lines.append("")

    # Load metrics config for threshold information
    metrics_config = load_metrics_config()
    metrics_definitions = metrics_config.get('metrics', {})

    # Generate tables for each category
    for category_name, metric_names in METRIC_CATEGORIES.items():
        # Check if any metrics in this category exist in summary
        has_metrics = any(summary.get(metric_name) is not None for metric_name in metric_names)

        if not has_metrics:
            continue  # Skip categories with no data

        report_lines.append(f"### {category_name}")
        report_lines.append("| Metric | Value | Status | Threshold | Meaning |")
        report_lines.append("|--------|-------|--------|-----------|---------|")

        for metric_name in metric_names:
            value = summary.get(metric_name)

            # Skip metrics not present in summary
            if value is None:
                continue

            # Get metric configuration
            metric_config = metrics_definitions.get(metric_name, {})

            # Format value
            formatted_value = format_metric_value(metric_name, value, metric_config)

            # Get status emoji using our corrected generic function
            # This has the correct threshold logic for all metric types
            status_emoji = get_generic_status_emoji(metric_name, value, metric_config)

            # Get threshold display
            threshold_display = get_metric_threshold_display(metric_config)

            # Get interpretation/meaning
            meaning = get_metric_interpretation_generic(metric_name, value, metric_config)

            # Truncate meaning if too long for table
            if len(meaning) > 70:
                meaning = meaning[:67] + "..."

            # Format metric name for display (convert snake_case to Title Case)
            display_name = metric_name.replace('_', ' ').title()

            report_lines.append(f"| {display_name} | {formatted_value} | {status_emoji} | {threshold_display} | {meaning} |")

        report_lines.append("")

    # Add notes section
    report_lines.append("**Notes:**")
    report_lines.append("- Dead code warnings may include registry pattern methods (see documentation for details)")
    report_lines.append("- Modern patterns metrics track adoption of language-specific features (Python 3.8+, ES2022+, Ruby 2.7+)")
    report_lines.append("")
    report_lines.append(f"**Full Data:** See `{summary_json_path}` for all raw metric values and per-file breakdowns.")
    report_lines.append("</metrics>")
    report_lines.append("")

    # Issues
    report_lines.append("<issues>")
    report_lines.append("## Code Smells and Issues")
    report_lines.append("")

    # Critical issues
    if top_issues['critical']:
        report_lines.append(f"### 🔴 Critical Issues (Count: {len(top_issues['critical'])})")
        report_lines.append("")
        for issue in top_issues['critical']:
            desc = issue.get('description', 'Unknown issue')
            file_path = format_file_location(issue.get('file', ''))

            report_lines.append(f"<issue severity=\"critical\">")
            report_lines.append(f"**Type:** {desc}")
            report_lines.append(f"**Location:** `{file_path}`")

            # Add code example for first critical issue
            if issue == top_issues['critical'][0] and ':' in file_path:
                try:
                    parts = file_path.rsplit(':', 1)
                    if len(parts) == 2 and parts[1].isdigit():
                        line_num = int(parts[1])
                        # Reconstruct full path
                        full_path = os.path.join(os.getcwd(), parts[0])
                        example = get_code_example(full_path, line_num)
                        if example:
                            report_lines.append("")
                            report_lines.append("**Code Example:**")
                            report_lines.append("```python")
                            report_lines.append(example)
                            report_lines.append("```")
                except Exception:
                    pass

            report_lines.append("</issue>")
            report_lines.append("")

    # Warning issues
    if top_issues['warning']:
        report_lines.append(f"### ⚠️ Warning Issues (Count: {len(top_issues['warning'])})")
        report_lines.append("")
        for issue in top_issues['warning'][:3]:  # Show top 3
            desc = issue.get('description', 'Unknown issue')
            file_path = format_file_location(issue.get('file', ''))

            report_lines.append(f"<issue severity=\"warning\">")
            report_lines.append(f"**Type:** {desc}")
            report_lines.append(f"**Location:** `{file_path}`")
            report_lines.append("</issue>")
            report_lines.append("")

        if len(top_issues['warning']) > 3:
            report_lines.append(f"*...and {len(top_issues['warning']) - 3} more warning(s). See full analysis for details.*")
            report_lines.append("")

    # Info issues
    if top_issues['info']:
        report_lines.append(f"### ℹ️ Informational Issues (Count: {len(top_issues['info'])})")
        report_lines.append("")
        report_lines.append("Minor style and formatting issues. See full analysis for details.")
        report_lines.append("")

    report_lines.append(f"**Full Issue List:** See `{summary_json_path}` for all detected issues.")
    report_lines.append("</issues>")
    report_lines.append("")

    # Recommendations
    report_lines.append("<recommendations>")
    report_lines.append("## Actionable Recommendations")
    report_lines.append("")

    if recommendations['immediate']:
        report_lines.append("### Immediate Actions (Fix Now)")
        for i, rec in enumerate(recommendations['immediate'][:3], 1):
            report_lines.append(f"{i}. {rec}")
        report_lines.append("")

    if recommendations['short_term']:
        report_lines.append("### Short-term Improvements (This Sprint)")
        for i, rec in enumerate(recommendations['short_term'][:5], 1):
            report_lines.append(f"{i}. {rec}")
        report_lines.append("")

    if recommendations['long_term']:
        report_lines.append("### Long-term Strategy (Next Quarter)")
        for i, rec in enumerate(recommendations['long_term'][:3], 1):
            report_lines.append(f"{i}. {rec}")
        report_lines.append("")

    report_lines.append("</recommendations>")
    report_lines.append("")

    # Context
    report_lines.append("<context>")
    report_lines.append("## Analysis Context")
    report_lines.append("")
    report_lines.append("**Configuration:** `metricsConfig.json` (standard thresholds)")
    report_lines.append(f"**Analysis Scope:** `{analyzed_dir}` directory")
    report_lines.append(f"**Full Details:** `{summary_json_path}`")
    report_lines.append("**Generated By:** Mercator self-analysis v2.0 (LLM-optimized format)")
    report_lines.append("**Format:** Optimized for Claude Code and LLM consumption")
    report_lines.append("</context>")
    report_lines.append("")
    report_lines.append("</analysis_report>")
    report_lines.append("")
    report_lines.append("---")
    report_lines.append("")
    report_lines.append("*This report uses XML semantic tags for optimal LLM parsing and understanding.*")

    # Write report
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))

    print(f"✓ LLM-optimized report generated: {output_path}")
    print(f"  - Health Score: {health_score}/100 (Grade {grade})")
    print(f"  - Total Issues: {total_smells} ({critical_count} critical)")
    print(f"  - Estimated Token Count: ~{len(' '.join(report_lines).split()) * 1.3:.0f} tokens")
