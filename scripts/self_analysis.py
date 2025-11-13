#!/usr/bin/env python3
"""
Self-Analysis Script for Mercator

This script runs Mercator against its own codebase and generates a markdown report
with comprehensive metrics, code smells, and recommendations.

Usage:
    python scripts/self_analysis.py [--output OUTPUT_PATH] [--format FORMAT]

Formats:
    standard: Traditional markdown report (human-friendly)
    llm: LLM-optimized report with XML tags and token efficiency (~2000 tokens)

Requirements:
    - Run from the Mercator root directory
    - Requires uv and all Mercator dependencies installed
"""

import json
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Import LLM report generator
try:
    # Add scripts directory to path for imports
    scripts_dir = Path(__file__).parent
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    from report_template_llm import generate_llm_report
    HAS_LLM_SUPPORT = True
except ImportError as e:
    HAS_LLM_SUPPORT = False
    print(f"Warning: LLM report support not available: {e}")


def run_analysis(target_dir: str = "code_analysis") -> Tuple[bool, str]:
    """
    Run Mercator analysis on the specified directory.

    Args:
        target_dir: Directory to analyze

    Returns:
        Tuple of (success: bool, message: str)
    """
    print(f"Running Mercator analysis on {target_dir}...")
    try:
        result = subprocess.run(
            ["uv", "run", "analyze", target_dir],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )

        if result.returncode == 0:
            print("✓ Analysis completed successfully")
            return True, "Analysis completed successfully"
        else:
            error_msg = f"Analysis failed with return code {result.returncode}\n{result.stderr}"
            print(f"✗ {error_msg}")
            return False, error_msg

    except subprocess.TimeoutExpired:
        error_msg = "Analysis timed out after 5 minutes"
        print(f"✗ {error_msg}")
        return False, error_msg
    except Exception as e:
        error_msg = f"Error running analysis: {e}"
        print(f"✗ {error_msg}")
        return False, error_msg


def load_summary(summary_path: Path) -> Dict[str, Any]:
    """Load and return the analysis summary JSON."""
    print(f"Loading summary from {summary_path}...")

    if not summary_path.exists():
        raise FileNotFoundError(f"Summary file not found: {summary_path}")

    with open(summary_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print(f"✓ Loaded summary with {len(data.get('results', []))} file results")
    return data


def extract_code_smells_for_llm(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Extract code smells in format expected by LLM report generator.

    Args:
        results: List of per-file analysis results

    Returns:
        List of code smell dictionaries with file, type, and description
    """
    smells = []

    for result in results:
        file_path = result.get('filepath', result.get('file_path', 'unknown'))

        for smell in result.get('code_smells', []):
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


def analyze_file_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze file results to extract aggregate statistics.

    Args:
        results: List of per-file analysis results

    Returns:
        Dictionary with aggregated statistics
    """
    stats = {
        'total_classes': 0,
        'total_methods': 0,
        'total_lines': 0,
        'total_code_lines': 0,
        'total_comment_lines': 0,
        'code_smells': Counter(),
        'complexity_distribution': Counter(),
        'method_length_distribution': Counter(),
        'files_with_issues': [],
        'top_complex_methods': [],
        'top_long_methods': [],
    }

    for result in results:
        # Get file path (key is 'filepath' not 'file_path')
        file_path = result.get('filepath', result.get('file_path', 'unknown'))

        # Count classes and methods
        classes = result.get('classes', [])
        functions = result.get('functions', [])
        stats['total_classes'] += len(classes)
        stats['total_methods'] += len(functions)

        # Extract metrics
        file_metrics = result.get('metrics', {})

        # Lines of code (metrics are at top level, not nested)
        total_lines = file_metrics.get('total_lines', 0)
        code_lines = file_metrics.get('loc', 0)  # 'loc' is the code lines
        comment_lines = file_metrics.get('comment_lines', 0)

        if isinstance(total_lines, (int, float)):
            stats['total_lines'] += int(total_lines)
        if isinstance(code_lines, (int, float)):
            stats['total_code_lines'] += int(code_lines)
        if isinstance(comment_lines, (int, float)):
            stats['total_comment_lines'] += int(comment_lines)

        # Code smells
        for smell in result.get('code_smells', []):
            # Code smells can be either strings or dicts
            if isinstance(smell, str):
                smell_type = smell
            elif isinstance(smell, dict):
                smell_type = smell.get('type', 'unknown')
            else:
                smell_type = 'unknown'
            stats['code_smells'][smell_type] += 1

        # Complexity distribution
        avg_complexity = file_metrics.get('avg_cyclomatic_complexity', 0)
        if isinstance(avg_complexity, (int, float)):
            if avg_complexity <= 5:
                stats['complexity_distribution']['low (≤5)'] += 1
            elif avg_complexity <= 10:
                stats['complexity_distribution']['medium (6-10)'] += 1
            elif avg_complexity <= 20:
                stats['complexity_distribution']['high (11-20)'] += 1
            else:
                stats['complexity_distribution']['very high (>20)'] += 1

        # Method length distribution
        avg_method_length = file_metrics.get('avg_method_length', 0)
        if isinstance(avg_method_length, (int, float)):
            if avg_method_length <= 20:
                stats['method_length_distribution']['short (≤20)'] += 1
            elif avg_method_length <= 50:
                stats['method_length_distribution']['medium (21-50)'] += 1
            elif avg_method_length <= 100:
                stats['method_length_distribution']['long (51-100)'] += 1
            else:
                stats['method_length_distribution']['very long (>100)'] += 1

        # Track files with issues
        has_issues = False
        issues = []

        if avg_complexity and avg_complexity > 10:
            issues.append(f"high complexity ({avg_complexity:.1f})")
            has_issues = True

        if avg_method_length and avg_method_length > 50:
            issues.append(f"long methods (avg {avg_method_length:.1f})")
            has_issues = True

        if len(result.get('code_smells', [])) > 0:
            issues.append(f"{len(result.get('code_smells', []))} code smells")
            has_issues = True

        if has_issues:
            stats['files_with_issues'].append({
                'file': file_path,
                'issues': issues
            })

        # Track complex methods
        complexity_per_method = file_metrics.get('cyclomatic_complexity_per_method', {})
        if isinstance(complexity_per_method, dict):
            for method, complexity in complexity_per_method.items():
                if isinstance(complexity, (int, float)) and complexity > 10:
                    stats['top_complex_methods'].append({
                        'file': file_path,
                        'method': method,
                        'complexity': complexity
                    })

        # Track long methods
        method_length_per_class = file_metrics.get('method_length_per_class', {})
        if isinstance(method_length_per_class, dict):
            for class_name, method_data in method_length_per_class.items():
                if isinstance(method_data, dict):
                    for method, length in method_data.items():
                        if isinstance(length, (int, float)) and length > 50:
                            stats['top_long_methods'].append({
                                'file': file_path,
                                'method': f"{class_name}.{method}",
                                'length': length
                            })

    # Sort and limit top offenders
    stats['top_complex_methods'] = sorted(
        stats['top_complex_methods'],
        key=lambda x: x['complexity'],
        reverse=True
    )[:10]

    stats['top_long_methods'] = sorted(
        stats['top_long_methods'],
        key=lambda x: x['length'],
        reverse=True
    )[:10]

    return stats


def generate_markdown_report(data: Dict[str, Any], stats: Dict[str, Any]) -> str:
    """
    Generate a markdown report from the analysis data.

    Args:
        data: Raw analysis summary data
        stats: Aggregated statistics

    Returns:
        Markdown-formatted report string
    """
    report_lines = []

    # Header
    report_lines.append("# Mercator Self-Analysis Report")
    report_lines.append(f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"\n**Analyzed Directory:** `code_analysis/`")
    report_lines.append("\n---\n")

    # Executive Summary
    report_lines.append("## Executive Summary\n")
    report_lines.append(f"- **Files Analyzed:** {data.get('analyzed_files', 'N/A')}")
    report_lines.append(f"- **Failed Files:** {data.get('failed_files', 0)}")
    report_lines.append(f"- **Total Classes:** {stats['total_classes']:,}")
    report_lines.append(f"- **Total Methods:** {stats['total_methods']:,}")
    report_lines.append(f"- **Total Lines:** {stats['total_lines']:,}")
    report_lines.append(f"- **Code Lines:** {stats['total_code_lines']:,}")
    report_lines.append(f"- **Comment Lines:** {stats['total_comment_lines']:,}")

    # Codebase Metrics
    metrics = data.get('codebase_metrics', {})
    report_lines.append("\n## Codebase Metrics\n")

    # Key metrics table
    report_lines.append("| Metric | Value | Status |")
    report_lines.append("|--------|-------|--------|")

    metric_display = [
        ('avg_cyclomatic_complexity', 'Avg Cyclomatic Complexity', 'lower_better', 10),
        ('avg_method_length', 'Avg Method Length (lines)', 'lower_better', 30),
        ('comment_density', 'Comment Density (%)', 'range', (20, 40)),
        ('maintainability_index', 'Maintainability Index', 'higher_better', 65),
        ('avg_nesting_depth', 'Avg Nesting Depth', 'lower_better', 3),
    ]

    for key, label, eval_type, threshold in metric_display:
        value = metrics.get(key, 'N/A')

        if value == 'N/A' or not isinstance(value, (int, float)):
            status = "⚪"
        elif eval_type == 'lower_better':
            status = "✅" if value <= threshold else "⚠️" if value <= threshold * 1.5 else "❌"
        elif eval_type == 'higher_better':
            status = "✅" if value >= threshold else "⚠️" if value >= threshold * 0.7 else "❌"
        elif eval_type == 'range':
            status = "✅" if threshold[0] <= value <= threshold[1] else "⚠️"
        else:
            status = "⚪"

        if isinstance(value, float):
            value_str = f"{value:.2f}"
        elif isinstance(value, int):
            value_str = f"{value:,}"
        else:
            value_str = str(value)

        report_lines.append(f"| {label} | {value_str} | {status} |")

    # Complexity Distribution
    if stats['complexity_distribution']:
        report_lines.append("\n### Complexity Distribution\n")
        for level, count in stats['complexity_distribution'].most_common():
            report_lines.append(f"- **{level}:** {count} files")

    # Method Length Distribution
    if stats['method_length_distribution']:
        report_lines.append("\n### Method Length Distribution\n")
        for level, count in stats['method_length_distribution'].most_common():
            report_lines.append(f"- **{level}:** {count} files")

    # Code Smells
    report_lines.append("\n## Code Smells\n")

    if stats['code_smells']:
        total_smells = sum(stats['code_smells'].values())
        report_lines.append(f"**Total Code Smells:** {total_smells}\n")

        report_lines.append("| Smell Type | Count |")
        report_lines.append("|------------|-------|")
        for smell_type, count in stats['code_smells'].most_common(15):
            report_lines.append(f"| {smell_type} | {count} |")
    else:
        report_lines.append("✅ No code smells detected!")

    # Top Complex Methods
    if stats['top_complex_methods']:
        report_lines.append("\n## Top 10 Most Complex Methods\n")
        report_lines.append("| File | Method | Complexity |")
        report_lines.append("|------|--------|------------|")
        for item in stats['top_complex_methods']:
            file_short = item['file'].replace('code_analysis/', '')
            report_lines.append(f"| `{file_short}` | `{item['method']}` | {item['complexity']:.0f} |")

    # Top Long Methods
    if stats['top_long_methods']:
        report_lines.append("\n## Top 10 Longest Methods\n")
        report_lines.append("| File | Method | Lines |")
        report_lines.append("|------|--------|-------|")
        for item in stats['top_long_methods']:
            file_short = item['file'].replace('code_analysis/', '')
            report_lines.append(f"| `{file_short}` | `{item['method']}` | {item['length']:.0f} |")

    # Files with Issues
    if stats['files_with_issues']:
        report_lines.append(f"\n## Files with Issues ({len(stats['files_with_issues'])})\n")
        for item in stats['files_with_issues'][:20]:  # Limit to top 20
            file_short = item['file'].replace('code_analysis/', '')
            issues_str = ", ".join(item['issues'])
            report_lines.append(f"- `{file_short}`: {issues_str}")

        if len(stats['files_with_issues']) > 20:
            report_lines.append(f"\n*...and {len(stats['files_with_issues']) - 20} more files with issues*")

    # Recommendations
    report_lines.append("\n## Recommendations\n")

    recommendations = []

    # Check complexity
    avg_complexity = metrics.get('avg_cyclomatic_complexity', 0)
    if isinstance(avg_complexity, (int, float)) and avg_complexity > 10:
        recommendations.append(
            f"🔴 **High Complexity:** Average cyclomatic complexity is {avg_complexity:.2f}. "
            "Consider refactoring complex methods into smaller, more focused functions."
        )
    elif isinstance(avg_complexity, (int, float)) and avg_complexity > 5:
        recommendations.append(
            f"🟡 **Moderate Complexity:** Average cyclomatic complexity is {avg_complexity:.2f}. "
            "Some methods may benefit from refactoring."
        )
    else:
        recommendations.append(
            f"🟢 **Good Complexity:** Average cyclomatic complexity is {avg_complexity:.2f}. Keep it up!"
        )

    # Check method length
    avg_method_length = metrics.get('avg_method_length', 0)
    if isinstance(avg_method_length, (int, float)) and avg_method_length > 50:
        recommendations.append(
            f"🔴 **Long Methods:** Average method length is {avg_method_length:.1f} lines. "
            "Consider breaking down long methods into smaller, reusable functions."
        )
    elif isinstance(avg_method_length, (int, float)) and avg_method_length > 30:
        recommendations.append(
            f"🟡 **Moderate Method Length:** Average method length is {avg_method_length:.1f} lines. "
            "Some methods could be simplified."
        )
    else:
        recommendations.append(
            f"🟢 **Good Method Length:** Average method length is {avg_method_length:.1f} lines."
        )

    # Check comment density
    comment_density = metrics.get('comment_density', 0)
    if isinstance(comment_density, (int, float)):
        if comment_density < 10:
            recommendations.append(
                f"🔴 **Low Comment Density:** Only {comment_density:.1f}% of lines are comments. "
                "Consider adding more documentation to improve code maintainability."
            )
        elif comment_density < 20:
            recommendations.append(
                f"🟡 **Moderate Comment Density:** {comment_density:.1f}% comment density. "
                "Could benefit from more documentation in complex areas."
            )
        elif comment_density > 50:
            recommendations.append(
                f"🟡 **High Comment Density:** {comment_density:.1f}% comment density. "
                "Ensure comments add value and aren't just noise."
            )
        else:
            recommendations.append(
                f"🟢 **Good Comment Density:** {comment_density:.1f}% is in a healthy range."
            )

    # Check maintainability
    maintainability = metrics.get('maintainability_index', 0)
    if isinstance(maintainability, (int, float)):
        if maintainability < 65:
            recommendations.append(
                f"🔴 **Low Maintainability:** Maintainability index is {maintainability:.1f}. "
                "Focus on reducing complexity, improving documentation, and refactoring."
            )
        elif maintainability < 85:
            recommendations.append(
                f"🟡 **Moderate Maintainability:** Maintainability index is {maintainability:.1f}. "
                "Room for improvement through targeted refactoring."
            )
        else:
            recommendations.append(
                f"🟢 **Good Maintainability:** Maintainability index is {maintainability:.1f}."
            )

    # Code smells
    if stats['code_smells']:
        total_smells = sum(stats['code_smells'].values())
        recommendations.append(
            f"🟡 **Code Smells Detected:** {total_smells} code smells found. "
            "Review and address the most common smells to improve code quality."
        )

    for rec in recommendations:
        report_lines.append(f"{rec}\n")

    # Footer
    report_lines.append("\n---")
    report_lines.append(f"\n*Report generated by Mercator self-analysis script*")

    return "\n".join(report_lines)


def main():
    """Main entry point for the self-analysis script."""
    import argparse

    parser = argparse.ArgumentParser(description="Run Mercator self-analysis and generate report")
    parser.add_argument(
        "--output",
        "-o",
        default=None,
        help="Output path for markdown report (default: SELF_ANALYSIS.md for standard, SELF_ANALYSIS_LLM.md for llm)"
    )
    parser.add_argument(
        "--skip-analysis",
        action="store_true",
        help="Skip running analysis and use existing summary.json"
    )
    parser.add_argument(
        "--format",
        "-f",
        choices=["standard", "llm"],
        default="standard",
        help="Report format: standard (traditional) or llm (optimized for LLMs with XML tags)"
    )

    args = parser.parse_args()

    # Set default output path based on format
    if args.output is None:
        if args.format == "llm":
            args.output = "SELF_ANALYSIS_LLM.md"
        else:
            args.output = "SELF_ANALYSIS.md"

    # Ensure we're in the right directory
    if not Path("code_analysis").exists():
        print("Error: Must run from Mercator root directory (code_analysis/ not found)")
        sys.exit(1)

    # Run analysis unless skipped
    if not args.skip_analysis:
        success, message = run_analysis()
        if not success:
            print(f"\nAnalysis failed: {message}")
            print("Use --skip-analysis to generate report from existing data")
            sys.exit(1)
    else:
        print("Skipping analysis, using existing summary.json")

    # Load summary
    summary_path = Path("code_analysis/analysis_output/summary.json")
    try:
        data = load_summary(summary_path)
    except FileNotFoundError as e:
        print(f"\nError: {e}")
        print("Run without --skip-analysis to generate new results")
        sys.exit(1)

    # Analyze results
    print("Analyzing results...")
    stats = analyze_file_results(data.get('results', []))
    print(f"✓ Found {sum(stats['code_smells'].values())} code smells across {len(stats['files_with_issues'])} files")

    # Generate report based on format
    output_path = Path(args.output)

    if args.format == "llm":
        # Check if LLM support is available
        if not HAS_LLM_SUPPORT:
            print("\nError: LLM format requested but report_template_llm.py not found")
            print("Ensure scripts/report_template_llm.py and scripts/metric_context.py exist")
            sys.exit(1)

        print("Generating LLM-optimized report...")

        # Extract code smells in LLM format
        smells = extract_code_smells_for_llm(data.get('results', []))

        # Prepare summary dict for LLM report
        metrics = data.get('codebase_metrics', {})
        summary = {
            'total_files': data.get('analyzed_files', 0),
            'failed_files': data.get('failed_files', 0),
            'total_classes': stats['total_classes'],
            'total_methods': stats['total_methods'],
            'total_lines': stats['total_lines'],
            'code_lines': stats['total_code_lines'],
            'comment_lines': stats['total_comment_lines'],
            'files_with_code_smells': len(stats['files_with_issues']),
            'avg_cyclomatic_complexity': metrics.get('avg_cyclomatic_complexity', 0),
            'avg_method_length': metrics.get('avg_method_length', 0),
            'comment_density': metrics.get('comment_density', 0),
            'maintainability_index': metrics.get('maintainability_index', 0),
            'avg_nesting_depth': metrics.get('avg_nesting_depth', 0),
        }

        # Generate LLM report
        generate_llm_report(
            summary=summary,
            smells=smells,
            analyzed_dir="code_analysis",
            output_path=str(output_path)
        )

    else:
        # Generate standard markdown report
        print("Generating markdown report...")
        report = generate_markdown_report(data, stats)

        # Write report
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)

        print(f"\n✓ Report generated: {output_path}")
        print(f"  - Total files analyzed: {data.get('analyzed_files', 'N/A')}")
        print(f"  - Total code smells: {sum(stats['code_smells'].values())}")
        print(f"  - Files with issues: {len(stats['files_with_issues'])}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
