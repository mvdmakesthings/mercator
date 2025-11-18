"""
Documentation models for structured analysis results.

This module contains models for representing documentation extracted from code,
including both simple and structured documentation formats.
"""

from typing import Dict, List, Optional

from pydantic import BaseModel, Field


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
