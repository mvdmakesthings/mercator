"""
Dependency models for code analysis.

This module contains models for representing dependencies in analyzed code.
"""

from typing import Any, Dict, Optional

from pydantic import BaseModel


class Dependency(BaseModel):
    """
    Represents a dependency in the analyzed code.
    """

    name: str
    type: str  # e.g., "internal", "external"
    resolved: bool = False
    details: Optional[Dict[str, Any]] = None
