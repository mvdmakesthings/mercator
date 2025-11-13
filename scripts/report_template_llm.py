"""
LLM-Optimized Report Template Generator for Mercator Self-Analysis.

Generates token-efficient, semantically-structured analysis reports optimized
for consumption by LLMs like Claude Code.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

from metric_context import (
    get_metric_explanation,
    get_metric_status_emoji,
    get_metric_interpretation,
    get_metric_action
)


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

    # Maintainability score (25% weight) - higher is better, adjusted for modern Python
    maintainability_index = summary.get('maintainability_index', 0)
    if maintainability_index >= 35:
        scores['maintainability'] = 100
    elif maintainability_index >= 25:
        scores['maintainability'] = 75  # Normal for modern Python
    elif maintainability_index >= 15:
        scores['maintainability'] = 50
    else:
        scores['maintainability'] = max(0, maintainability_index * 3)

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

    # Calculate weighted average
    health_score = (
        scores.get('complexity', 0) * 0.40 +
        scores.get('maintainability', 0) * 0.25 +
        scores.get('smells', 0) * 0.20 +
        scores.get('documentation', 0) * 0.15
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
    avg_complexity = summary.get('avg_cyclomatic_complexity', 0)
    maintainability = summary.get('maintainability_index', 0)
    avg_method_length = summary.get('avg_method_length', 0)

    if health_score < 70:
        recommendations['long_term'].append(
            "**Architecture Review:** Consider refactoring high-complexity modules for better maintainability"
        )

    if avg_method_length > 40:
        recommendations['long_term'].append(
            "**Method Decomposition:** Establish coding standard for maximum method length (e.g., 30 lines)"
        )

    if maintainability < 30:
        recommendations['long_term'].append(
            "**Technical Debt:** Create roadmap for incrementally improving maintainability index"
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
    output_path: str
) -> None:
    """
    Generate LLM-optimized self-analysis report.

    Args:
        summary: Analysis summary dictionary
        smells: List of code smells
        analyzed_dir: Directory that was analyzed
        output_path: Path to write report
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
    total_lines = summary.get('total_lines', 0)
    code_lines = summary.get('code_lines', 0)
    comment_lines = summary.get('comment_lines', 0)

    avg_complexity = summary.get('avg_cyclomatic_complexity', 0)
    avg_method_length = summary.get('avg_method_length', 0)
    comment_density = summary.get('comment_density', 0)
    maintainability_index = summary.get('maintainability_index', 0)
    avg_nesting = summary.get('avg_nesting_depth', 0)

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

    # Metrics
    report_lines.append("<metrics>")
    report_lines.append("## Codebase Metrics")
    report_lines.append("")
    report_lines.append("### Code Size")
    report_lines.append("| Metric | Value | Details |")
    report_lines.append("|--------|-------|---------|")
    report_lines.append(f"| Total Lines | {total_lines:,} | Including code, comments, blank lines |")
    report_lines.append(f"| Code Lines | {code_lines:,} | Actual executable code |")
    report_lines.append(f"| Comment Lines | {comment_lines:,} | Documentation and comments |")
    report_lines.append("")

    # Quality metrics with context
    report_lines.append("### Quality Metrics")
    report_lines.append("| Metric | Value | Status | Threshold | Meaning |")
    report_lines.append("|--------|-------|--------|-----------|---------|")

    # Complexity
    complexity_emoji = get_metric_status_emoji('avg_cyclomatic_complexity', avg_complexity, {'min': 5, 'max': 10})
    complexity_meaning = get_metric_interpretation('avg_cyclomatic_complexity', avg_complexity)
    report_lines.append(f"| Avg Cyclomatic Complexity | {avg_complexity:.2f} | {complexity_emoji} | <5 ideal | {complexity_meaning} |")

    # Method length
    length_emoji = get_metric_status_emoji('avg_method_length', avg_method_length, {'min': 20, 'max': 50})
    length_meaning = get_metric_interpretation('avg_method_length', avg_method_length)
    report_lines.append(f"| Avg Method Length | {avg_method_length:.1f} lines | {length_emoji} | ≤20 ideal | {length_meaning} |")

    # Comment density
    comment_emoji = get_metric_status_emoji('comment_density', comment_density, {})
    comment_meaning = get_metric_interpretation('comment_density', comment_density)
    report_lines.append(f"| Comment Density | {comment_density:.1f}% | {comment_emoji} | 20-40% ideal | {comment_meaning} |")

    # Maintainability
    maint_emoji = get_metric_status_emoji('maintainability_index', maintainability_index, {})
    maint_meaning = get_metric_interpretation('maintainability_index', maintainability_index)
    report_lines.append(f"| Maintainability Index | {maintainability_index:.1f} | {maint_emoji} | ≥35 ideal | {maint_meaning} |")

    # Nesting
    nesting_emoji = get_metric_status_emoji('avg_nesting_depth', avg_nesting, {'min': 3, 'max': 4})
    nesting_meaning = get_metric_interpretation('avg_nesting_depth', avg_nesting)
    report_lines.append(f"| Avg Nesting Depth | {avg_nesting:.2f} | {nesting_emoji} | ≤3 ideal | {nesting_meaning} |")

    report_lines.append("")
    report_lines.append("**Note:** Maintainability Index values of 25-35 are normal for modern Python with type hints. The 1992 formula wasn't designed for typed Python.")
    report_lines.append("")
    report_lines.append("**Full Metrics:** See `code_analysis/analysis_output/summary.json` for complete breakdown.")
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

    report_lines.append("**Full Issue List:** See `code_analysis/analysis_output/summary.json` for all detected issues.")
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
    report_lines.append("**Full Details:** `code_analysis/analysis_output/summary.json`")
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
