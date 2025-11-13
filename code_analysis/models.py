"""
Pydantic models for structured analysis results and errors.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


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


class MethodParameter(BaseModel):
    """
    Represents a parameter in a method.
    """

    name: str
    type: Optional[str] = None
    default: Optional[str] = None


class ConstantInfo(BaseModel):
    """
    Represents a constant in a class or module.
    """

    name: str
    value: Optional[str] = None
    type: Optional[str] = None
    doc: Optional[Documentation] = None
    access: Optional[str] = None


class FieldInfo(BaseModel):
    """
    Represents a field or property in a class.
    """

    name: str
    type: Optional[str] = None
    doc: Optional[Documentation] = None
    access: Optional[str] = None
    is_property: bool = False
    is_static: bool = False
    is_const: bool = False
    attributes: Optional[List[str]] = None
    default: Optional[str] = None


class FunctionInfo(BaseModel):
    """
    Represents a function or method in the code.
    """

    name: str
    signature: str
    doc: Optional[Documentation]
    metrics: Optional[Dict[str, Any]]
    access: Optional[str] = None
    return_type: Optional[str] = None
    parameters: Optional[List[MethodParameter]] = None
    attributes: Optional[List[str]] = None
    is_static: bool = False
    is_abstract: bool = False
    is_async: bool = False
    is_virtual: bool = False
    is_override: bool = False


class RefinementInfo(BaseModel):
    """
    Represents a Ruby refinement block.

    Refinements provide a way to extend classes in a controlled and scoped manner.
    They are only active in the lexical scope where they are activated with 'using'.

    Attributes:
        name: Module name containing the refinement
        refined_class: The class being refined (extended)
        methods: List of methods added by the refinement
        location: Optional location information (line, column)
        doc: Optional documentation
        using_locations: List of locations where refinement is activated with 'using'
    """

    name: str
    refined_class: str
    methods: List[FunctionInfo] = Field(default_factory=list)
    location: Optional[Dict[str, Any]] = None
    doc: Optional[Documentation] = None
    using_locations: List[Dict[str, Any]] = Field(default_factory=list)


class ClassInfo(BaseModel):
    """
    Represents a class in the code.
    """

    name: str
    doc: Optional[Documentation]
    methods: List[FunctionInfo]
    fields: Optional[List[FieldInfo]] = None
    constants: Optional[List["ConstantInfo"]] = None
    bases: Optional[List[str]] = None  # List of base class names
    namespace: Optional[str] = None  # Namespace for the class
    kind: Optional[str] = None  # class, interface, struct, enum
    attributes: Optional[List[str]] = None
    access: Optional[str] = None
    is_abstract: bool = False
    is_static: bool = False
    is_sealed: bool = False
    is_partial: bool = False
    generics: Optional[List[str]] = None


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
    refinements: List["RefinementInfo"] = Field(default_factory=list)  # Ruby-specific refinements


class AnalysisSummary(BaseModel):
    """
    Summary of the analysis process.
    """

    analyzed_files: int
    failed_files: int
    errors: List[str] = Field(default_factory=list)
    results: List[FileAnalysisResult] = Field(default_factory=list)
    codebase_metrics: Dict[str, Any] = Field(default_factory=dict)
