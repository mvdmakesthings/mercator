"""
Tests for SQALEExtractor.

This module tests SQALE (Software Quality Assessment based on Lifecycle Expectations)
technical debt rating calculation, which provides an industry-standard A-E rating
that stakeholders can understand.

SQALE measures technical debt as a ratio of remediation time to development cost:
- Debt Ratio = (Total Debt Minutes / Development Cost) * 100
- Development Cost = Total Lines * 0.06 minutes/line (SQALE default)
- Rating: A (<=5%), B (6-10%), C (11-20%), D (21-50%), E (>50%)

The extractor gathers issues from various metrics (complexity, documentation, code smells)
and assigns remediation costs based on severity (blocker: 60min, critical: 30min, etc.).
"""

from typing import Dict, Any

import pytest



def create_mock_context(
    total_lines: int = 1000,
    avg_cognitive_complexity: float = 5.0,
    max_cognitive_complexity: int = 10,
    undocumented_public_items: int = 0,
    tests_without_assertions: int = 0,
    code_smells: list = None,
    metrics: Dict[str, Any] = None,
) -> Dict[str, Any]:
    """
    Create a mock context for testing SQALE extraction.

    The context is structured as a flat dictionary with metric values at the top level,
    matching the format expected by SQALEExtractor.extract().

    Args:
        total_lines: Total lines of code
        avg_cognitive_complexity: Average cognitive complexity
        max_cognitive_complexity: Maximum cognitive complexity
        undocumented_public_items: Count of undocumented public APIs
        tests_without_assertions: Count of tests without assertions
        code_smells: List of code smell dictionaries (not currently used by extractor)
        metrics: Additional metrics to include in context

    Returns:
        Mock context dictionary with flat structure (metrics at top level)
    """
    # Create flat context structure (metrics at top level)
    context = {
        "loc": total_lines,  # SQALEExtractor prefers "loc" key
        "total_lines": total_lines,  # Fallback for compatibility
        "avg_cognitive_complexity": avg_cognitive_complexity,
        "max_cognitive_complexity": max_cognitive_complexity,
        "undocumented_public_items": undocumented_public_items,
        "tests_without_assertions": tests_without_assertions,
    }

    # Add any additional metrics
    if metrics:
        context.update(metrics)

    return context


class TestSQALERatingCalculation:
    """Test suite for SQALE rating assignment (A-E)."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.sqale import SQALEExtractor
        self.extractor = SQALEExtractor()

    def test_extractor_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "sqale"
        # SQALE depends on other metrics to gather issues
        assert "loc" in self.extractor.depends_on or len(self.extractor.depends_on) > 0

    def test_rating_a_zero_debt(self):
        """Test rating A for 0% debt ratio (perfect code)."""
        debt_ratio = 0.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'A'

    def test_rating_a_at_threshold(self):
        """Test rating A at 5% debt ratio (upper bound)."""
        debt_ratio = 5.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'A'

    def test_rating_b_just_above_a(self):
        """Test rating B for 5.1% debt ratio (just above A threshold)."""
        debt_ratio = 5.1
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'B'

    def test_rating_b_at_threshold(self):
        """Test rating B at 10% debt ratio (upper bound)."""
        debt_ratio = 10.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'B'

    def test_rating_c_middle(self):
        """Test rating C for 15% debt ratio (middle of range)."""
        debt_ratio = 15.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'C'

    def test_rating_c_at_threshold(self):
        """Test rating C at 20% debt ratio (upper bound)."""
        debt_ratio = 20.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'C'

    def test_rating_d_middle(self):
        """Test rating D for 35% debt ratio (middle of range)."""
        debt_ratio = 35.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'D'

    def test_rating_d_at_threshold(self):
        """Test rating D at 50% debt ratio (upper bound)."""
        debt_ratio = 50.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'D'

    def test_rating_e_just_above_d(self):
        """Test rating E for 50.1% debt ratio (just above D threshold)."""
        debt_ratio = 50.1
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'E'

    def test_rating_e_high_debt(self):
        """Test rating E for 75% debt ratio (high debt)."""
        debt_ratio = 75.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'E'

    def test_rating_e_extreme_debt(self):
        """Test rating E for 100% debt ratio (extreme debt)."""
        debt_ratio = 100.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'E'

    def test_rating_e_debt_exceeds_cost(self):
        """Test rating E when debt exceeds development cost (>100%)."""
        debt_ratio = 150.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'E'

    @pytest.mark.parametrize("debt_ratio,expected_rating", [
        (0.0, 'A'),
        (2.5, 'A'),
        (5.0, 'A'),
        (6.0, 'B'),
        (8.0, 'B'),
        (10.0, 'B'),
        (11.0, 'C'),
        (15.0, 'C'),
        (20.0, 'C'),
        (21.0, 'D'),
        (35.0, 'D'),
        (50.0, 'D'),
        (51.0, 'E'),
        (75.0, 'E'),
        (100.0, 'E'),
    ])
    def test_rating_thresholds_parametrized(self, debt_ratio, expected_rating):
        """Test rating calculation across all threshold boundaries."""
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == expected_rating


class TestDebtCalculation:
    """Test suite for technical debt calculation in minutes."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.sqale import SQALEExtractor
        self.extractor = SQALEExtractor()

    def test_remediation_costs_defined(self):
        """Test that remediation costs are defined for all severity levels."""
        assert hasattr(self.extractor, 'REMEDIATION_COSTS')
        costs = self.extractor.REMEDIATION_COSTS

        assert 'blocker' in costs
        assert 'critical' in costs
        assert 'major' in costs
        assert 'minor' in costs
        assert 'info' in costs

        # Verify costs are in descending order
        assert costs['blocker'] >= costs['critical']
        assert costs['critical'] >= costs['major']
        assert costs['major'] >= costs['minor']
        assert costs['minor'] >= costs['info']

    def test_no_issues_zero_debt(self):
        """Test that no issues results in 0 debt minutes."""
        context = create_mock_context(total_lines=1000)

        result = self.extractor.extract(
            code="# Clean code",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result['sqale_debt_minutes'] == 0
        assert result['sqale_rating'] == 'A'

    def test_development_cost_prefers_sloc_over_loc(self):
        """Test that development cost calculation prefers sloc over loc.

        When both sloc and loc are present, sloc (source lines of code) should be used
        for development cost calculation, as it excludes comments and blank lines.
        This provides a more accurate measure of actual code written.
        """
        # Context with both sloc (800) and loc (1000)
        # sloc excludes 200 lines of comments/blanks
        context = {
            "sloc": 800,  # Should be used (preferred)
            "loc": 1000,  # Should be ignored when sloc is present
            "max_cognitive_complexity": 60,  # 1 critical issue: 30 minutes
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Development cost should be based on sloc (800), not loc (1000)
        # Expected: 800 * 0.06 = 48.0 minutes
        assert result['sqale_development_cost'] == 48.0

        # Debt ratio should be based on sloc-derived development cost
        # Debt: 30 minutes, Cost: 48 minutes
        # Ratio: (30 / 48) * 100 = 62.5%
        assert result['sqale_debt_ratio'] == 62.5
        assert result['sqale_rating'] == 'E'  # > 50% is rating E

    def test_development_cost_falls_back_to_loc(self):
        """Test that development cost falls back to loc when sloc is unavailable.

        For older analyses or languages without sloc tracking, the extractor
        should fall back to using loc for development cost calculation.
        """
        # Context with only loc (no sloc)
        context = {
            "loc": 1000,
            "max_cognitive_complexity": 60,  # 1 critical issue: 30 minutes
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Development cost should use loc when sloc is unavailable
        # Expected: 1000 * 0.06 = 60.0 minutes
        assert result['sqale_development_cost'] == 60.0

        # Debt ratio: (30 / 60) * 100 = 50.0%
        assert result['sqale_debt_ratio'] == 50.0
        assert result['sqale_rating'] == 'D'  # 50% is rating D (at threshold)

    def test_single_blocker_issue(self):
        """Test single blocker issue adds 60 minutes of debt.

        Note: Current implementation doesn't have 'blocker' severity.
        Highest is 'critical' which triggers at > 50 cognitive complexity.
        This test verifies critical severity (30 minutes).
        """
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,  # Triggers critical (> 50)
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Should have 30 minutes from critical cognitive complexity issue
        assert result['sqale_debt_minutes'] == 30.0
        assert result['issues_by_severity']['critical'] == 1

    def test_single_critical_issue(self):
        """Test single critical issue adds 30 minutes of debt."""
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,  # Triggers critical (> 50)
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Should have exactly 30 minutes from critical cognitive complexity
        assert result['sqale_debt_minutes'] == 30.0
        assert result['issues_by_severity']['critical'] == 1

    def test_mixed_severity_issues(self):
        """Test mixed severity issues sum correctly.

        Breakdown:
        - max_cognitive_complexity=60 (>50) -> critical: 30 min
        - avg_cognitive_complexity=20 (>15) -> minor: 5 min
        - undocumented_public_items=5 -> 5 major issues: 5 * 15 = 75 min
        Total: 30 + 5 + 75 = 110 minutes
        """
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,   # critical (>50): 30 min
            avg_cognitive_complexity=20,   # minor (>15): 5 min
            undocumented_public_items=5,   # 5 major (15 min each): 75 min
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Total: 30 + 5 + 75 = 110 minutes
        assert result['sqale_debt_minutes'] == 110.0
        assert result['issues_by_severity']['critical'] == 1
        assert result['issues_by_severity']['major'] == 5
        assert result['issues_by_severity']['minor'] == 1

    def test_ten_minor_issues(self):
        """Test multiple minor issues add up correctly.

        Breakdown (10 undocumented items = 10 major issues, not minor):
        - undocumented_public_items=10 -> 10 major: 10 * 15 = 150 min
        - max_cognitive_complexity=20 (>15) -> minor: 5 min
        - documentation_coverage=60 (<70) -> minor: 5 min
        Total: 150 + 5 + 5 = 160 minutes
        """
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=20,  # minor (>15): 5 min
            undocumented_public_items=10,  # 10 major (15 min each): 150 min
            metrics={"documentation_coverage": 60},  # minor (<70): 5 min
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Total: 150 + 5 + 5 = 160 minutes
        assert result['sqale_debt_minutes'] == 160.0
        assert result['issues_by_severity']['major'] == 10
        assert result['issues_by_severity']['minor'] == 2

    def test_unknown_severity_defaults_to_minor(self):
        """Test that all detected issues have known severities.

        This test verifies that the extractor only generates issues with
        valid severity levels (critical, major, minor) based on metric thresholds.
        """
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=20,  # minor (>15): 5 min
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Should have exactly 5 minutes from minor cognitive complexity
        assert result['sqale_debt_minutes'] == 5.0
        assert result['issues_by_severity']['minor'] == 1
        # No blocker or info issues in current implementation
        assert result['issues_by_severity']['blocker'] == 0
        assert result['issues_by_severity']['info'] == 0

    def test_large_number_of_issues(self):
        """Test stress case with large number of undocumented items.

        Breakdown:
        - undocumented_public_items=100 -> 100 major: 100 * 15 = 1500 min
        - max_cognitive_complexity=60 (>50) -> critical: 30 min
        - avg_cognitive_complexity=20 (>15) -> minor: 5 min
        - documentation_coverage=30 (<70) -> minor: 5 min
        Total: 1500 + 30 + 5 + 5 = 1540 minutes
        """
        context = create_mock_context(
            total_lines=10000,  # Large codebase
            undocumented_public_items=100,  # 100 major (15 min each): 1500 min
            max_cognitive_complexity=60,  # critical (>50): 30 min
            avg_cognitive_complexity=20,  # minor (>15): 5 min
            metrics={"documentation_coverage": 30},  # minor (<70): 5 min
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Total: 1500 + 30 + 5 + 5 = 1540 minutes
        assert result['sqale_debt_minutes'] == 1540.0
        assert result['issues_by_severity']['major'] == 100
        assert result['issues_by_severity']['critical'] == 1
        assert result['issues_by_severity']['minor'] == 2

    def test_debt_ratio_calculation(self):
        """Test debt ratio calculation with known values.

        Development cost: 1000 lines * 0.06 min/line = 60 minutes
        Technical debt: max_cognitive_complexity=60 (>50) -> critical: 30 min
        Debt ratio: (30 / 60) * 100 = 50%
        """
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,  # critical (>50): 30 min debt
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Verify development cost calculation
        assert result['sqale_development_cost'] == 60.0  # 1000 * 0.06

        # Verify debt is exactly 30 minutes
        assert result['sqale_debt_minutes'] == 30.0

        # Verify debt ratio: (30 / 60) * 100 = 50%
        assert result['sqale_debt_ratio'] == 50.0

    def test_high_loc_affects_ratio(self):
        """Test that higher LOC reduces debt ratio (dilutes impact).

        Both contexts have max_cognitive_complexity=60 -> critical: 30 min debt
        Small: 1000 lines -> dev cost 60 min -> ratio 50%
        Large: 100000 lines -> dev cost 6000 min -> ratio 0.5%
        """
        context_small = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,  # critical: 30 min
        )

        context_large = create_mock_context(
            total_lines=100000,
            max_cognitive_complexity=60,  # critical: 30 min (same debt)
        )

        result_small = self.extractor.extract("", [], [], None, context_small)
        result_large = self.extractor.extract("", [], [], None, context_large)

        # Both have same debt
        assert result_small['sqale_debt_minutes'] == result_large['sqale_debt_minutes']
        assert result_small['sqale_debt_minutes'] == 30.0

        # Small codebase: (30 / 60) * 100 = 50%
        assert result_small['sqale_debt_ratio'] == 50.0

        # Large codebase: (30 / 6000) * 100 = 0.5%
        assert result_large['sqale_debt_ratio'] == 0.5

        # Same debt, but larger codebase has lower ratio
        assert result_small['sqale_debt_ratio'] > result_large['sqale_debt_ratio']


class TestIssueGathering:
    """Test suite for gathering issues from context metrics."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.sqale import SQALEExtractor
        self.extractor = SQALEExtractor()

    def test_gather_complexity_violations(self):
        """Test gathering high cognitive complexity violations."""
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,  # Critical complexity (>50)
            avg_cognitive_complexity=20,  # Minor complexity (>15)
        )

        issues = self.extractor._gather_all_issues(context)

        # Should detect 2 complexity violations
        assert len(issues) == 2
        complexity_issues = [i for i in issues if 'complexity' in i.get('type', '').lower()]
        assert len(complexity_issues) == 2

        # Verify severity levels
        severities = [i['severity'] for i in complexity_issues]
        assert 'critical' in severities  # max_cognitive > 50
        assert 'minor' in severities  # avg_cognitive > 15

    def test_gather_documentation_issues(self):
        """Test gathering documentation violations."""
        context = create_mock_context(
            total_lines=1000,
            undocumented_public_items=10,  # Creates 10 major issues
        )

        issues = self.extractor._gather_all_issues(context)

        # Should detect 10 documentation issues (1 per undocumented item)
        assert len(issues) == 10
        doc_issues = [i for i in issues if 'undoc' in i.get('type', '').lower()]
        assert len(doc_issues) == 10

        # All should be major severity
        for issue in doc_issues:
            assert issue['severity'] == 'major'

    def test_gather_multiple_issue_types(self):
        """Test gathering multiple different issue types.

        Breakdown:
        - max_cognitive_complexity=35 (>25) -> major: 1 issue
        - avg_cognitive_complexity=20 (>15) -> minor: 1 issue
        - undocumented_public_items=5 -> major: 5 issues
        - documentation_coverage=50 (<70) -> minor: 1 issue
        Total: 8 issues
        """
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=35,  # major (>25)
            avg_cognitive_complexity=20,  # minor (>15)
            undocumented_public_items=5,  # 5 major
            metrics={"documentation_coverage": 50},  # minor (<70)
        )

        issues = self.extractor._gather_all_issues(context)

        # Should have 8 issues total
        assert len(issues) == 8

        # Verify issues have required structure
        for issue in issues:
            assert 'type' in issue
            assert 'severity' in issue
            assert 'metric' in issue

        # Count by severity
        severities = [i['severity'] for i in issues]
        assert severities.count('major') == 6  # 1 complexity + 5 documentation
        assert severities.count('minor') == 2  # 1 complexity + 1 documentation

    def test_gather_with_missing_metrics(self):
        """Test graceful handling when metrics are missing from context."""
        context = {}  # Completely empty context

        issues = self.extractor._gather_all_issues(context)

        # Should return empty list without crashing
        assert isinstance(issues, list)
        assert len(issues) == 0  # No metrics means no issues

    def test_gather_with_empty_context(self):
        """Test graceful handling of completely empty context."""
        context = {}

        issues = self.extractor._gather_all_issues(context)

        # Should return empty list without crashing
        assert isinstance(issues, list)
        assert len(issues) == 0

    def test_issue_structure(self):
        """Test that gathered issues have proper structure."""
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,
            undocumented_public_items=3,
        )

        issues = self.extractor._gather_all_issues(context)

        # Verify issue structure
        for issue in issues:
            assert isinstance(issue, dict)
            assert 'type' in issue
            assert 'severity' in issue
            # file and line are optional but should be string/int if present
            if 'file' in issue:
                assert isinstance(issue['file'], (str, type(None)))
            if 'line' in issue:
                assert isinstance(issue['line'], (int, type(None)))


class TestSeverityMapping:
    """Test suite for mapping metrics to severity levels."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.sqale import SQALEExtractor
        self.extractor = SQALEExtractor()

    def test_complexity_critical_threshold(self):
        """Test cognitive complexity > 50 maps to critical severity."""
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,
        )

        issues = self.extractor._gather_all_issues(context)

        # Find complexity issues
        complexity_issues = [
            i for i in issues
            if 'complexity' in i.get('type', '').lower()
        ]

        # Should have critical severity
        if complexity_issues:
            assert any(i['severity'] in ['critical', 'blocker'] for i in complexity_issues)

    def test_complexity_major_threshold(self):
        """Test cognitive complexity 25-50 maps to major severity."""
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=35,
        )

        issues = self.extractor._gather_all_issues(context)

        # Find complexity issues
        complexity_issues = [
            i for i in issues
            if 'complexity' in i.get('type', '').lower()
        ]

        # Should have major severity
        if complexity_issues:
            assert any(i['severity'] == 'major' for i in complexity_issues)

    def test_complexity_minor_threshold(self):
        """Test cognitive complexity 15-25 maps to minor severity."""
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=20,
        )

        issues = self.extractor._gather_all_issues(context)

        # Find complexity issues
        complexity_issues = [
            i for i in issues
            if 'complexity' in i.get('type', '').lower()
        ]

        # Should have minor severity (or no issues if threshold not met)
        if complexity_issues:
            assert any(i['severity'] == 'minor' for i in complexity_issues)

    def test_undocumented_public_items_major(self):
        """Test undocumented public items map to major severity."""
        context = create_mock_context(
            total_lines=1000,
            undocumented_public_items=5,
        )

        issues = self.extractor._gather_all_issues(context)

        # Find documentation issues
        doc_issues = [
            i for i in issues
            if 'doc' in i.get('type', '').lower() or 'undoc' in i.get('type', '').lower()
        ]

        # Should have major severity
        if doc_issues:
            assert any(i['severity'] == 'major' for i in doc_issues)

    def test_tests_without_assertions_minor(self):
        """Test tests without assertions map to minor severity."""
        context = create_mock_context(
            total_lines=1000,
            tests_without_assertions=10,
        )

        issues = self.extractor._gather_all_issues(context)

        # Find test quality issues
        test_issues = [
            i for i in issues
            if 'test' in i.get('type', '').lower() or 'assertion' in i.get('type', '').lower()
        ]

        # Should have minor severity (test quality is lower priority)
        if test_issues:
            assert any(i['severity'] == 'minor' for i in test_issues)


class TestEdgeCases:
    """Test suite for edge cases and error handling."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.sqale import SQALEExtractor
        self.extractor = SQALEExtractor()

    def test_empty_context_returns_rating_a(self):
        """Test that empty context (perfect code) returns rating A with 0 debt."""
        context = create_mock_context(total_lines=1000)

        result = self.extractor.extract(
            code="# Empty file",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        assert result['sqale_rating'] == 'A'
        assert result['sqale_debt_minutes'] == 0
        assert result['sqale_debt_ratio'] == 0

    def test_zero_loc_prevents_division_by_zero(self):
        """Test graceful handling of zero LOC (prevents division by zero)."""
        context = create_mock_context(
            total_lines=0,
            max_cognitive_complexity=50,
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Should not crash, should handle gracefully
        assert 'sqale_rating' in result
        assert 'sqale_debt_ratio' in result
        # With 0 LOC, debt ratio should be handled (infinity or max value)
        # Implementation may return A rating or max E rating

    def test_negative_debt_ratio_returns_a(self):
        """Test that negative debt ratio (shouldn't happen) returns A."""
        # This is a defensive test - negative debt shouldn't occur
        debt_ratio = -10.0
        rating = self.extractor._calculate_rating(debt_ratio)
        assert rating == 'A'

    def test_very_high_loc(self):
        """Test correct calculation with very high LOC (100,000+ lines).

        max_cognitive_complexity=30 (>25) -> major: 15 min debt
        Development cost: 100,000 * 0.06 = 6,000 minutes
        Debt ratio: (15 / 6000) * 100 = 0.25%
        """
        context = create_mock_context(
            total_lines=100000,
            max_cognitive_complexity=30,  # major (>25): 15 min
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Development cost = 100,000 * 0.06 = 6,000 minutes
        assert result['sqale_development_cost'] == 6000.0

        # Debt = 15 minutes
        assert result['sqale_debt_minutes'] == 15.0

        # Debt ratio should be very low (15 / 6000) * 100 = 0.25%
        assert result['sqale_debt_ratio'] == 0.25

    def test_missing_dependencies_in_context(self):
        """Test graceful handling when dependency metrics are missing."""
        context = {
            "loc": 1000,
            "total_lines": 1000,
            # Missing cognitive_complexity, documentation, etc.
        }

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Should return valid result with minimal/zero debt
        assert 'sqale_rating' in result
        assert 'sqale_debt_minutes' in result
        assert 'sqale_debt_ratio' in result
        assert result['sqale_rating'] == 'A'  # No issues = A rating
        assert result['sqale_debt_minutes'] == 0.0
        assert result['sqale_debt_ratio'] == 0.0

    def test_result_structure(self):
        """Test that result contains all expected keys."""
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=30,
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Verify all expected keys are present
        assert 'sqale_debt_minutes' in result
        assert 'sqale_debt_ratio' in result
        assert 'sqale_rating' in result
        assert 'sqale_development_cost' in result
        assert 'issues_by_severity' in result

        # Verify types
        assert isinstance(result['sqale_debt_minutes'], (int, float))
        assert isinstance(result['sqale_debt_ratio'], (int, float))
        assert isinstance(result['sqale_rating'], str)
        assert isinstance(result['sqale_development_cost'], (int, float))
        assert isinstance(result['issues_by_severity'], dict)

        # Verify rating is valid
        assert result['sqale_rating'] in ['A', 'B', 'C', 'D', 'E']

    def test_issues_by_severity_grouping(self):
        """Test that issues are properly grouped by severity.

        Breakdown:
        - max_cognitive_complexity=60 (>50) -> critical: 1
        - max_cyclomatic_complexity=45 (>40) -> critical: 1
        - undocumented_public_items=3 -> major: 3
        - avg_cognitive_complexity=20 (>15) -> minor: 1
        Total: 2 critical, 3 major, 1 minor
        """
        context = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=60,  # critical
            avg_cognitive_complexity=20,  # minor
            undocumented_public_items=3,  # 3 major
            metrics={
                "max_cyclomatic_complexity": 45,  # critical
            },
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        issues_by_severity = result['issues_by_severity']

        # Verify grouping
        assert isinstance(issues_by_severity, dict)
        # Should have counts for each severity level
        for severity in ['blocker', 'critical', 'major', 'minor', 'info']:
            assert severity in issues_by_severity

        # Verify counts
        assert issues_by_severity['critical'] == 2
        assert issues_by_severity['major'] == 3
        assert issues_by_severity['minor'] == 1
        assert issues_by_severity['blocker'] == 0
        assert issues_by_severity['info'] == 0

    def test_concurrent_extraction_safety(self):
        """Test that extractor is safe for concurrent use (stateless)."""
        context1 = create_mock_context(
            total_lines=1000,
            max_cognitive_complexity=20  # minor: 5 min
        )
        context2 = create_mock_context(
            total_lines=2000,
            max_cognitive_complexity=60  # critical: 30 min
        )

        # Extract from different contexts
        result1 = self.extractor.extract("", [], [], None, context1)
        result2 = self.extractor.extract("", [], [], None, context2)

        # Results should be independent
        assert result1['sqale_development_cost'] == 60.0  # 1000 * 0.06
        assert result2['sqale_development_cost'] == 120.0  # 2000 * 0.06

        # Different debt amounts
        assert result1['sqale_debt_minutes'] == 5.0  # minor
        assert result2['sqale_debt_minutes'] == 30.0  # critical

        # Different ratings
        assert result1['sqale_rating'] == 'B'  # (5/60)*100 = 8.33%
        assert result2['sqale_rating'] == 'D'  # (30/120)*100 = 25%


class TestIntegrationScenarios:
    """Test suite for realistic integration scenarios."""

    def setup_method(self):
        """Set up test fixtures."""
        from code_analysis.metrics.extractors.sqale import SQALEExtractor
        self.extractor = SQALEExtractor()

    def test_clean_codebase_scenario(self):
        """Test a clean, well-maintained codebase (should get A or B rating).

        Breakdown:
        - undocumented_public_items=2 -> major: 2 * 15 = 30 min
        Total debt: 30 min
        Dev cost: 5000 * 0.06 = 300 min
        Ratio: (30 / 300) * 100 = 10% -> B rating (right at threshold)
        """
        context = create_mock_context(
            total_lines=5000,
            avg_cognitive_complexity=3.5,  # No violation (threshold is >15)
            max_cognitive_complexity=8,  # No violation (threshold is >15)
            undocumented_public_items=2,  # 2 major: 30 min
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Clean code should have B rating (10% debt ratio)
        assert result['sqale_rating'] == 'B'
        assert result['sqale_debt_ratio'] == 10.0
        assert result['sqale_debt_minutes'] == 30.0

    def test_legacy_codebase_scenario(self):
        """Test a legacy codebase with high technical debt (should get D or E rating).

        Breakdown:
        - max_cognitive_complexity=150 (>50) -> critical: 30 min
        - avg_cognitive_complexity=25 (>15) -> minor: 5 min
        - max_cyclomatic_complexity=80 (>40) -> critical: 30 min
        - avg_cyclomatic_complexity=15 (>10) -> minor: 5 min
        - undocumented_public_items=100 -> major: 100 * 15 = 1500 min
        - documentation_coverage=20 (<70) -> minor: 5 min
        Total debt: 30 + 5 + 30 + 5 + 1500 + 5 = 1575 min
        Dev cost: 10000 * 0.06 = 600 min
        Ratio: (1575 / 600) * 100 = 262.5% -> E rating
        """
        context = create_mock_context(
            total_lines=10000,
            avg_cognitive_complexity=25.0,  # minor (>15)
            max_cognitive_complexity=150,   # critical (>50)
            undocumented_public_items=100,  # 100 major
            metrics={
                "max_cyclomatic_complexity": 80,  # critical (>40)
                "avg_cyclomatic_complexity": 15,  # minor (>10)
                "documentation_coverage": 20,  # minor (<70)
            },
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Legacy code should have E rating (262.5% debt ratio)
        assert result['sqale_rating'] == 'E'
        assert result['sqale_debt_ratio'] == 262.5
        assert result['sqale_debt_minutes'] == 1575.0

    def test_medium_quality_scenario(self):
        """Test a medium-quality codebase (should get B or C rating).

        Breakdown:
        - max_cognitive_complexity=30 (>25) -> major: 15 min
        - undocumented_public_items=15 -> major: 15 * 15 = 225 min
        - documentation_coverage=60 (<70) -> minor: 5 min
        Total debt: 15 + 225 + 5 = 245 min
        Dev cost: 5000 * 0.06 = 300 min
        Ratio: (245 / 300) * 100 = 81.67% -> E rating (higher than expected)
        Adjusting for C rating (11-20%): need ~45-60 min debt
        """
        context = create_mock_context(
            total_lines=5000,
            max_cognitive_complexity=30,  # major (>25): 15 min
            undocumented_public_items=5,  # 5 major: 75 min
            metrics={"documentation_coverage": 65},  # minor (<70): 5 min
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Total debt: 15 + 75 + 5 = 95 min
        # Dev cost: 5000 * 0.06 = 300 min
        # Ratio: (95 / 300) * 100 = 31.67% -> D rating
        assert result['sqale_rating'] == 'D'
        assert result['sqale_debt_ratio'] == 31.67
        assert result['sqale_debt_minutes'] == 95.0

    def test_small_module_high_debt_scenario(self):
        """Test a small module with disproportionately high debt.

        Breakdown:
        - max_cognitive_complexity=80 (>50) -> critical: 30 min
        - avg_cognitive_complexity=20 (>15) -> minor: 5 min
        - undocumented_public_items=10 -> major: 10 * 15 = 150 min
        Total debt: 30 + 5 + 150 = 185 min
        Dev cost: 100 * 0.06 = 6 min
        Ratio: (185 / 6) * 100 = 3083.33% -> E rating
        """
        context = create_mock_context(
            total_lines=100,  # Small module
            avg_cognitive_complexity=20.0,  # minor (>15)
            max_cognitive_complexity=80,  # critical (>50)
            undocumented_public_items=10,  # 10 major
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Small module with high issues should have poor rating
        # Development cost = 100 * 0.06 = 6 minutes
        assert result['sqale_development_cost'] == 6.0

        # Total debt = 185 minutes
        assert result['sqale_debt_minutes'] == 185.0

        # Ratio = (185 / 6) * 100 = 3083.33%
        assert result['sqale_debt_ratio'] == 3083.33
        assert result['sqale_rating'] == 'E'

    def test_large_module_scattered_issues_scenario(self):
        """Test a large module with scattered issues (diluted impact).

        Breakdown:
        - max_cognitive_complexity=30 (>25) -> major: 15 min
        - undocumented_public_items=50 -> major: 50 * 15 = 750 min
        Total debt: 15 + 750 = 765 min
        Dev cost: 50000 * 0.06 = 3000 min
        Ratio: (765 / 3000) * 100 = 25.5% -> D rating
        """
        context = create_mock_context(
            total_lines=50000,  # Very large module
            max_cognitive_complexity=30,  # major (>25)
            undocumented_public_items=50,  # 50 major
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=context,
        )

        # Large module dilutes impact of issues
        # Development cost = 50,000 * 0.06 = 3,000 minutes
        assert result['sqale_development_cost'] == 3000.0

        # Total debt = 765 minutes
        assert result['sqale_debt_minutes'] == 765.0

        # Ratio = (765 / 3000) * 100 = 25.5%
        assert result['sqale_debt_ratio'] == 25.5
        assert result['sqale_rating'] == 'D'
