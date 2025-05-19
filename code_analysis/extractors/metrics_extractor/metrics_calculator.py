# pylint: disable=line-too-long
"""
Metrics calculation utilities for code analysis.
"""
import re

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

def _get_class_names(code: str):
    class_names = set()
    class_pattern = re.compile(r'class\s+(\w+)')
    for match in class_pattern.finditer(code):
        class_names.add(match.group(1))
    return class_names

# amazonq-ignore-next-line
def calculate_metrics(code: str):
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

    metrics.update(calculate_cyclomatic_complexity_metrics(code, class_names))
    metrics.update(calculate_nesting_depth(code, class_names))
    metrics.update(calculate_dead_code_metrics(code, class_names))
    metrics.update(calculate_api_surface_area_metrics(code, class_names))
    metrics.update(calculate_method_length_metrics(code, class_names))
    metrics.update(calculate_inheritance_metrics(code))
    metrics.update(calculate_cbo_metrics(code, class_names))
    metrics.update(calculate_lcom_metrics(code, class_names))
    metrics.update(calculate_rfc_metrics(code, class_names))
    metrics.update(calculate_fan_in_out_metrics(code, class_names))
    metrics.update(calculate_comment_density_metrics(code))
    metrics.update(calculate_duplication_metrics(code))
    metrics.update(calculate_code_churn_metrics(code))

    halstead = calculate_halstead_metrics(code)
    loc_metrics = calculate_loc_metrics(code)
    metrics.update(halstead)
    metrics.update(loc_metrics)
    halstead_volume = halstead.get("halstead_volume", 0)
    cyclomatic_complexity = metrics.get("max_cyclomatic_complexity", 0)
    lines_of_code = loc_metrics.get("loc", 0)

    maintainability_index = calculate_maintainability_index(
        halstead_volume,
        cyclomatic_complexity,
        lines_of_code
    )
    metrics.update(maintainability_index)

    return metrics
