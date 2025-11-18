"""
TypeScript specific code smell detector.

TypeScript uses the same detector as JavaScript since they share similar syntax
and code smell patterns. This module re-exports the JavaScript detector for clarity.
"""

from __future__ import annotations

from .javascript_smells import JavaScriptTypeScriptSmellDetector

# TypeScript uses the same detector as JavaScript
TypeScriptSmellDetector = JavaScriptTypeScriptSmellDetector

__all__ = ['TypeScriptSmellDetector', 'JavaScriptTypeScriptSmellDetector']
