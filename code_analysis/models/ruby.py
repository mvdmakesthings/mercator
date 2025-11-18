"""
Ruby-specific models for code analysis.

This module contains models specific to Ruby language features,
such as refinements and metaprogramming patterns.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from .code_elements import AnyDocumentation, FunctionInfo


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
