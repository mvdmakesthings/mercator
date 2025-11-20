"""
TypeScript-specific Pydantic models for code analysis.

This module extends the base models from code_analysis.models to support
TypeScript-specific features including generics, interfaces, type parameters,
and TypeScript modifiers like readonly, abstract, and override.

Models Overview:
    - TypeParameter: Generic type parameters (T, K extends Base, etc.)
    - TypeScriptFieldInfo: Fields with readonly, optional, and type AST
    - TypeScriptMethodInfo: Methods with abstract, override, async
    - TypeScriptClassInfo: Classes with generics and implements
    - InterfaceInfo: Interface definitions with signatures
    - TypeAliasInfo: Type alias definitions
    - EnumInfo: Enum definitions
    - NamespaceInfo: Namespace/module definitions
    - TypeScriptFileAnalysisResult: Complete file analysis result

Usage Example:
    ```python
    from code_analysis.models.typescript import (
        TypeParameter,
        TypeScriptClassInfo,
        TypeScriptMethodInfo,
        InterfaceInfo
    )

    # Define a generic type parameter
    type_param = TypeParameter(
        name='T',
        constraint={'type': 'reference', 'name': 'Base'}
    )

    # Create a TypeScript class with generics
    ts_class = TypeScriptClassInfo(
        name='Repository',
        type_parameters=[type_param],
        implements=['IRepository<T>'],
        is_abstract=True,
        namespace='Data',
        methods=[
            TypeScriptMethodInfo(
                name='findById',
                signature='findById(id: string): Promise<T | null>',
                is_async=True,
                return_type='Promise<T | null>'
            )
        ]
    )

    # Serialize to JSON
    json_output = ts_class.model_dump_json(indent=2)

    # Deserialize from JSON
    restored = TypeScriptClassInfo.model_validate_json(json_output)
    ```

Inheritance Hierarchy:
    - TypeScriptFieldInfo -> FieldInfo (from base models)
    - TypeScriptMethodInfo -> FunctionInfo (from base models)
    - TypeScriptClassInfo -> ClassInfo (from base models)
    - Other models inherit from BaseModel directly

Note:
    All models support full JSON serialization/deserialization and include
    comprehensive field descriptions via Pydantic Field descriptors.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from code_analysis.models import (
    ClassInfo,
    Documentation,
    FieldInfo,
    FunctionInfo,
)


class TypeParameter(BaseModel):
    """
    Represents a generic type parameter in TypeScript.

    Examples:
        - T
        - T extends Base
        - T extends Base = DefaultType
        - K extends keyof T
    """

    name: str = Field(
        ...,
        description="The name of the type parameter (e.g., 'T', 'K', 'V')"
    )
    constraint: Optional[Dict[str, Any]] = Field(
        None,
        description="Full AST representation of the type constraint (e.g., 'extends Base')"
    )
    default: Optional[Dict[str, Any]] = Field(
        None,
        description="Full AST representation of the default type if provided"
    )


class TypeScriptFieldInfo(FieldInfo):
    """
    Represents a field or property in a TypeScript class.

    Extends the base FieldInfo model with TypeScript-specific features
    like readonly, optional properties, and full type AST.
    """

    is_readonly: bool = Field(
        default=False,
        description="Whether the field has the 'readonly' modifier"
    )
    is_optional: bool = Field(
        default=False,
        description="Whether the field is an optional property (marked with '?')"
    )
    type_ast: Optional[Dict[str, Any]] = Field(
        None,
        description="Full AST representation of the field's type annotation"
    )


class TypeScriptMethodInfo(FunctionInfo):
    """
    Represents a method in a TypeScript class.

    Extends the base FunctionInfo model with TypeScript-specific modifiers
    and type information.
    """

    is_abstract: bool = Field(
        default=False,
        description="Whether the method has the 'abstract' modifier"
    )
    is_override: bool = Field(
        default=False,
        description="Whether the method has the 'override' modifier"
    )
    is_readonly: bool = Field(
        default=False,
        description="Whether the method is a readonly accessor (getter without setter)"
    )
    return_type_ast: Optional[Dict[str, Any]] = Field(
        None,
        description="Full AST representation of the method's return type"
    )


class TypeScriptClassInfo(ClassInfo):
    """
    Represents a class in TypeScript code.

    Extends the base ClassInfo model with TypeScript-specific features
    including generic type parameters, interface implementations, and
    TypeScript modifiers.
    """

    type_parameters: List[TypeParameter] = Field(
        default_factory=list,
        description="Generic type parameters for the class (e.g., <T, K extends Base>)"
    )
    implements: List[str] = Field(
        default_factory=list,
        description="List of interface names that this class implements"
    )
    is_abstract: bool = Field(
        default=False,
        description="Whether the class has the 'abstract' modifier"
    )
    namespace: Optional[str] = Field(
        default=None,
        description="Namespace context for the class (e.g., 'MyNamespace.SubNamespace')"
    )

    # Override methods field to use TypeScript-specific method info
    methods: list[TypeScriptMethodInfo] = Field(  # type: ignore[assignment]
        default_factory=list,
        description="Methods defined in the class"
    )

    # Override fields to use TypeScript-specific field info
    fields: Optional[list[TypeScriptFieldInfo]] = Field(  # type: ignore[assignment]
        default_factory=list,
        description="Fields and properties defined in the class"
    )


class InterfaceInfo(BaseModel):
    """
    Represents an interface in TypeScript code.

    Interfaces are distinct from classes in TypeScript and define
    structural contracts without implementation details.
    """

    name: str = Field(
        ...,
        description="The name of the interface"
    )
    type_parameters: List[TypeParameter] = Field(
        default_factory=list,
        description="Generic type parameters for the interface (e.g., <T, K extends keyof T>)"
    )
    extends: List[str] = Field(
        default_factory=list,
        description="List of interface names that this interface extends"
    )
    method_signatures: List[TypeScriptMethodInfo] = Field(
        default_factory=list,
        description="Method signatures defined in the interface (without implementations)"
    )
    property_signatures: List[TypeScriptFieldInfo] = Field(
        default_factory=list,
        description="Property signatures defined in the interface"
    )
    index_signatures: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Index signatures (e.g., [key: string]: Type)"
    )
    call_signatures: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Call signatures (e.g., (args): ReturnType) for callable interfaces"
    )
    namespace: Optional[str] = Field(
        None,
        description="Namespace context for the interface"
    )
    documentation: Optional[Documentation] = Field(
        None,
        description="Extracted documentation for the interface"
    )


class TypeAliasInfo(BaseModel):
    """
    Represents a type alias in TypeScript code.

    Type aliases create new names for types using the 'type' keyword.
    """

    name: str = Field(
        ...,
        description="The name of the type alias"
    )
    type_parameters: List[TypeParameter] = Field(
        default_factory=list,
        description="Generic type parameters for the type alias"
    )
    type_ast: Dict[str, Any] = Field(
        ...,
        description="Full AST representation of the aliased type"
    )
    namespace: Optional[str] = Field(
        None,
        description="Namespace context for the type alias"
    )
    documentation: Optional[Documentation] = Field(
        None,
        description="Extracted documentation for the type alias"
    )


class EnumInfo(BaseModel):
    """
    Represents an enum in TypeScript code.

    Enums allow defining a set of named constants with numeric or string values.
    """

    name: str = Field(
        ...,
        description="The name of the enum"
    )
    members: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of enum members with their names and values"
    )
    is_const: bool = Field(
        default=False,
        description="Whether this is a const enum"
    )
    namespace: Optional[str] = Field(
        None,
        description="Namespace context for the enum"
    )
    documentation: Optional[Documentation] = Field(
        None,
        description="Extracted documentation for the enum"
    )


class NamespaceInfo(BaseModel):
    """
    Represents a namespace (or module) in TypeScript code.

    Namespaces organize code into logical groups and prevent name collisions.
    """

    name: str = Field(
        ...,
        description="The name of the namespace"
    )
    classes: List[TypeScriptClassInfo] = Field(
        default_factory=list,
        description="Classes defined in the namespace"
    )
    interfaces: List[InterfaceInfo] = Field(
        default_factory=list,
        description="Interfaces defined in the namespace"
    )
    functions: List[TypeScriptMethodInfo] = Field(
        default_factory=list,
        description="Functions defined in the namespace"
    )
    type_aliases: List[TypeAliasInfo] = Field(
        default_factory=list,
        description="Type aliases defined in the namespace"
    )
    enums: List[EnumInfo] = Field(
        default_factory=list,
        description="Enums defined in the namespace"
    )
    nested_namespaces: List["NamespaceInfo"] = Field(
        default_factory=list,
        description="Nested namespaces defined within this namespace"
    )
    parent_namespace: Optional[str] = Field(
        None,
        description="Parent namespace path (e.g., 'Outer.Inner')"
    )
    documentation: Optional[Documentation] = Field(
        None,
        description="Extracted documentation for the namespace"
    )


class TypeScriptFileAnalysisResult(BaseModel):
    """
    Represents the result of analyzing a single TypeScript file.

    Extends the concept of FileAnalysisResult with TypeScript-specific
    constructs like interfaces, type aliases, and namespaces.
    """

    filepath: str = Field(
        ...,
        description="Path to the analyzed TypeScript file"
    )
    language: str = Field(
        default="typescript",
        description="Language identifier (should be 'typescript')"
    )
    classes: List[TypeScriptClassInfo] = Field(
        default_factory=list,
        description="Classes defined in the file"
    )
    interfaces: List[InterfaceInfo] = Field(
        default_factory=list,
        description="Interfaces defined in the file"
    )
    functions: List[TypeScriptMethodInfo] = Field(
        default_factory=list,
        description="Top-level functions defined in the file"
    )
    type_aliases: List[TypeAliasInfo] = Field(
        default_factory=list,
        description="Type aliases defined in the file"
    )
    enums: List[EnumInfo] = Field(
        default_factory=list,
        description="Enums defined in the file"
    )
    namespaces: List[NamespaceInfo] = Field(
        default_factory=list,
        description="Namespaces defined in the file"
    )
    imports: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Import statements with module specifiers and imported names"
    )
    exports: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Export statements with exported names and types"
    )
    code_smells: List[str] = Field(
        default_factory=list,
        description="Detected code smells in the file"
    )
    metrics: Dict[str, Any] = Field(
        default_factory=dict,
        description="Calculated metrics for the file"
    )
    issues: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Issues found during analysis"
    )
    type_info: Dict[str, Any] = Field(
        default_factory=dict,
        description="Type information extracted from the file"
    )
    dependencies: List[str] = Field(
        default_factory=list,
        description="List of dependencies (internal and external)"
    )
    code_structure: Dict[str, Any] = Field(
        default_factory=dict,
        description="Structural information about the code"
    )
    errors: List[str] = Field(
        default_factory=list,
        description="Errors encountered during analysis"
    )


# Enable forward references for recursive models
NamespaceInfo.model_rebuild()
