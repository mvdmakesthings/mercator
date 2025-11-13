"""
Language-specific models package for Mercator code analysis toolkit.

This package contains Pydantic models that extend the base models
to support language-specific features and constructs.

Note: Base models are in code_analysis.models (the models.py file).
      This package directory contains language-specific extensions.
"""

from code_analysis.language_models.typescript_models import (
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

__all__ = [
    "TypeParameter",
    "TypeScriptFieldInfo",
    "TypeScriptMethodInfo",
    "TypeScriptClassInfo",
    "InterfaceInfo",
    "TypeAliasInfo",
    "EnumInfo",
    "NamespaceInfo",
    "TypeScriptFileAnalysisResult",
]
