"""
Fan-in/Fan-out Metrics
---------------------
Measures the number of functions that call a given function
(fan-in) and the number of functions called by a given function (fan-out).

High fan-in indicates a function is widely used, which
can make it a critical dependency. High fan-out suggests a
function depends on many others, increasing coupling and complexity.
These metrics help engineers understand code dependencies and identify
refactoring opportunities.

Fan-in: Number of functions that call a given function.
Fan-out: Number of functions called by a given function.
See: Henry & Kafura, 1981.
"""
import logging
import re

logger = logging.getLogger(__name__)


def calculate_fan_in_out_metrics(code: str, class_names):
    """
    Calculate fan-in and fan-out metrics for the given code."""
    # Find all methods in all classes
    method_defs = {}
    for cls in class_names:
        # More robust: match everything between the first { and the last } of the class
        class_body_pattern = re.compile(
            r"class\s+" + re.escape(cls) + r"[^\{]*\{([\s\S]*)\}", re.DOTALL
        )
        match = class_body_pattern.search(code)
        if not match:
            continue
        body = match.group(1)
        # Match method definitions (greedy to next closing brace)
        method_pattern = re.compile(
            r"(?:void|int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*\([^)]*\)\s*\{([\s\S]*?)\}",
            re.DOTALL,
        )
        for mname, mbody in method_pattern.findall(body):
            method_defs[f"{cls}.{mname}"] = mbody
    logger.debug("method_defs: %s", method_defs)
    # Build call graph
    call_graph = {m: set() for m in method_defs}
    for m, mbody in method_defs.items():
        call_pattern = re.compile(r"(\w+)\s*\(")
        for call in call_pattern.findall(mbody):
            matched = False
            for target in method_defs:
                if target.endswith(f".{call}"):
                    call_graph[m].add(target)
                    matched = True
            # Debug unmatched calls
            if not matched:
                logger.debug("No match for call '%s' in method '%s'", call, m)
    # Fan-in/fan-out
    fan_in = {m: 0 for m in method_defs}
    for callers in call_graph.values():
        for callee in callers:
            fan_in[callee] += 1
    fan_out = {m: len(callees) for m, callees in call_graph.items()}
    max_fan_in = max(fan_in.values()) if fan_in else 0
    avg_fan_in = sum(fan_in.values()) / len(fan_in) if fan_in else 0
    max_fan_out = max(fan_out.values()) if fan_out else 0
    avg_fan_out = sum(fan_out.values()) / len(fan_out) if fan_out else 0
    return {
        "max_fan_in": max_fan_in,
        "avg_fan_in": round(avg_fan_in, 2),
        "max_fan_out": max_fan_out,
        "avg_fan_out": round(avg_fan_out, 2),
    }
