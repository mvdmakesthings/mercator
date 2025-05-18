"""
Core programmatic API for Mercator code analysis toolkit.

This module provides a programmatic API for running code analysis from other Python projects.
"""
from typing import List, Optional, Dict, Any
from code_analysis.registry import AnalyzerRegistry
from code_analysis.models import FileAnalysisResult
import os
import glob

def analyze_files(
    directory: str = ".",
    language: Optional[str] = None,
    output_dir: Optional[str] = None,
    max_workers: int = 4
) -> List[FileAnalysisResult]:
    """
    Analyze all supported files in the given directory and return a list of FileAnalysisResult objects.
    Optionally filter by language and specify output directory.
    """
    from concurrent.futures import ThreadPoolExecutor, as_completed
    results = []
    patterns = ["**/*.py", "**/*.js", "**/*.jsx", "**/*.ts", "**/*.tsx", "**/*.cs", "**/*.rb"]
    files = []
    for pattern in patterns:
        files.extend(glob.glob(os.path.join(directory, pattern), recursive=True))
    files = [f for f in files if AnalyzerRegistry.get_analyzer(_detect_language(f)) is not None]
    if language:
        files = [f for f in files if _detect_language(f) == language]
    def analyze_file(filepath):
        analyzer_cls = AnalyzerRegistry.get_analyzer(_detect_language(filepath))
        if analyzer_cls is None:
            return None
        with open(filepath, "r", encoding="utf-8") as f:
            code = f.read()
        analyzer = analyzer_cls(filepath, code)
        result = analyzer.analyze()
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            output_file = os.path.join(output_dir, os.path.basename(filepath) + ".json")
            with open(output_file, "w", encoding="utf-8") as out_f:
                import json
                out_f.write(result.model_dump_json(indent=2))
        return result
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(analyze_file, f): f for f in files}
        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)
    return results

def _detect_language(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".py":
        return "python"
    if ext in [".js", ".jsx"]:
        return "javascript"
    if ext in [".ts", ".tsx"]:
        return "typescript"
    if ext in [".cs"]:
        return "csharp"
    if ext in [".rb"]:
        return "ruby"
    return "unknown"
