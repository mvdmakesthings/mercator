import os
import json
from collections import defaultdict

# List of metrics to aggregate and their aggregation type
# 'sum', 'max', 'min', 'avg' (average), 'density' (special for comment_density)
METRICS = {
    'comment_lines': 'sum',
    'total_lines': 'sum',
    'loc': 'sum',
    'sloc': 'sum',
    'blank_lines': 'sum',
    'duplicated_lines': 'sum',
    'halstead_vocabulary': 'sum',
    'halstead_length': 'sum',
    'halstead_volume': 'sum',
    'halstead_effort': 'sum',
    'total_api_surface_area': 'sum',
    'dead_methods': 'sum',
    # For global max/min metrics, we will update logic below
}

MAX_METRICS = [
    'max_cyclomatic_complexity', 'max_nesting_depth', 'max_method_length',
    'max_inheritance_depth', 'max_children', 'max_cbo', 'max_lcom', 'max_rfc',
    'max_fan_in', 'max_fan_out'
]
MIN_METRICS = [
    'min_method_length'
]
AVG_METRICS = [
    'avg_cyclomatic_complexity', 'avg_nesting_depth', 'avg_method_length',
    'avg_children', 'avg_cbo', 'avg_lcom', 'avg_rfc', 'avg_fan_in', 'avg_fan_out',
    'maintainability_index'
]

# Special metrics that require numerator/denominator
SPECIAL_METRICS = {
    'percent_dead_methods': ('dead_methods', 'total_methods'),
    'duplication_ratio': ('duplicated_lines', 'total_lines'),
    'comment_density': ('comment_lines', 'total_lines'),
}

def extract_metric_recursive(data, metric):
    """Recursively extract all values of a metric from any 'metrics' dict in the structure."""
    found = []
    if isinstance(data, dict):
        # If this dict has a 'metrics' key, check it
        if 'metrics' in data and isinstance(data['metrics'], dict):
            if metric in data['metrics']:
                found.append(data['metrics'][metric])
        # Also check if this dict itself has the metric (for legacy/flat files)
        if metric in data:
            found.append(data[metric])
        # Recurse into possible containers
        for key in ('classes', 'functions'):
            if key in data and isinstance(data[key], list):
                for item in data[key]:
                    found.extend(extract_metric_recursive(item, metric))
    elif isinstance(data, list):
        for item in data:
            found.extend(extract_metric_recursive(item, metric))
    return found

def aggregate_summary_metrics(summary):
    metric_values = defaultdict(list)
    numerators = defaultdict(int)
    denominators = defaultdict(int)
    per_file_max = defaultdict(list)
    per_file_min = defaultdict(list)
    per_file_avg = defaultdict(list)

    for entry in summary.get('results', []):
        metrics = entry.get('metrics', {})

        for metric in METRICS:
            value = metrics.get(metric)
            if value is not None:
                metric_values[metric].append(value)
        for metric in MAX_METRICS:
            value = metrics.get(metric)
            if value is not None:
                per_file_max[metric].append(value)
        for metric in MIN_METRICS:
            value = metrics.get(metric)
            if value is not None:
                per_file_min[metric].append(value)
        for metric in AVG_METRICS:
            value = metrics.get(metric)
            if value is not None:
                per_file_avg[metric].append(value)
        for special, (num, denom) in SPECIAL_METRICS.items():
            n = metrics.get(num, 0)
            d = metrics.get(denom, 0)
            numerators[special] += n
            denominators[special] += d

    results = {}
    for metric in METRICS:
        values = metric_values[metric]
        if not values:
            continue
        results[metric] = sum(values)
    for metric in MAX_METRICS:
        if per_file_max[metric]:
            results[metric] = max(per_file_max[metric])
    for metric in MIN_METRICS:
        if per_file_min[metric]:
            results[metric] = min(per_file_min[metric])
    for metric in AVG_METRICS:
        values = per_file_avg[metric]
        if values:
            results[metric] = sum(values) / len(values)
    for special in SPECIAL_METRICS:
        num = numerators[special]
        denom = denominators[special]
        if denom:
            results[special] = num / denom if 'density' in special or 'ratio' in special else 100 * num / denom
    return results


def compare_with_summary(aggregated_metrics, summary_path):
    try:
        with open(summary_path, 'r', encoding='utf-8') as f:
            summary = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"Failed to load summary.json: {e}")
        return

    summary_metrics = aggregate_summary_metrics(summary)

    print('\nComparing aggregated metrics with summary.json aggregated metrics:')
    all_keys = set(aggregated_metrics.keys()) | set(summary_metrics.keys())
    discrepancies = False
    for key in sorted(all_keys):
        agg_val = aggregated_metrics.get(key)
        sum_val = summary_metrics.get(key)
        if agg_val is None and sum_val is None:
            continue
        if agg_val is None or sum_val is None:
            print(f"Metric '{key}' missing in one of the sources: aggregated={agg_val}, summary={sum_val}")
            discrepancies = True
            continue
        # Compare with tolerance for floats
        if isinstance(agg_val, (int, float)) and isinstance(sum_val, (int, float)):
            if abs(agg_val - sum_val) > 1e-3:
                print(f"Metric '{key}' differs: aggregated={agg_val}, summary={sum_val}")
                discrepancies = True
        else:
            if agg_val != sum_val:
                print(f"Metric '{key}' differs: aggregated={agg_val}, summary={sum_val}")
                discrepancies = True
    if not discrepancies:
        print("All metrics match summary.json within tolerance.")


def aggregate_metrics(analysis_output_dir):
    metric_values = defaultdict(list)
    global_max = defaultdict(lambda: float('-inf'))
    global_min = defaultdict(lambda: float('inf'))
    numerators = defaultdict(int)
    denominators = defaultdict(int)
    per_file_max = defaultdict(list)
    per_file_min = defaultdict(list)

    # New dict to collect detailed info for special metrics
    detailed_info = defaultdict(list)

    for fname in os.listdir(analysis_output_dir):
        if not fname.endswith('.json') or fname == 'summary.json':
            continue
        fpath = os.path.join(analysis_output_dir, fname)
        with open(fpath, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except (json.JSONDecodeError, OSError):
                continue
            metrics = data.get('metrics')
            if not metrics:
                if 'functions' in data and data['functions']:
                    metrics = data['functions'][0].get('metrics', {})
                elif 'classes' in data and data['classes']:
                    metrics = data['classes'][0].get('metrics', {})
                else:
                    continue
            for metric in METRICS:
                value = metrics.get(metric)
                if value is not None:
                    metric_values[metric].append(value)
            for metric in MAX_METRICS:
                value = metrics.get(metric)
                if value is not None:
                    per_file_max[metric].append(value)
            for metric in MIN_METRICS:
                value = metrics.get(metric)
                if value is not None:
                    per_file_min[metric].append(value)
            # Removed double counting of avg metrics
            for special, (num, denom) in SPECIAL_METRICS.items():
                n = metrics.get(num, 0)
                d = metrics.get(denom, 0)
                numerators[special] += n
                denominators[special] += d

            # Collect detailed info for dead_methods
            dead_methods_details = metrics.get('dead_methods_details')
            if dead_methods_details:
                detailed_info['dead_methods_details'].extend(dead_methods_details)

    results = {}
    for metric in METRICS:
        values = metric_values[metric]
        if not values:
            continue
        results[metric] = sum(values)
    for metric in MAX_METRICS:
        if per_file_max[metric]:
            max_value = max(per_file_max[metric])
            results[metric] = max_value
            global_max[metric] = max_value
    for metric in MIN_METRICS:
        if per_file_min[metric]:
            min_value = min(per_file_min[metric])
            results[metric] = min_value
            global_min[metric] = min_value
    for metric in AVG_METRICS:
        values = []
        for fname in os.listdir(analysis_output_dir):
            if not fname.endswith('.json') or fname == 'summary.json':
                continue
            fpath = os.path.join(analysis_output_dir, fname)
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except (json.JSONDecodeError, OSError):
                continue
            metrics = data.get('metrics', {})
            val = metrics.get(metric)
            if val is not None:
                values.append(val)
        if values:
            results[metric] = sum(values) / len(values)
    for special in SPECIAL_METRICS:
        num = numerators[special]
        denom = denominators[special]
        if denom:
            results[special] = num / denom if 'density' in special or 'ratio' in special else 100 * num / denom

    # Add detailed info to results
    if detailed_info.get('dead_methods_details'):
        results['dead_methods_details'] = detailed_info['dead_methods_details']

    compare_with_summary(results, os.path.join(analysis_output_dir, 'summary.json'))

def find_max_nesting_depth(analysis_output_dir):
    max_depth = float('-inf')
    files_with_max = []
    for fname in os.listdir(analysis_output_dir):
        if not fname.endswith('.json') or fname == 'summary.json':
            continue
        fpath = os.path.join(analysis_output_dir, fname)
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            continue
        # Try top-level metrics
        metrics = data.get('metrics')
        if not metrics:
            # Try function/class metrics
            if 'functions' in data and data['functions']:
                metrics = data['functions'][0].get('metrics', {})
            elif 'classes' in data and data['classes']:
                metrics = data['classes'][0].get('metrics', {})
            else:
                continue
        depth = metrics.get('max_nesting_depth')
        if depth is not None:
            if depth > max_depth:
                max_depth = depth
                files_with_max = [fname]
            elif depth == max_depth:
                files_with_max.append(fname)
    print(f"True max_nesting_depth: {max_depth}")
    print(f"Files with max_nesting_depth: {files_with_max}")

if __name__ == '__main__':
    aggregate_metrics('analysis_output')
    print('\n--- Manual validation for max_nesting_depth ---')
    find_max_nesting_depth('analysis_output')
