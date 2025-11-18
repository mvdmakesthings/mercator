"""
Code element models for representing code structures.

This module contains models for representing code elements such as classes,
functions, fields, constants, and method parameters.
"""

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field

from .documentation import Documentation, StructuredDocumentation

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


class ClassInfo(BaseModel):
    """
    Represents a class in the code.
    """

    name: str
    doc: Optional[AnyDocumentation]
    methods: List[FunctionInfo]
    fields: Optional[List[FieldInfo]] = None
    constants: Optional[List[ConstantInfo]] = None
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
