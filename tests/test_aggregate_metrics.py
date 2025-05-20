import os
import json
import tempfile
import shutil
import pytest

from aggregate_all_metrics import aggregate_metrics, aggregate_summary_metrics

def make_per_file_jsons(tmpdir, file_metrics):
    os.makedirs(tmpdir, exist_ok=True)
    for fname, metrics in file_metrics.items():
        with open(os.path.join(tmpdir, fname), 'w', encoding='utf-8') as f:
            json.dump({'metrics': metrics}, f)

def make_summary_json(tmpdir, summary_metrics_list):
    summary = {'results': [{'metrics': m} for m in summary_metrics_list]}
    with open(os.path.join(tmpdir, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f)

def test_aggregation_matches_summary():
    tmpdir = tempfile.mkdtemp()
    try:
        # Example metrics for 3 files
        file_metrics = {
            'file1.json': {
                'comment_lines': 10, 'total_lines': 100, 'loc': 90, 'max_cyclomatic_complexity': 5,
                'min_method_length': 2, 'avg_cyclomatic_complexity': 2.0, 'dead_methods': 1, 'total_methods': 10,
                'duplicated_lines': 4
            },
            'file2.json': {
                'comment_lines': 20, 'total_lines': 200, 'loc': 180, 'max_cyclomatic_complexity': 7,
                'min_method_length': 3, 'avg_cyclomatic_complexity': 2.5, 'dead_methods': 2, 'total_methods': 20,
                'duplicated_lines': 8
            },
            'file3.json': {
                'comment_lines': 30, 'total_lines': 300, 'loc': 270, 'max_cyclomatic_complexity': 6,
                'min_method_length': 1, 'avg_cyclomatic_complexity': 3.0, 'dead_methods': 3, 'total_methods': 30,
                'duplicated_lines': 12
            },
        }
        make_per_file_jsons(tmpdir, file_metrics)
        # Compose summary.json with the same metrics as per-file
        make_summary_json(tmpdir, [m for m in file_metrics.values()])
        # Aggregate per-file
        from aggregate_all_metrics import METRICS, MAX_METRICS, MIN_METRICS, AVG_METRICS, SPECIAL_METRICS
        # Patch: run the aggregation logic directly
        def run_agg():
            metric_values = {k: [] for k in METRICS}
            per_file_max = {k: [] for k in MAX_METRICS}
            per_file_min = {k: [] for k in MIN_METRICS}
            per_file_avg = {k: [] for k in AVG_METRICS}
            numerators = {k: 0 for k in SPECIAL_METRICS}
            denominators = {k: 0 for k in SPECIAL_METRICS}
            for m in file_metrics.values():
                for metric in METRICS:
                    v = m.get(metric)
                    if v is not None:
                        metric_values[metric].append(v)
                for metric in MAX_METRICS:
                    v = m.get(metric)
                    if v is not None:
                        per_file_max[metric].append(v)
                for metric in MIN_METRICS:
                    v = m.get(metric)
                    if v is not None:
                        per_file_min[metric].append(v)
                for metric in AVG_METRICS:
                    v = m.get(metric)
                    if v is not None:
                        per_file_avg[metric].append(v)
                for special, (num, denom) in SPECIAL_METRICS.items():
                    numerators[special] += m.get(num, 0)
                    denominators[special] += m.get(denom, 0)
            results = {}
            for metric in METRICS:
                vals = metric_values[metric]
                if vals:
                    results[metric] = sum(vals)
            for metric in MAX_METRICS:
                vals = per_file_max[metric]
                if vals:
                    results[metric] = max(vals)
            for metric in MIN_METRICS:
                vals = per_file_min[metric]
                if vals:
                    results[metric] = min(vals)
            for metric in AVG_METRICS:
                vals = per_file_avg[metric]
                if vals:
                    results[metric] = sum(vals) / len(vals)
            for special in SPECIAL_METRICS:
                num = numerators[special]
                denom = denominators[special]
                if denom:
                    if 'density' in special or 'ratio' in special:
                        results[special] = num / denom
                    else:
                        results[special] = 100 * num / denom
            return results
        per_file_agg = run_agg()
        # Now aggregate from summary.json using the real function
        with open(os.path.join(tmpdir, 'summary.json'), 'r', encoding='utf-8') as f:
            summary = json.load(f)
        summary_agg = aggregate_summary_metrics(summary)
        # All keys should match within tolerance
        for k in set(per_file_agg.keys()) | set(summary_agg.keys()):
            v1 = per_file_agg.get(k)
            v2 = summary_agg.get(k)
            if v1 is None or v2 is None:
                assert v1 == v2, f"Metric {k} missing: per-file={v1}, summary={v2}"
            elif isinstance(v1, float) or isinstance(v2, float):
                assert abs(v1 - v2) < 1e-6, f"Metric {k} mismatch: per-file={v1}, summary={v2}"
            else:
                assert v1 == v2, f"Metric {k} mismatch: per-file={v1}, summary={v2}"
    finally:
        shutil.rmtree(tmpdir)
