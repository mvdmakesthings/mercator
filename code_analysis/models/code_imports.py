"""
Code import models for code analysis.

This module contains models for representing code imports and dependencies
in analyzed code (e.g., using directives, require statements, base classes).

Note: This is distinct from package dependencies (PyPI, npm, RubyGems) which
are represented by code_analysis.dependency.models.Dependency.
"""

from typing import Any, Dict, Optional

from pydantic import BaseModel


class CodeImport(BaseModel):
    """
    Represents a code import or dependency in the analyzed code.

    This model represents code-level imports and dependencies such as:
    - C# using directives (using System.Collections.Generic)
    - Python import statements (import numpy)
    - JavaScript import statements (import React from 'react')
    - Base class/interface inheritance
    - Module includes/extends

    For package-level dependencies (PyPI, npm, RubyGems), see
    code_analysis.dependency.models.Dependency instead.
    """

    name: str
    type: str  # e.g., "internal", "external", "using", "require", "base", "mixin"
    resolved: bool = False
    details: Optional[Dict[str, Any]] = None
