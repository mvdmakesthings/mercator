"""
Behavioral Code Analysis Metrics Extractor.

This module analyzes git repository history to understand how code behaves over time.
It identifies hotspots (high complexity + high churn), knowledge distribution, and
temporal patterns that indicate code health beyond static analysis.

Behavioral metrics help teams:
- Identify refactoring priorities (hotspots = complexity × churn)
- Detect knowledge silos (files with few contributors)
- Predict bug-prone areas (churn correlates with defects)
- Track code maturity and stability
- Find temporal coupling (files that change together)

Key Insight - The Hotspot Pattern:
-----------------------------------
Research shows that code with BOTH high complexity AND high churn predicts bugs better
than either metric alone:

- High complexity, low churn: Legacy code, stable but hard to maintain
- Low complexity, high churn: Active development, easy to change
- High complexity, high churn: **HOTSPOT** - bug magnet, refactor urgently

Temporal Coupling:
------------------
Files that frequently change together (temporal coupling) indicate:
- Hidden dependencies not visible in code structure
- Cross-cutting concerns that need refactoring
- Architectural boundaries that should be formalized
- Coordination overhead between teams

This extractor implements the behavioral analysis patterns from Adam Tornhill's
"Your Code as a Crime Scene" and "Software Design X-Rays".

Metrics Calculated:
-------------------
File-Level:
- file_churn_6months: Number of commits to file in last 6 months
- contributor_count: Number of unique authors who modified file
- file_age_days: Days since file was first committed
- commits_last_30days: Number of commits in last 30 days
- hotspot_score: Normalized score (0-100) combining complexity and churn

Codebase-Level:
- temporal_coupling_pairs: Count of file pairs with >10 co-changes in 6 months

Hotspot Score Formula:
----------------------
hotspot_score = (normalized_complexity × normalized_churn) × 100

Where:
- normalized_complexity = min(cognitive_complexity / 50, 1.0)
- normalized_churn = min(file_churn_6months / 100, 1.0)

A score > 70 indicates a critical hotspot requiring immediate attention.

Dependencies:
-------------
- cognitive: Uses cognitive_complexity for hotspot calculation
- git_utils: Requires git repository with commit history

Non-Git Projects:
-----------------
If the project is not a git repository, all metrics return 0 (graceful degradation).
This allows the analyzer to work on any codebase without git dependency.

Example Usage:
--------------
```python
from code_analysis.metrics.extractors.behavioral import BehavioralAnalysisExtractor

extractor = BehavioralAnalysisExtractor()
context = {
    "file_path": "/repo/src/hotspot.py",
    "project_root": "/repo",
}
metrics = extractor.extract(code, classes, functions, ast_root, context)

if metrics["hotspot_score"] > 70:
    print(f"Critical hotspot: {metrics['file_churn_6months']} commits, "
          f"{metrics['contributor_count']} contributors")

if metrics["temporal_coupling_pairs"] > 5:
    print(f"Found {metrics['temporal_coupling_pairs']} highly coupled file pairs")
```

Recommended Thresholds:
-----------------------
- file_churn_6months: <20 (stable), 20-50 (active), >50 (very high churn)
- contributor_count: 2-5 (shared ownership), >10 (complex/critical code)
- commits_last_30days: <5 (stable), 5-15 (active), >15 (hotspot)
- hotspot_score: <30 (low risk), 30-70 (watch), >70 (refactor now)
- temporal_coupling_pairs: <5 (good), 5-10 (review), >10 (architecture issue)

References:
-----------
- "Your Code as a Crime Scene" by Adam Tornhill
- "Software Design X-Rays" by Adam Tornhill
- https://www.adamtornhill.com/articles/crimescene/codeascrimescene.htm
"""

import logging
import subprocess
from typing import Any, Dict, List, Optional, Tuple, cast

from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.git_utils import (
    is_git_repo,
    get_file_churn,
    get_contributor_count,
    get_file_age_days,
    count_recent_commits,
    get_commit_history,
    get_files_in_commit,
)

logger = logging.getLogger(__name__)


class BehavioralAnalysisExtractor:
    """
    Extracts behavioral code metrics from git repository history.

    Analyzes commit patterns, contributor activity, and file churn to identify
    hotspots, knowledge distribution issues, and code stability patterns.

    Metrics calculated:
    File-level:
    - file_churn_6months: Commit count in last 6 months
    - contributor_count: Unique author count
    - file_age_days: Age since first commit
    - commits_last_30days: Recent commit count
    - hotspot_score: Complexity × churn normalized to 0-100

    Codebase-level:
    - temporal_coupling_pairs: Count of file pairs with >10 co-changes

    Dependencies:
    - cognitive: For cognitive_complexity in hotspot calculation
    """

    name = "behavioral_analysis"
    depends_on: List[str] = ["cognitive"]

    # Class-level cache for temporal coupling (calculated once per analysis run)
    _temporal_coupling_cache: Dict[str, Optional[int]] = {}

    def extract(
        self,
        code: str,  # pylint: disable=unused-argument
        classes: List[ClassInfo],  # pylint: disable=unused-argument
        functions: List[FunctionInfo],  # pylint: disable=unused-argument
        ast_root: Optional[Any] = None,  # pylint: disable=unused-argument
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Calculate behavioral analysis metrics from git history.

        Args:
            code: Source code string (not used directly)
            classes: Extracted class information (not used)
            functions: Extracted function information (not used)
            ast_root: Tree-sitter AST root node (not used)
            context: Context dict containing:
                - file_path: Absolute path to file
                - project_root: Repository root directory
                - metrics: Previously calculated metrics (for cognitive_complexity)

        Returns:
            Dictionary containing:
            - file_churn_6months: Number of commits in last 6 months
            - contributor_count: Number of unique contributors
            - file_age_days: File age in days
            - commits_last_30days: Commits in last 30 days
            - hotspot_score: Normalized hotspot score (0-100)
            - temporal_coupling_pairs: Count of highly coupled file pairs (codebase-level)

        Note:
            Returns zeros if:
            - Not a git repository
            - File path or project root not in context
            - Git commands fail
        """
        if context is None:
            return self._empty_metrics()

        file_path = context.get("file_path")
        project_root = context.get("project_root")

        # Check required context
        if not file_path or not project_root:
            return self._empty_metrics()

        # Check if git repo
        if not is_git_repo(project_root):
            return self._empty_metrics()

        # Calculate git-based file metrics
        churn = get_file_churn(file_path, project_root, months=6)
        contributors = get_contributor_count(file_path, project_root)
        age = get_file_age_days(file_path, project_root)
        recent = count_recent_commits(file_path, project_root, days=30)

        # Calculate hotspot score using cognitive complexity if available
        hotspot = self._calculate_hotspot_score(churn, context)

        # Calculate temporal coupling (codebase-level, cached)
        temporal_coupling = self._detect_temporal_coupling(project_root)

        return {
            "file_churn_6months": churn,
            "contributor_count": contributors,
            "file_age_days": age,
            "commits_last_30days": recent,
            "hotspot_score": hotspot,
            "temporal_coupling_pairs": temporal_coupling,
        }

    def _calculate_hotspot_score(
        self, churn: int, context: Dict[str, Any]
    ) -> float:
        """
        Calculate hotspot score combining complexity and churn.

        Hotspot score formula:
            score = (normalized_complexity × normalized_churn) × 100

        Where:
            - normalized_complexity = min(cognitive_complexity / 50, 1.0)
            - normalized_churn = min(churn / 100, 1.0)

        Args:
            churn: File churn count (commits in 6 months)
            context: Context dict with metrics from previous extractors

        Returns:
            Hotspot score (0-100), where:
            - 0-30: Low risk
            - 30-70: Watch closely
            - 70-100: Critical hotspot, refactor immediately

        Note:
            Uses cognitive_complexity if available from context.metrics.
            Falls back to 0 if cognitive metrics not found.
        """
        # Get cognitive complexity from previous extractors
        metrics = context.get("metrics", {})
        cognitive_complexity = metrics.get("avg_cognitive_complexity", 0)

        # Normalize complexity (assume max 50 is very complex)
        norm_complexity = min(cognitive_complexity / 50.0, 1.0)

        # Normalize churn (assume max 100 commits in 6 months is very high)
        norm_churn = min(churn / 100.0, 1.0)

        # Calculate hotspot score (0-100)
        hotspot_score = (norm_complexity * norm_churn) * 100.0

        return float(round(hotspot_score, 2))

    def _empty_metrics(self) -> Dict[str, Any]:
        """
        Return empty metrics structure for non-git projects.

        Returns:
            Dictionary with all metrics set to 0 or default values
        """
        return {
            "file_churn_6months": 0,
            "contributor_count": 0,
            "file_age_days": 0,
            "commits_last_30days": 0,
            "hotspot_score": 0.0,
            "temporal_coupling_pairs": 0,
        }

    def _detect_temporal_coupling(
        self, project_root: str, threshold: int = 10
    ) -> int:
        """
        Detect temporal coupling by finding file pairs that change together frequently.

        Temporal coupling indicates hidden dependencies between files that aren't
        visible in the code structure. Files that frequently change together may need:
        - Architectural refactoring to make dependencies explicit
        - Consolidation into a single module
        - Better separation of concerns

        This method uses caching to avoid recalculating for every file in the analysis.

        Args:
            project_root: Repository root directory
            threshold: Minimum co-change count to consider coupling (default: 10)

        Returns:
            Count of file pairs with >= threshold co-changes in last 6 months

        Example:
            If files A and B change together in 15 commits, they are temporally coupled.
            This suggests a hidden dependency worth investigating.
        """
        # Check cache first (avoid recalculating for every file)
        if project_root in self._temporal_coupling_cache:
            cached_value = self._temporal_coupling_cache[project_root]
            return cached_value if cached_value is not None else 0

        try:
            # Build co-change matrix from git history
            co_change_matrix = self._build_co_change_matrix(project_root, months=6)

            # Count pairs exceeding threshold
            high_coupling_count = sum(
                1 for count in co_change_matrix.values() if count >= threshold
            )

            # Cache result
            self._temporal_coupling_cache[project_root] = high_coupling_count
            logger.debug(
                f"Detected {high_coupling_count} temporally coupled file pairs "
                f"(threshold: {threshold}) in {project_root}"
            )

            return high_coupling_count

        except (OSError, ValueError, subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
            # Specific exceptions from temporal coupling calculation:
            # - OSError: Git repository access errors, file system issues
            # - ValueError: Invalid git log parsing, unexpected data format
            # - TimeoutExpired: Git command hangs on large repositories
            # - CalledProcessError: Git command fails (not a repository, corrupt history)
            # Justification: Temporal coupling is a supplementary metric,
            # failures shouldn't block the entire analysis. Return 0 as safe default.
            logger.debug(
                f"Failed to calculate temporal coupling for {project_root}: {e}",
                exc_info=True,
            )
            self._temporal_coupling_cache[project_root] = 0
            return 0

    def _build_co_change_matrix(
        self, repo_root: str, months: int = 6
    ) -> Dict[Tuple[str, str], int]:
        """
        Build a co-change matrix from git commit history.

        Analyzes commits to find which files change together. For each commit
        with multiple files, increments the co-change count for each file pair.

        Args:
            repo_root: Repository root directory
            months: Number of months of history to analyze (default: 6)

        Returns:
            Dictionary mapping (file1, file2) tuples to co-change count.
            File pairs are sorted alphabetically to ensure (A,B) == (B,A).

        Example:
            {
                ("src/api.py", "src/client.py"): 15,  # Changed together 15 times
                ("tests/test_api.py", "src/api.py"): 12,
            }

        Note:
            Ignores commits with >50 files (likely bulk changes like formatting).
            Only counts commits with 2-50 files for meaningful coupling detection.
        """
        co_change_matrix: Dict[Tuple[str, str], int] = {}

        # Get commit history for analysis period
        commits = get_commit_history(repo_root, months=months)

        for commit_hash in commits:
            # Get files changed in this commit
            files = get_files_in_commit(commit_hash, repo_root)

            # Ignore commits with too many files (likely bulk changes)
            # and commits with only 1 file (no coupling)
            if len(files) < 2 or len(files) > 50:
                continue

            # Build pairs for this commit
            for i, file1 in enumerate(files):
                for file2 in files[i + 1 :]:
                    # Sort pair alphabetically to ensure consistency
                    pair = cast(Tuple[str, str], tuple(sorted([file1, file2])))
                    co_change_matrix[pair] = co_change_matrix.get(pair, 0) + 1

        return co_change_matrix
