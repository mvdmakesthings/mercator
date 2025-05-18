"""
Mercator - Code Analysis Toolkit

This package provides modular tools for analyzing source code repositories using ASTs.
It supports dependency graphs, documentation extraction, class/function extraction,
metrics, and code smell detection across multiple languages.
"""

from .config import settings
from .logging import get_logger
from .models import *
from .registry import AnalyzerRegistry
