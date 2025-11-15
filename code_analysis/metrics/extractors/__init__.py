"""
Metric extractors for the Mercator metrics system.

This package contains all metric extractor implementations.
Each extractor implements the MetricExtractor protocol.

All extractors have been successfully migrated to the v2.0 architecture:
- LocExtractor: Lines of code metrics
- CyclomaticComplexityExtractor: Cyclomatic complexity metrics
- CognitiveComplexityExtractor: Cognitive complexity metrics (SonarSource standard)
- MaintainabilityIndexExtractor: Maintainability index metric
- MethodLengthExtractor: Method length metrics
- CommentDensityExtractor: Comment density metrics
- APISurfaceExtractor: API surface area metrics
- NestingDepthExtractor: Nesting depth metrics
- CBOExtractor: Coupling between objects metrics
- RFCExtractor: Response for class metrics
- LCOMExtractor: Lack of cohesion of methods metrics
- InheritanceExtractor: Inheritance depth metrics
- HalsteadExtractor: Halstead complexity metrics
- CallGraphExtractor: Call graph infrastructure for reachability analysis
- FanInOutExtractor: Fan-in and fan-out metrics
- DuplicationExtractor: Code duplication metrics
- DeadCodeExtractor: Dead code detection metrics
- DocumentationExtractor: Documentation coverage and completeness metrics
- TypeSafetyExtractor: Type safety coverage metrics
- ReadabilityExtractor: Code readability metrics
- ModernPatternsExtractor: Modern pattern usage metrics
- SecretDetectionExtractor: Hardcoded secret detection metrics
- TestQualityExtractor: Test quality and smell detection metrics
- SQALEExtractor: Technical debt rating and remediation metrics
- BehavioralAnalysisExtractor: Git history-based behavioral metrics (churn, hotspots)
- SASTExtractor: SAST (Static Application Security Testing) metrics via Bandit and ESLint

Total: 26 extractors providing 80+ metrics (100% complete)
"""

from code_analysis.metrics.extractors.api_surface import APISurfaceExtractor
from code_analysis.metrics.extractors.behavioral import BehavioralAnalysisExtractor
from code_analysis.metrics.extractors.call_graph import CallGraphExtractor
from code_analysis.metrics.extractors.cbo import CBOExtractor
from code_analysis.metrics.extractors.comment_density import CommentDensityExtractor
from code_analysis.metrics.extractors.cognitive import CognitiveComplexityExtractor
from code_analysis.metrics.extractors.cyclomatic import CyclomaticComplexityExtractor
from code_analysis.metrics.extractors.dead_code import DeadCodeExtractor
from code_analysis.metrics.extractors.dependency_health import DependencyHealthExtractor
from code_analysis.metrics.extractors.documentation import DocumentationExtractor
from code_analysis.metrics.extractors.duplication import DuplicationExtractor
from code_analysis.metrics.extractors.fan_in_out import FanInOutExtractor
from code_analysis.metrics.extractors.halstead import HalsteadExtractor
from code_analysis.metrics.extractors.inheritance import InheritanceExtractor
from code_analysis.metrics.extractors.lcom import LCOMExtractor
from code_analysis.metrics.extractors.loc import LocExtractor
from code_analysis.metrics.extractors.maintainability_index import MaintainabilityIndexExtractor
from code_analysis.metrics.extractors.method_length import MethodLengthExtractor
from code_analysis.metrics.extractors.modern_patterns import ModernPatternsExtractor
from code_analysis.metrics.extractors.nesting_depth import NestingDepthExtractor
from code_analysis.metrics.extractors.readability import ReadabilityExtractor
from code_analysis.metrics.extractors.rfc import RFCExtractor
from code_analysis.metrics.extractors.sast import SASTExtractor
from code_analysis.metrics.extractors.secret_detection import SecretDetectionExtractor
from code_analysis.metrics.extractors.sqale import SQALEExtractor
from code_analysis.metrics.extractors.test_quality import TestQualityExtractor
from code_analysis.metrics.extractors.type_safety import TypeSafetyExtractor

__all__ = [
    "LocExtractor",
    "CyclomaticComplexityExtractor",
    "CognitiveComplexityExtractor",
    "MaintainabilityIndexExtractor",
    "MethodLengthExtractor",
    "CommentDensityExtractor",
    "APISurfaceExtractor",
    "NestingDepthExtractor",
    "CBOExtractor",
    "RFCExtractor",
    "LCOMExtractor",
    "InheritanceExtractor",
    "HalsteadExtractor",
    "CallGraphExtractor",
    "FanInOutExtractor",
    "DuplicationExtractor",
    "DeadCodeExtractor",
    "DependencyHealthExtractor",
    "DocumentationExtractor",
    "TypeSafetyExtractor",
    "ReadabilityExtractor",
    "ModernPatternsExtractor",
    "SecretDetectionExtractor",
    "SASTExtractor",
    "SQALEExtractor",
    "TestQualityExtractor",
    "BehavioralAnalysisExtractor",
]
