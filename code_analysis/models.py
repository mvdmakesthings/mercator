from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Dependency(BaseModel):
    name: str
    type: str  # e.g., "internal", "external"
    resolved: bool = False
    details: Optional[Dict[str, Any]] = None

class Documentation(BaseModel):
    summary: str
    details: Optional[str] = None

class FunctionInfo(BaseModel):
    name: str
    signature: str
    doc: Optional[Documentation]
    metrics: Optional[Dict[str, Any]]

class ClassInfo(BaseModel):
    name: str
    doc: Optional[Documentation]
    methods: List[FunctionInfo]

class FileAnalysisResult(BaseModel):
    filepath: str
    language: str
    dependencies: List[Dependency] = []
    classes: List[ClassInfo] = []
    functions: List[FunctionInfo] = []
    metrics: Dict[str, Any] = {}
    code_smells: List[str] = []
    errors: List[str] = []

class AnalysisSummary(BaseModel):
    analyzed_files: int
    failed_files: int
    errors: List[str]
