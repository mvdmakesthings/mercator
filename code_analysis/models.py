"""
Pydantic models for structured analysis results and errors.
"""

from typing import Any, Dict, List, Optional, Union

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

    This is the simple documentation model for basic use cases.
    For structured documentation with parameters, returns, and exceptions,
    use StructuredDocumentation instead.
    """

    summary: str
    details: Optional[str] = None


class ParameterDoc(BaseModel):
    """
    Represents documentation for a single parameter.

    Used in structured documentation to provide detailed information
    about method/function parameters.

    Attributes:
        name: Parameter name
        type: Parameter type (if specified in documentation)
        description: Description of the parameter's purpose and usage
        optional: Whether the parameter is optional
        default: Default value if the parameter is optional
    """

    name: str
    type: Optional[str] = None
    description: str
    optional: bool = False
    default: Optional[str] = None


class ReturnDoc(BaseModel):
    """
    Represents documentation for a return value.

    Used in structured documentation to describe what a method/function returns.

    Attributes:
        type: Return type (if specified in documentation)
        description: Description of what is returned
    """

    type: Optional[str] = None
    description: str


class ExceptionDoc(BaseModel):
    """
    Represents documentation for an exception/error that can be thrown.

    Used in structured documentation to describe exceptions that a method/function
    may raise/throw.

    Attributes:
        type: Exception/error type (e.g., "ValueError", "IOException")
        description: Description of when and why this exception is thrown
    """

    type: str
    description: str


class StructuredDocumentation(BaseModel):
    """
    Represents rich, structured documentation extracted from code.

    This model supports detailed documentation formats including:
    - C# XML documentation (/// <summary>, <param>, <returns>, <exception>)
    - Python docstrings (Google, NumPy, reStructuredText styles)
    - JavaScript/TypeScript JSDoc/TSDoc (@param, @returns, @throws)
    - Ruby YARD (@param, @return, @raise)

    Attributes:
        summary: Short description of the code element
        details: Detailed description (long-form documentation)
        parameters: Dictionary mapping parameter names to their documentation
        returns: Documentation for the return value (if applicable)
        exceptions: List of exceptions/errors that can be thrown
        examples: List of code examples demonstrating usage
        deprecated: Deprecation message if the element is deprecated
        see_also: List of related references (classes, methods, URLs)
        notes: Additional notes or warnings
        since: Version when the element was introduced
        authors: List of authors who contributed to the element
    """

    summary: str
    details: Optional[str] = None
    parameters: Dict[str, ParameterDoc] = Field(default_factory=dict)
    returns: Optional[ReturnDoc] = None
    exceptions: List[ExceptionDoc] = Field(default_factory=list)
    examples: List[str] = Field(default_factory=list)
    deprecated: Optional[str] = None
    see_also: List[str] = Field(default_factory=list)
    notes: Optional[str] = None
    since: Optional[str] = None
    authors: List[str] = Field(default_factory=list)


# Type alias for documentation that supports both simple and structured formats
AnyDocumentation = Union[Documentation, StructuredDocumentation]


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
    doc: Optional[AnyDocumentation] = None
    access: Optional[str] = None


class FieldInfo(BaseModel):
    """
    Represents a field or property in a class.
    """

    name: str
    type: Optional[str] = None
    doc: Optional[AnyDocumentation] = None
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
    doc: Optional[AnyDocumentation]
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
    doc: Optional[AnyDocumentation] = None
    using_locations: List[Dict[str, Any]] = Field(default_factory=list)


class ClassInfo(BaseModel):
    """
    Represents a class in the code.
    """

    name: str
    doc: Optional[AnyDocumentation]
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
