"""
Analysis result models for representing analysis outcomes.

This module contains models for representing the results of file and codebase analysis.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from .code_elements import ClassInfo, FunctionInfo
from .ruby import RefinementInfo


class FileAnalysisResult(BaseModel):
    """
    Represents the result of analyzing a single file.
    """

    filepath: str
    language: str
    classes: List[ClassInfo] = Field(default_factory=list)
    functions: List[FunctionInfo] = Field(default_factory=list)
    code_smells: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)
    issues: List[Dict[str, Any]] = Field(default_factory=list)
    type_info: Dict[str, Any] = Field(default_factory=dict)
    dependencies: List[str] = Field(default_factory=list)
    code_structure: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
    metaprogramming_patterns: Optional[Dict[str, Any]] = None  # Ruby-specific metaprogramming info
    refinements: List[RefinementInfo] = Field(default_factory=list)  # Ruby-specific refinements


class AnalysisSummary(BaseModel):
    """
    Summary of the analysis process.
    """

    analyzed_files: int
    failed_files: int
    errors: List[str] = Field(default_factory=list)
    results: List[FileAnalysisResult] = Field(default_factory=list)
    codebase_metrics: Dict[str, Any] = Field(default_factory=dict)

    # Source filtering information (v2.0+)
    total_files_excluded: int = 0
    excluded_directories: Dict[str, int] = Field(default_factory=dict)
    filtering_enabled: bool = True
    filtering_preset: str = 'balanced'
