# pylint: disable=line-too-long
"""
Metrics calculation utilities for code analysis.
"""
import re
import logging
from typing import Optional

from code_analysis.extractors.metrics_extractor.rfc import calculate_rfc_metrics
from code_analysis.extractors.metrics_extractor.fan import calculate_fan_in_out_metrics
from code_analysis.extractors.metrics_extractor.comment_density import calculate_comment_density_metrics
from code_analysis.extractors.metrics_extractor.duplication import calculate_duplication_metrics
from code_analysis.extractors.metrics_extractor.nesting_depth import calculate_nesting_depth
from code_analysis.extractors.metrics_extractor.dead_code import calculate_dead_code_metrics
from code_analysis.extractors.metrics_extractor.api_surface import calculate_api_surface_area_metrics
from code_analysis.extractors.metrics_extractor.cyclomatic import calculate_cyclomatic_complexity_metrics
from code_analysis.extractors.metrics_extractor.loc import calculate_loc_metrics
from code_analysis.extractors.metrics_extractor.method_length import calculate_method_length_metrics
from code_analysis.extractors.metrics_extractor.halstead import calculate_halstead_metrics
from code_analysis.extractors.metrics_extractor.inheritance import calculate_inheritance_metrics
from code_analysis.extractors.metrics_extractor.cbo import calculate_cbo_metrics
from code_analysis.extractors.metrics_extractor.lcom import calculate_lcom_metrics
from code_analysis.extractors.metrics_extractor.churn import calculate_code_churn_metrics
from code_analysis.extractors.metrics_extractor.maintainability_index import calculate_maintainability_index
from code_analysis.extractors.metrics_extractor.ast_based_metrics import ASTMetricsExtractor

def _get_class_names(code: str):
    class_names = set()
    class_pattern = re.compile(r'class\s+(\w+)')
    for match in class_pattern.finditer(code):
        class_names.add(match.group(1))
    return class_names

def _get_file_language(file_path: Optional[str]) -> str:
    """Detect language from file path or return 'unknown'"""
    if not file_path:
        return "unknown"
    
    ext = file_path.lower().split('.')[-1]
    if ext == "py":
        return "python"
    elif ext == "cs":
        return "csharp"
    elif ext in ("js", "jsx"):
        return "javascript"
    elif ext in ("ts", "tsx"):
        return "typescript"
    elif ext == "rb":
        return "ruby"
    return "unknown"

# amazonq-ignore-next-line
def calculate_metrics(code: str, file_path: Optional[str] = None):
    """
    Calculate code metrics such as cyclomatic complexity and maintainability index.
    Also computes Halstead, inheritance, CBO, and LCOM metrics.
    Returns a dictionary of metrics.
    
    Args:
        code: Source code as string
        file_path: Optional path to the source file (used for language detection)
    """
    if not isinstance(code, str) or not code.strip():
        raise ValueError("Invalid input: 'code' must be a non-empty string.")
    
    class_names = _get_class_names(code)
    metrics = {}
    
    # Try to use AST-based metrics when possible
    language = _get_file_language(file_path)
    use_ast = language in ("python", "csharp", "javascript", "typescript")
    
    if use_ast:
        try:
            ast_extractor = ASTMetricsExtractor(code, language)
            # AST-based metrics
            ast_metrics = {}
            
            # API Surface Area
            ast_metrics.update(ast_extractor.calculate_api_surface_area())
            
            # Method Length
            ast_metrics.update(ast_extractor.calculate_method_length())
            
            # Cyclomatic Complexity
            ast_metrics.update(ast_extractor.calculate_cyclomatic_complexity())
            
            # Nesting Depth
            ast_metrics.update(ast_extractor.calculate_nesting_depth())
            
            # Dead Code
            ast_metrics.update(ast_extractor.calculate_dead_code())
            
            # Update metrics with AST-based calculations
            metrics.update(ast_metrics)
            
            # Log successful AST-based metrics calculation
            logging.info("Used AST-based metrics for %s", file_path or 'unknown file')
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            # If AST-based metrics fail, fall back to regex-based ones
            logging.warning("AST-based metrics failed for %s: %s. Falling back to regex.", 
                          file_path or 'unknown file', str(e))
            use_ast = False
    
    # Fill in metrics that were not calculated with AST or if AST failed
    if not use_ast or "cyclomatic_complexity_per_class" not in metrics:
        metrics.update(calculate_cyclomatic_complexity_metrics(code, class_names))
    
    if not use_ast or "max_nesting_depth" not in metrics:
        metrics.update(calculate_nesting_depth(code, class_names))
    
    if not use_ast or "dead_code_lines" not in metrics:
        metrics.update(calculate_dead_code_metrics(code, class_names))
    
    if not use_ast or "api_surface_area_per_class" not in metrics:
        metrics.update(calculate_api_surface_area_metrics(code, class_names))
    
    if not use_ast or "max_method_length" not in metrics:
        metrics.update(calculate_method_length_metrics(code, class_names))
    
    # Always calculate these metrics with regex methods
    metrics.update(calculate_inheritance_metrics(code))
    metrics.update(calculate_cbo_metrics(code, class_names))
    metrics.update(calculate_lcom_metrics(code, class_names))
    metrics.update(calculate_rfc_metrics(code, class_names))
    metrics.update(calculate_fan_in_out_metrics(code, class_names))
    metrics.update(calculate_comment_density_metrics(code))
    metrics.update(calculate_duplication_metrics(code))
    metrics.update(calculate_code_churn_metrics(code))
    
    # Calculate combined metrics
    halstead = calculate_halstead_metrics(code)
    loc_metrics = calculate_loc_metrics(code)
    
    # Use cyclomatic complexity already calculated
    cyclomatic_complexity = metrics.get("max_cyclomatic_complexity", 0)
    
    maintainability_index = calculate_maintainability_index(
        halstead.get("halstead_volume", 0),
        cyclomatic_complexity,
        loc_metrics.get("loc", 0)
    )
    
    metrics.update(halstead)
    metrics.update(loc_metrics)
    metrics.update(maintainability_index)

    return metrics
