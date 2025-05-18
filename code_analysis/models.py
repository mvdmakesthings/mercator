"""
Pydantic models for structured analysis results and errors.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Dependency(BaseModel):
    """
    Represents a dependency in the analyzed code.
    """
    name: str
    type: str  # e.g., "internal", "external"
    resolved: bool = False
    details: Optional[Dict[str, Any]] = None

class Documentation(BaseModel):
    """
    Represents extracted documentation from code.
    """
    summary: str
    details: Optional[str] = None

class FunctionInfo(BaseModel):
    """
    Represents a function or method in the code.
    """
    name: str
    signature: str
    doc: Optional[Documentation]
    metrics: Optional[Dict[str, Any]]

class ClassInfo(BaseModel):
    """
    Represents a class in the code.
    """
    name: str
    doc: Optional[Documentation]
    methods: List[FunctionInfo]

class FileAnalysisResult(BaseModel):
    """
    Represents the result of analyzing a single file.
    """
    filepath: str
    language: str
    dependencies: List[Dependency] = []
    classes: List[ClassInfo] = []
    functions: List[FunctionInfo] = []
    metrics: Dict[str, Any] = {}
    code_smells: List[str] = []
    errors: List[str] = []

class AnalysisSummary(BaseModel):
    """
    Summary of the analysis process.
    """
    analyzed_files: int
    failed_files: int
    errors: List[str]
