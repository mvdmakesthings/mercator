"""
Metrics extractor registration module.

This module provides explicit registration of all built-in metric extractors.
It should be called once at application startup (via CLI) or in test setup.
"""
import logging
from typing import List, Optional

from code_analysis.metrics import MetricsRegistry
from code_analysis.metrics.protocols import MetricExtractor
from code_analysis.metrics.extractors import (
    APISurfaceExtractor,
    BehavioralAnalysisExtractor,
    CBOExtractor,
    CallGraphExtractor,
    CognitiveComplexityExtractor,
    CommentDensityExtractor,
    CyclomaticComplexityExtractor,
    DeadCodeExtractor,
    DependencyHealthExtractor,
    DocumentationExtractor,
    DuplicationExtractor,
    FanInOutExtractor,
    HalsteadExtractor,
    InheritanceExtractor,
    LCOMExtractor,
    LocExtractor,
    MethodLengthExtractor,
    ModernPatternsExtractor,
    NestingDepthExtractor,
    ReadabilityExtractor,
    RFCExtractor,
    SASTExtractor,
    SecretDetectionExtractor,
    SQALEExtractor,
    TestQualityExtractor,
    TypeSafetyExtractor,
)
from code_analysis.metrics.extractors.maintainability_index import (
    MaintainabilityIndexExtractor,
)

logger = logging.getLogger(__name__)

# Track registration state to avoid double registration
_EXTRACTORS_REGISTERED = False


def register_default_extractors(force: bool = False) -> None:
    """
    Register all built-in metric extractors with the MetricsRegistry.

    This function should be called once at application startup or in test setup.
    It registers all standard extractors in a deterministic order.

    Args:
        force: If True, clear the registry before registering. Useful for tests.
               Default: False (safe for production use).

    Example:
        >>> from code_analysis.metrics.registration import register_default_extractors
        >>> register_default_extractors()
        >>> # Now metrics can be extracted using MetricsPipeline

    Note:
        This function is idempotent - calling it multiple times without `force=True`
        will not register extractors twice.
    """
    # JUSTIFICATION: Global state required for singleton registry pattern.
    # This flag prevents duplicate registrations across module imports.
    # See CLAUDE.md section "Understanding Dead Code Warnings" for details.
    global _EXTRACTORS_REGISTERED

    if _EXTRACTORS_REGISTERED and not force:
        logger.debug("Extractors already registered, skipping registration")
        return

    if force:
        logger.debug("Force flag set, clearing registry before registration")
        MetricsRegistry.clear()

    # List of all built-in extractors in logical order
    extractors: List[MetricExtractor] = [
        # Foundational metrics
        LocExtractor(),
        CommentDensityExtractor(),
        DocumentationExtractor(),

        # Complexity metrics
        CyclomaticComplexityExtractor(),
        CognitiveComplexityExtractor(),
        NestingDepthExtractor(),
        HalsteadExtractor(),

        # Composite maintainability metric (depends on cyclomatic_complexity)
        MaintainabilityIndexExtractor(),

        # Method-level metrics
        MethodLengthExtractor(),

        # Class/OOP metrics
        CBOExtractor(),
        RFCExtractor(),
        LCOMExtractor(),
        InheritanceExtractor(),

        # Module/API metrics
        APISurfaceExtractor(),
        FanInOutExtractor(),
        CallGraphExtractor(),

        # Code quality metrics
        DuplicationExtractor(),
        DeadCodeExtractor(),
        TypeSafetyExtractor(),
        ReadabilityExtractor(),
        ModernPatternsExtractor(),

        # Dependency health metrics
        DependencyHealthExtractor(),

        # Security metrics
        SecretDetectionExtractor(),
        SASTExtractor(),

        # Test quality metrics
        TestQualityExtractor(),

        # Technical debt metrics
        SQALEExtractor(),

        # Behavioral analysis metrics (depends on cognitive complexity)
        BehavioralAnalysisExtractor(),
    ]

    # Register each extractor
    registered_count = 0
    for extractor in extractors:
        try:
            if not MetricsRegistry.has(extractor.name):
                MetricsRegistry.register(extractor)
                registered_count += 1
                logger.debug(f"Registered extractor: {extractor.name}")
            else:
                logger.debug(f"Extractor already registered: {extractor.name}")
        except (TypeError, ValueError, AttributeError) as e:
            # Catch specific errors from invalid extractor registration:
            # - TypeError: Invalid extractor type or missing required attributes
            # - ValueError: Invalid extractor name or dependencies
            # - AttributeError: Missing name or depends_on attribute
            logger.error(
                f"Failed to register extractor {extractor.name}: {e}",
                exc_info=True,
            )
            raise

    _EXTRACTORS_REGISTERED = True
    logger.info(f"Successfully registered {registered_count} metric extractors")


def is_registered() -> bool:
    """
    Check if default extractors have been registered.

    Returns:
        True if extractors are registered, False otherwise.
    """
    return _EXTRACTORS_REGISTERED


def reset_registration_state() -> None:
    """
    Reset the registration state flag.

    This is primarily for testing purposes to allow re-registration
    after clearing the registry.
    """
    # JUSTIFICATION: Global state modification needed for test isolation.
    # Allows tests to re-register extractors without affecting other tests.
    global _EXTRACTORS_REGISTERED
    _EXTRACTORS_REGISTERED = False
