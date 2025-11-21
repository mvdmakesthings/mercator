"""
SQALE Technical Debt Rating Extractor.

SQALE (Software Quality Assessment based on Lifecycle Expectations) is an industry-standard
methodology for measuring and managing technical debt. This extractor calculates:

1. **Technical Debt (in minutes)**: Total estimated time to fix all code quality issues
2. **Debt Ratio**: Technical debt as a percentage of development cost
3. **SQALE Rating**: Letter grade (A-E) based on debt ratio

SQALE Rating Scale:
-------------------
- A: <= 5% debt ratio (Excellent)
- B: 6-10% debt ratio (Good)
- C: 11-20% debt ratio (Fair)
- D: 21-50% debt ratio (Poor)
- E: > 50% debt ratio (Critical)

Remediation Cost Model:
-----------------------
Each issue is assigned a remediation cost based on its severity:
- Blocker: 60 minutes (complete redesign/refactor needed)
- Critical: 30 minutes (significant fix required)
- Major: 15 minutes (moderate refactoring)
- Minor: 5 minutes (small improvement)
- Info: 1 minute (trivial fix)

Development Cost Model:
-----------------------
SQALE estimates development cost at 0.06 minutes per line of code (industry standard).
This represents the initial effort to write the code.

Debt Ratio Formula:
-------------------
debt_ratio = (technical_debt_minutes / development_cost_minutes) * 100

Example:
--------
A 1000-line file with 5 critical issues and 10 major issues:
- Development cost: 1000 * 0.06 = 60 minutes
- Technical debt: (5 * 30) + (10 * 15) = 300 minutes
- Debt ratio: (300 / 60) * 100 = 500% (Rating: E)

This indicates that fixing the issues would take 5x longer than writing the code initially.

References:
-----------
- SQALE Method: https://www.sqale.org/
- SonarQube SQALE implementation: https://docs.sonarqube.org/
"""

from typing import Any, Dict, List, Optional

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.extractor_helpers import safe_divide
from code_analysis.utils.validation import (
    validate_class_list,
    validate_code_string,
    validate_function_list,
)


class SQALEExtractor:
    """
    Calculates SQALE technical debt metrics from code quality issues.

    This extractor aggregates issues from other metrics (complexity, documentation, etc.)
    and calculates the total remediation effort required to address them.

    Metrics calculated:
    - sqale_debt_minutes: Total remediation time in minutes
    - sqale_debt_ratio: Debt as percentage of development cost
    - sqale_rating: Letter grade (A-E)
    - sqale_development_cost: Estimated development cost in minutes
    - issues_by_severity: Dictionary grouping issues by severity level

    Dependencies:
    - cyclomatic_complexity: For complexity violations
    - loc: For development cost calculation
    - cognitive_complexity: For readability violations
    - documentation_coverage: For documentation issues
    """

    name = "sqale"
    depends_on: List[str] = [
        "cyclomatic_complexity",
        "loc",
        "cognitive_complexity",
        "documentation_coverage",
    ]

    # SQALE remediation costs in minutes
    REMEDIATION_COSTS = {
        "blocker": 60,
        "critical": 30,
        "major": 15,
        "minor": 5,
        "info": 1,
    }

    # Development cost constant (minutes per line of code)
    DEVELOPMENT_COST_PER_LINE = 0.06  # SQALE industry standard

    def extract(
        self,
        code: str,
        classes: List[ClassInfo],
        functions: List[FunctionInfo],
        ast_root: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate SQALE technical debt metrics.

        Args:
            code: Source code string (not directly used)
            classes: Extracted class information (not directly used)
            functions: Extracted function information (not directly used)
            ast_root: Optional AST root (not used)
            context: Context dict containing metrics from dependencies

        Returns:
            Dictionary containing:
            - sqale_debt_minutes: Total remediation time (float)
            - sqale_debt_ratio: Debt as percentage of dev cost (float)
            - sqale_rating: Letter grade A-E (str)
            - sqale_development_cost: Estimated dev cost in minutes (float)
            - issues_by_severity: Dict mapping severity to issue count (dict)

        Example:
            >>> extractor = SQALEExtractor()
            >>> context = {
            ...     "loc": 1000,
            ...     "max_cyclomatic_complexity": 45,
            ...     "max_cognitive_complexity": 60,
            ...     "undocumented_public_items": 10
            ... }
            >>> result = extractor.extract("", [], [], None, context)
            >>> print(result['sqale_rating'])
            'C'
        """
        # Validate inputs
        validate_code_string(code)
        validate_class_list(classes)
        validate_function_list(functions)

        # Handle missing context
        if not context:
            return self._empty_metrics()

        # Gather issues from context
        issues = self._gather_all_issues(context)

        # Calculate total remediation time
        total_debt_minutes = sum(
            self.REMEDIATION_COSTS.get(issue["severity"], 5) for issue in issues
        )

        # Calculate development cost based on source lines (not including comments/blanks)
        total_lines = context.get("sloc", 0)
        if total_lines == 0:
            # Fallback to loc if sloc unavailable
            total_lines = context.get("loc", 0) or context.get("total_lines", 0)

        development_cost_minutes = total_lines * self.DEVELOPMENT_COST_PER_LINE

        # Calculate debt ratio (avoid division by zero)
        debt_ratio = (
            safe_divide(total_debt_minutes, development_cost_minutes, 0.0) * 100
        )

        # Assign SQALE rating
        rating = self._calculate_rating(debt_ratio)

        # Group issues by severity
        issues_by_severity = self._group_by_severity(issues)

        return {
            "sqale_debt_minutes": round(total_debt_minutes, 2),
            "sqale_debt_ratio": round(debt_ratio, 2),
            "sqale_rating": rating,
            "sqale_development_cost": round(development_cost_minutes, 2),
            "issues_by_severity": issues_by_severity,
        }

    def _empty_metrics(self) -> Dict[str, Any]:
        """
        Return empty/default metrics when context is missing.

        Returns:
            Dictionary with zero/default values for all metrics
        """
        return {
            "sqale_debt_minutes": 0.0,
            "sqale_debt_ratio": 0.0,
            "sqale_rating": "A",
            "sqale_development_cost": 0.0,
            "issues_by_severity": {
                "blocker": 0,
                "critical": 0,
                "major": 0,
                "minor": 0,
                "info": 0,
            },
        }

    def _calculate_rating(self, debt_ratio: float) -> str:
        """
        Calculate SQALE rating from debt ratio.

        Args:
            debt_ratio: Debt as percentage of development cost

        Returns:
            Letter grade: 'A', 'B', 'C', 'D', or 'E'

        SQALE Rating Thresholds:
        - A: <= 5%  (Excellent)
        - B: 6-10%  (Good)
        - C: 11-20% (Fair)
        - D: 21-50% (Poor)
        - E: > 50%  (Critical)
        """
        if debt_ratio <= 5:
            return "A"
        elif debt_ratio <= 10:
            return "B"
        elif debt_ratio <= 20:
            return "C"
        elif debt_ratio <= 50:
            return "D"
        else:
            return "E"

    def _gather_all_issues(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Gather all code quality issues from context metrics.

        Collects issues from:
        - Cyclomatic complexity violations
        - Cognitive complexity violations
        - Documentation coverage issues

        Args:
            context: Context dict containing metrics from dependencies

        Returns:
            List of issue dictionaries with 'type', 'severity', and 'metric' keys

        Example:
            >>> issues = self._gather_all_issues(context)
            >>> # [
            >>> #   {'type': 'high_complexity', 'severity': 'critical', 'metric': 'cyclomatic'},
            >>> #   {'type': 'undocumented', 'severity': 'major', 'metric': 'documentation'},
            >>> # ]
        """
        issues = []

        # Check for complexity violations
        issues.extend(self._check_complexity_violations(context))

        # Check for documentation issues
        issues.extend(self._check_documentation_issues(context))

        return issues

    def _check_complexity_violations(
        self, context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Identify complexity violations from context metrics.

        Severity mapping for cyclomatic complexity:
        - Critical: > 40
        - Major: > 20
        - Minor: > 10

        Severity mapping for cognitive complexity:
        - Critical: > 50
        - Major: > 25
        - Minor: > 15

        Args:
            context: Context dict with complexity metrics

        Returns:
            List of complexity violation issues
        """
        issues = []

        # Cyclomatic complexity violations
        max_cyclomatic = context.get("max_cyclomatic_complexity", 0)
        if max_cyclomatic > 40:
            issues.append({
                "type": "cyclomatic_complexity",
                "severity": "critical",
                "metric": "max_cyclomatic_complexity",
                "value": max_cyclomatic,
            })
        elif max_cyclomatic > 20:
            issues.append({
                "type": "cyclomatic_complexity",
                "severity": "major",
                "metric": "max_cyclomatic_complexity",
                "value": max_cyclomatic,
            })
        elif max_cyclomatic > 10:
            issues.append({
                "type": "cyclomatic_complexity",
                "severity": "minor",
                "metric": "max_cyclomatic_complexity",
                "value": max_cyclomatic,
            })

        # Cognitive complexity violations
        max_cognitive = context.get("max_cognitive_complexity", 0)
        if max_cognitive > 50:
            issues.append({
                "type": "cognitive_complexity",
                "severity": "critical",
                "metric": "max_cognitive_complexity",
                "value": max_cognitive,
            })
        elif max_cognitive > 25:
            issues.append({
                "type": "cognitive_complexity",
                "severity": "major",
                "metric": "max_cognitive_complexity",
                "value": max_cognitive,
            })
        elif max_cognitive > 15:
            issues.append({
                "type": "cognitive_complexity",
                "severity": "minor",
                "metric": "max_cognitive_complexity",
                "value": max_cognitive,
            })

        # Average complexity violations (minor issues)
        avg_cyclomatic = context.get("avg_cyclomatic_complexity", 0)
        if avg_cyclomatic > 10:
            issues.append({
                "type": "avg_cyclomatic_complexity",
                "severity": "minor",
                "metric": "avg_cyclomatic_complexity",
                "value": avg_cyclomatic,
            })

        avg_cognitive = context.get("avg_cognitive_complexity", 0)
        if avg_cognitive > 15:
            issues.append({
                "type": "avg_cognitive_complexity",
                "severity": "minor",
                "metric": "avg_cognitive_complexity",
                "value": avg_cognitive,
            })

        return issues

    def _check_documentation_issues(
        self, context: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Identify documentation issues from context metrics.

        Severity mapping:
        - Major: Undocumented public items (each item = 1 major issue)
        - Minor: Low documentation coverage (< 70%)

        Args:
            context: Context dict with documentation metrics

        Returns:
            List of documentation issues
        """
        issues = []

        # Undocumented public items (major severity)
        undocumented_public = context.get("undocumented_public_items", 0)
        if undocumented_public > 0:
            # Each undocumented public item is a separate major issue
            for _ in range(undocumented_public):
                issues.append({
                    "type": "undocumented_public_item",
                    "severity": "major",
                    "metric": "undocumented_public_items",
                })

        # Low documentation coverage (minor severity)
        doc_coverage = context.get("documentation_coverage", 100)
        if doc_coverage < 70:
            issues.append({
                "type": "low_documentation_coverage",
                "severity": "minor",
                "metric": "documentation_coverage",
                "value": doc_coverage,
            })

        return issues

    def _group_by_severity(self, issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Group issues by severity level and count them.

        Args:
            issues: List of issue dictionaries

        Returns:
            Dictionary mapping severity level to count

        Example:
            >>> issues = [
            ...     {'severity': 'critical'},
            ...     {'severity': 'major'},
            ...     {'severity': 'major'},
            ... ]
            >>> self._group_by_severity(issues)
            {'blocker': 0, 'critical': 1, 'major': 2, 'minor': 0, 'info': 0}
        """
        severity_counts = {
            "blocker": 0,
            "critical": 0,
            "major": 0,
            "minor": 0,
            "info": 0,
        }

        for issue in issues:
            severity = issue.get("severity", "info")
            if severity in severity_counts:
                severity_counts[severity] += 1

        return severity_counts
