"""
Pydantic models for structured analysis results and errors.

This package provides models for representing code structures, documentation,
dependencies, and analysis results. All models are re-exported from this
module for backwards compatibility with the original models.py file.
"""

# Documentation models
from .documentation import (
    Documentation,
    ExceptionDoc,
    ParameterDoc,
    ReturnDoc,
    StructuredDocumentation,
)

# Dependency models
from .dependencies import Dependency

# Code element models
from .code_elements import (
    AnyDocumentation,
    ClassInfo,
    ConstantInfo,
    FieldInfo,
    FunctionInfo,
    MethodParameter,
)

# Ruby-specific models
from .ruby import RefinementInfo

# Result models
from .results import AnalysisSummary, FileAnalysisResult

# Re-export all models for backwards compatibility
__all__ = [
    # Documentation models
    "Documentation",
    "ParameterDoc",
    "ReturnDoc",
    "ExceptionDoc",
    "StructuredDocumentation",
    "AnyDocumentation",
    # Dependency models
    "Dependency",
    # Code element models
    "MethodParameter",
    "ConstantInfo",
    "FieldInfo",
    "FunctionInfo",
    "ClassInfo",
    # Ruby-specific models
    "RefinementInfo",
    # Result models
    "FileAnalysisResult",
    "AnalysisSummary",
]
