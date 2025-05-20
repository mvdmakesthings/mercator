import os
import json

def aggregate_comment_density_metrics(analysis_output_dir):
    total_comment_lines = 0
    total_lines = 0
    for fname in os.listdir(analysis_output_dir):
        if not fname.endswith('.json') or fname == 'summary.json':
            continue
        fpath = os.path.join(analysis_output_dir, fname)
        with open(fpath, 'r') as f:
            try:
                data = json.load(f)
            except Exception:
                continue
            # Try top-level metrics (for test files, etc)
            metrics = data.get('metrics')
            if not metrics:
                # Try function/class metrics
                if 'functions' in data and data['functions']:
                    metrics = data['functions'][0].get('metrics', {})
                elif 'classes' in data and data['classes']:
                    metrics = data['classes'][0].get('metrics', {})
                else:
                    continue
            comment_lines = metrics.get('comment_lines', 0)
            total_file_lines = metrics.get('total_lines', 0)
            total_comment_lines += comment_lines
            total_lines += total_file_lines
    if total_lines == 0:
        print('No lines found.')
        return
    comment_density = total_comment_lines / total_lines
    print(f'Aggregated comment_density: {comment_density:.3%} ({total_comment_lines}/{total_lines})')

if __name__ == '__main__':
    aggregate_comment_density_metrics('analysis_output')
