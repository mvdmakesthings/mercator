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

# Code import models (formerly dependencies)
from .code_imports import CodeImport

# Backward compatibility - deprecated alias
Dependency = CodeImport  # Deprecated: use CodeImport for code-level imports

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

# TypeScript-specific models
from .typescript import (
    EnumInfo,
    InterfaceInfo,
    NamespaceInfo,
    TypeAliasInfo,
    TypeParameter,
    TypeScriptClassInfo,
    TypeScriptFieldInfo,
    TypeScriptFileAnalysisResult,
    TypeScriptMethodInfo,
)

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
    # Code import models
    "CodeImport",
    "Dependency",  # Deprecated: use CodeImport
    # Code element models
    "MethodParameter",
    "ConstantInfo",
    "FieldInfo",
    "FunctionInfo",
    "ClassInfo",
    # Ruby-specific models
    "RefinementInfo",
    # TypeScript-specific models
    "TypeParameter",
    "TypeScriptFieldInfo",
    "TypeScriptMethodInfo",
    "TypeScriptClassInfo",
    "InterfaceInfo",
    "TypeAliasInfo",
    "EnumInfo",
    "NamespaceInfo",
    "TypeScriptFileAnalysisResult",
    # Result models
    "FileAnalysisResult",
    "AnalysisSummary",
]
