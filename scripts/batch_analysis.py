#!/usr/bin/env python3
"""
Batch Analysis Script for Mercator

Analyzes multiple projects in a directory and generates a consolidated report.

Usage:
    python scripts/batch_analysis.py
    python scripts/batch_analysis.py --parallel --max-workers 4
    python scripts/batch_analysis.py --resume --output my_report.md
"""

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed


@dataclass
class ProjectResult:
    """Results from analyzing a single project."""
    name: str
    path: Path
    status: str  # "success", "failed", "skipped"
    execution_time: float
    error_message: Optional[str] = None

    # Metrics from summary.json
    files_analyzed: int = 0
    files_failed: int = 0
    health_score: Optional[float] = None
    quality_grade: Optional[str] = None

    # Key metrics
    metrics: Dict[str, any] = field(default_factory=dict)

    # Issues
    critical_issues: List[str] = field(default_factory=list)
    high_issues: List[str] = field(default_factory=list)
    warning_issues: List[str] = field(default_factory=list)


class BatchAnalyzer:
    """Orchestrates batch analysis of multiple projects."""

    def __init__(
        self,
        base_path: Path,
        output_file: Path,
        skip_dependencies: bool = True,
        parallel: bool = False,
        max_workers: int = 4,
        resume: bool = False,
        verbose: bool = False
    ):
        self.base_path = base_path
        self.output_file = output_file
        self.skip_dependencies = skip_dependencies
        self.parallel = parallel
        self.max_workers = max_workers
        self.resume = resume
        self.verbose = verbose

        self.results: List[ProjectResult] = []
        self.total_start_time: Optional[float] = None
        self.total_end_time: Optional[float] = None

    def discover_projects(self) -> List[Path]:
        """Discover all project directories in the base path."""
        print(f"\n🔍 Discovering projects in {self.base_path}...\n")

        if not self.base_path.exists():
            print(f"❌ Error: Directory {self.base_path} does not exist")
            sys.exit(1)

        # Get all immediate subdirectories
        projects = [
            d for d in self.base_path.iterdir()
            if d.is_dir() and not d.name.startswith('.')
        ]

        # Filter out common non-project directories
        excluded = {'node_modules', 'bin', 'obj', 'dist', 'build', '.git', '__pycache__'}
        projects = [p for p in projects if p.name not in excluded]

        if not projects:
            print(f"❌ No projects found in {self.base_path}")
            sys.exit(1)

        print(f"Found {len(projects)} projects:")
        for i, project in enumerate(sorted(projects), 1):
            status = ""
            if self.resume:
                output_dir = project / "analysis_output"
                if (output_dir / "summary.json").exists():
                    status = " ✅ (already analyzed)"
            print(f"  {i}. {project.name}{status}")

        print()
        return sorted(projects)

    def analyze_project(self, project_path: Path) -> ProjectResult:
        """Analyze a single project."""
        project_name = project_path.name

        # Check if we should skip (resume mode)
        if self.resume:
            summary_path = project_path / "analysis_output" / "summary.json"
            if summary_path.exists():
                print(f"⏭️  Skipping {project_name} (already analyzed)")
                result = ProjectResult(
                    name=project_name,
                    path=project_path,
                    status="skipped",
                    execution_time=0.0
                )
                # Try to read existing results
                try:
                    result = self._load_existing_result(project_path)
                except Exception as e:
                    print(f"⚠️  Could not load existing results: {e}")
                return result

        print(f"📊 Analyzing {project_name}...")

        result = ProjectResult(
            name=project_name,
            path=project_path,
            status="failed",
            execution_time=0.0
        )

        # Build command
        cmd = ["uv", "run", "analyze", str(project_path)]
        if self.skip_dependencies:
            cmd.append("--skip-dependencies")
        if self.verbose:
            cmd.append("-v")

        # Run analysis
        start_time = time.time()
        try:
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout per project
            )
            result.execution_time = time.time() - start_time

            if process.returncode != 0:
                result.error_message = process.stderr or "Analysis failed with unknown error"
                print(f"❌ Failed: {project_name} ({result.execution_time:.1f}s)")
            else:
                result.status = "success"
                print(f"✅ Completed: {project_name} ({result.execution_time:.1f}s)")

                # Load results
                result = self._load_analysis_results(project_path, result)

        except subprocess.TimeoutExpired:
            result.execution_time = time.time() - start_time
            result.error_message = "Analysis timed out after 10 minutes"
            print(f"⏱️  Timeout: {project_name}")

        except Exception as e:
            result.execution_time = time.time() - start_time
            result.error_message = str(e)
            print(f"❌ Error: {project_name} - {e}")

        return result

    def _load_existing_result(self, project_path: Path) -> ProjectResult:
        """Load results from an existing analysis."""
        project_name = project_path.name
        result = ProjectResult(
            name=project_name,
            path=project_path,
            status="skipped",
            execution_time=0.0
        )

        summary_path = project_path / "analysis_output" / "summary.json"
        with open(summary_path, 'r') as f:
            data = json.load(f)

        result.files_analyzed = data.get("analyzed_files", 0)
        result.files_failed = data.get("failed_files", 0)

        # Extract codebase metrics
        if "codebase_metrics" in data:
            metrics = data["codebase_metrics"]
            result.metrics = metrics
            result.health_score = metrics.get("health_score")
            result.quality_grade = metrics.get("quality_grade")

        return result

    def _load_analysis_results(self, project_path: Path, result: ProjectResult) -> ProjectResult:
        """Load analysis results from summary.json."""
        summary_path = project_path / "analysis_output" / "summary.json"

        if not summary_path.exists():
            result.error_message = "summary.json not found after analysis"
            result.status = "failed"
            return result

        try:
            with open(summary_path, 'r') as f:
                data = json.load(f)

            result.files_analyzed = data.get("analyzed_files", 0)
            result.files_failed = data.get("failed_files", 0)

            # Extract codebase metrics
            if "codebase_metrics" in data:
                metrics = data["codebase_metrics"]
                result.metrics = metrics

                # Calculate health score and grade (simplified version)
                result.health_score = self._calculate_health_score(metrics)
                result.quality_grade = self._calculate_quality_grade(result.health_score)

            # Extract issues from results
            if "results" in data:
                for file_result in data["results"]:
                    if "issues" in file_result:
                        for issue in file_result["issues"]:
                            severity = issue.get("severity", "").lower()
                            message = issue.get("message", "")

                            if severity == "critical":
                                result.critical_issues.append(message)
                            elif severity == "high":
                                result.high_issues.append(message)
                            elif severity == "warning":
                                result.warning_issues.append(message)

        except Exception as e:
            result.error_message = f"Failed to parse summary.json: {e}"
            result.status = "failed"

        return result

    def _calculate_health_score(self, metrics: Dict) -> float:
        """Calculate a simplified health score (0-100)."""
        score = 100.0

        # Penalize high complexity
        avg_cognitive = metrics.get("avg_cognitive_complexity", 0)
        if avg_cognitive > 10:
            score -= min(20, (avg_cognitive - 10) * 2)

        # Penalize high technical debt
        sqale_ratio = metrics.get("sqale_debt_ratio", 0)
        if sqale_ratio > 5:
            score -= min(20, (sqale_ratio - 5) * 2)

        # Penalize security issues
        security_score = metrics.get("security_score", 100)
        score -= (100 - security_score) * 0.2

        # Penalize dead code
        dead_methods_percent = metrics.get("percent_dead_methods", 0)
        if dead_methods_percent > 10:
            score -= min(15, (dead_methods_percent - 10))

        # Penalize duplication
        duplication = metrics.get("duplication_ratio", 0)
        if duplication > 5:
            score -= min(15, (duplication - 5))

        return max(0, min(100, score))

    def _calculate_quality_grade(self, health_score: Optional[float]) -> str:
        """Convert health score to letter grade."""
        if health_score is None:
            return "N/A"

        if health_score >= 90:
            return "A"
        elif health_score >= 80:
            return "B"
        elif health_score >= 70:
            return "C"
        elif health_score >= 60:
            return "D"
        else:
            return "F"

    def run_sequential(self, projects: List[Path]) -> None:
        """Run analysis sequentially."""
        print(f"\n🚀 Starting sequential analysis of {len(projects)} projects...\n")

        for i, project in enumerate(projects, 1):
            print(f"\n[{i}/{len(projects)}] ", end="")
            result = self.analyze_project(project)
            self.results.append(result)

    def run_parallel(self, projects: List[Path]) -> None:
        """Run analysis in parallel."""
        print(f"\n🚀 Starting parallel analysis of {len(projects)} projects (workers: {self.max_workers})...\n")

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_project = {
                executor.submit(self.analyze_project, project): project
                for project in projects
            }

            completed = 0
            total = len(projects)

            for future in as_completed(future_to_project):
                result = future.result()
                self.results.append(result)
                completed += 1
                print(f"\nProgress: {completed}/{total} projects completed")

    def run(self) -> None:
        """Main entry point for batch analysis."""
        self.total_start_time = time.time()

        # Discover projects
        projects = self.discover_projects()

        # Run analysis
        if self.parallel:
            self.run_parallel(projects)
        else:
            self.run_sequential(projects)

        self.total_end_time = time.time()

        # Generate report
        print("\n📝 Generating report...")
        self.generate_report()

        print(f"\n✅ Batch analysis complete!")
        print(f"📄 Report saved to: {self.output_file}")

    def generate_report(self) -> None:
        """Generate markdown report."""
        total_time = self.total_end_time - self.total_start_time
        successful = [r for r in self.results if r.status == "success"]
        failed = [r for r in self.results if r.status == "failed"]
        skipped = [r for r in self.results if r.status == "skipped"]

        with open(self.output_file, 'w') as f:
            # Header
            f.write("# Mercator Batch Analysis Report\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**Base Path:** `{self.base_path}`\n\n")
            f.write("---\n\n")

            # Executive Summary
            f.write("## Executive Summary\n\n")
            f.write(f"- **Total Projects:** {len(self.results)}\n")
            f.write(f"- **Successful:** {len(successful)} ✅\n")
            f.write(f"- **Failed:** {len(failed)} ❌\n")
            if skipped:
                f.write(f"- **Skipped:** {len(skipped)} ⏭️\n")
            f.write(f"- **Success Rate:** {len(successful) / len(self.results) * 100:.1f}%\n")
            f.write(f"- **Total Execution Time:** {total_time / 60:.1f} minutes\n")

            total_files = sum(r.files_analyzed for r in successful)
            f.write(f"- **Total Files Analyzed:** {total_files:,}\n\n")

            # Project Status Table
            f.write("## Project Status\n\n")
            f.write("| Project | Status | Files | Failed | Health | Grade | Time (s) |\n")
            f.write("|---------|--------|-------|--------|--------|-------|----------|\n")

            for result in sorted(self.results, key=lambda r: r.name):
                status_emoji = {
                    "success": "✅",
                    "failed": "❌",
                    "skipped": "⏭️"
                }.get(result.status, "❓")

                health = f"{result.health_score:.1f}" if result.health_score else "N/A"
                grade = result.quality_grade or "N/A"

                f.write(f"| {result.name} | {status_emoji} {result.status} | "
                       f"{result.files_analyzed} | {result.files_failed} | "
                       f"{health} | {grade} | {result.execution_time:.1f} |\n")

            f.write("\n")

            # Key Metrics Dashboard
            if successful:
                f.write("## Key Metrics Dashboard\n\n")
                f.write("Comparison of critical metrics across all successfully analyzed projects.\n\n")

                metrics_to_display = [
                    ("avg_cognitive_complexity", "Cognitive Complexity", "lower"),
                    ("avg_cyclomatic_complexity", "Cyclomatic Complexity", "lower"),
                    ("security_score", "Security Score", "higher"),
                    ("sqale_debt_ratio", "Technical Debt Ratio (%)", "lower"),
                    ("percent_dead_methods", "Dead Code (%)", "lower"),
                    ("duplication_ratio", "Code Duplication (%)", "lower"),
                    ("documentation_coverage", "Documentation Coverage (%)", "higher"),
                    ("type_coverage_overall", "Type Coverage (%)", "higher"),
                    ("comment_density", "Comment Density (%)", "balanced"),
                    ("modernization_score", "Modernization Score", "higher"),
                ]

                f.write("| Project | " + " | ".join([m[1] for m in metrics_to_display]) + " |\n")
                f.write("|---------|" + "|".join(["-------" for _ in metrics_to_display]) + "|\n")

                for result in sorted(successful, key=lambda r: r.name):
                    values = []
                    for metric_key, _, _ in metrics_to_display:
                        value = result.metrics.get(metric_key)
                        if value is not None:
                            if isinstance(value, float):
                                values.append(f"{value:.2f}")
                            else:
                                values.append(str(value))
                        else:
                            values.append("N/A")

                    f.write(f"| {result.name} | " + " | ".join(values) + " |\n")

                f.write("\n")

                # Security Overview
                f.write("## Security Overview\n\n")
                has_security_data = any(
                    "security_score" in r.metrics or
                    "total_security_findings" in r.metrics or
                    "critical_secrets" in r.metrics
                    for r in successful
                )

                if has_security_data:
                    f.write("| Project | Security Score | Vulnerabilities | Secrets | Vulnerable Deps |\n")
                    f.write("|---------|----------------|-----------------|---------|------------------|\n")

                    for result in sorted(successful, key=lambda r: r.metrics.get("security_score", 100)):
                        sec_score = result.metrics.get("security_score", "N/A")
                        vulns = result.metrics.get("total_security_findings", 0)
                        secrets = result.metrics.get("critical_secrets", 0)
                        vuln_deps = result.metrics.get("vulnerable_dependencies", 0)

                        sec_status = "🔴" if isinstance(sec_score, (int, float)) and sec_score < 50 else \
                                    "🟡" if isinstance(sec_score, (int, float)) and sec_score < 80 else "🟢"

                        f.write(f"| {result.name} | {sec_status} {sec_score} | {vulns} | {secrets} | {vuln_deps} |\n")
                else:
                    f.write("*No security data available (analysis may have been run with --skip-dependencies)*\n")

                f.write("\n")

                # Technical Debt Ranking
                f.write("## Technical Debt Ranking\n\n")
                f.write("Projects sorted by technical debt ratio (higher = more debt).\n\n")

                debt_sorted = sorted(
                    [r for r in successful if "sqale_debt_ratio" in r.metrics],
                    key=lambda r: r.metrics.get("sqale_debt_ratio", 0),
                    reverse=True
                )

                if debt_sorted:
                    f.write("| Rank | Project | Debt Ratio (%) | Debt (hours) | Hotspot Score | Dead Code (%) |\n")
                    f.write("|------|---------|----------------|--------------|---------------|---------------|\n")

                    for i, result in enumerate(debt_sorted, 1):
                        debt_ratio = result.metrics.get("sqale_debt_ratio", 0)
                        debt_minutes = result.metrics.get("sqale_debt_minutes", 0)
                        debt_hours = debt_minutes / 60
                        hotspot = result.metrics.get("hotspot_score", 0)
                        dead_code = result.metrics.get("percent_dead_methods", 0)

                        rank_emoji = "🔴" if i <= 3 else "🟡" if i <= len(debt_sorted) // 2 else "🟢"

                        f.write(f"| {rank_emoji} {i} | {result.name} | {debt_ratio:.2f} | "
                               f"{debt_hours:.1f} | {hotspot:.2f} | {dead_code:.2f} |\n")
                else:
                    f.write("*No technical debt data available*\n")

                f.write("\n")

                # Top Issues
                f.write("## Top Issues Across All Projects\n\n")

                all_critical = sum((r.critical_issues for r in successful), [])
                all_high = sum((r.high_issues for r in successful), [])
                all_warning = sum((r.warning_issues for r in successful), [])

                f.write(f"- **Critical Issues:** {len(all_critical)}\n")
                f.write(f"- **High Severity Issues:** {len(all_high)}\n")
                f.write(f"- **Warnings:** {len(all_warning)}\n\n")

                if all_critical:
                    f.write("### Critical Issues\n\n")
                    # Get unique issues with counts
                    from collections import Counter
                    critical_counts = Counter(all_critical)
                    for issue, count in critical_counts.most_common(10):
                        f.write(f"- `{issue}` ({count} occurrences)\n")
                    f.write("\n")

            # Failures Section
            if failed:
                f.write("## Failed Analyses\n\n")
                f.write(f"{len(failed)} projects failed to analyze:\n\n")

                for result in sorted(failed, key=lambda r: r.name):
                    f.write(f"### {result.name}\n\n")
                    f.write(f"**Error:** {result.error_message or 'Unknown error'}\n\n")

            # Footer
            f.write("---\n\n")
            f.write("*Generated by Mercator Batch Analysis*\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Batch analyze multiple projects with Mercator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python scripts/batch_analysis.py
  python scripts/batch_analysis.py --parallel --max-workers 4
  python scripts/batch_analysis.py --resume --output my_report.md
  python scripts/batch_analysis.py --base-path ~/projects --verbose
        """
    )

    parser.add_argument(
        "--base-path",
        type=Path,
        default=Path("../fidelity-life"),
        help="Base directory containing projects to analyze (default: ../fidelity-life)"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("batch_analysis_report.md"),
        help="Output file for the report (default: batch_analysis_report.md)"
    )

    parser.add_argument(
        "--parallel",
        action="store_true",
        help="Run analyses in parallel"
    )

    parser.add_argument(
        "--max-workers",
        type=int,
        default=4,
        help="Maximum number of parallel workers (default: 4)"
    )

    parser.add_argument(
        "--resume",
        action="store_true",
        help="Skip projects that have already been analyzed"
    )

    parser.add_argument(
        "--include-dependencies",
        action="store_true",
        help="Include dependency analysis (slower, requires external APIs)"
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output during analysis"
    )

    args = parser.parse_args()

    # Create analyzer
    analyzer = BatchAnalyzer(
        base_path=args.base_path,
        output_file=args.output,
        skip_dependencies=not args.include_dependencies,
        parallel=args.parallel,
        max_workers=args.max_workers,
        resume=args.resume,
        verbose=args.verbose
    )

    # Run batch analysis
    try:
        analyzer.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
