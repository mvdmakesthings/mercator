"""
Regex Performance Profiler
-------------------------
Utility for profiling and optimizing regex performance in metrics extraction.

This module helps identify slow regex patterns and provides tools to optimize them.
"""

import re
import time
import cProfile
import pstats
import io
from typing import Dict, List, Any
from functools import wraps
from code_analysis.utils.logging_utils import get_logger

logger = get_logger(__name__)

class RegexProfiler:
    """
    Profile and optimize regex operations.
    Tracks execution time and provides insights on slow regex patterns.
    """
    
    def __init__(self):
        self.profiling_data = {}
        self.enabled = False
    
    def enable(self):
        """Enable profiling."""
        self.enabled = True
    
    def disable(self):
        """Disable profiling."""
        self.enabled = False
    
    def profile_regex(self, pattern: str, text: str, operation: str = "findall"):
        """
        Profile a regex operation and record its execution time.
        
        Args:
            pattern: The regex pattern
            text: The text to search
            operation: The regex operation (findall, search, match, etc.)
        
        Returns:
            The result of the regex operation and the time taken
        """
        if not self.enabled:
            # If profiling is disabled, just execute the regex
            if operation == "findall":
                return re.findall(pattern, text)
            elif operation == "search":
                return re.search(pattern, text)
            elif operation == "match":
                return re.match(pattern, text)
            elif operation == "split":
                return re.split(pattern, text)
            else:
                raise ValueError(f"Unsupported regex operation: {operation}")
        
        # Compile the pattern for better performance
        compiled_pattern = re.compile(pattern)
        
        # Profile the operation
        start_time = time.time()
        
        if operation == "findall":
            result = compiled_pattern.findall(text)
        elif operation == "search":
            result = compiled_pattern.search(text)
        elif operation == "match":
            result = compiled_pattern.match(text)
        elif operation == "split":
            result = compiled_pattern.split(text)
        else:
            raise ValueError(f"Unsupported regex operation: {operation}")
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Record profiling data
        pattern_key = f"{pattern}:{operation}"
        if pattern_key not in self.profiling_data:
            self.profiling_data[pattern_key] = {
                "pattern": pattern,
                "operation": operation,
                "calls": 0,
                "total_time": 0,
                "avg_time": 0,
                "max_time": 0,
                "min_time": float('inf'),
                "text_lengths": []
            }
        
        data = self.profiling_data[pattern_key]
        data["calls"] += 1
        data["total_time"] += execution_time
        data["avg_time"] = data["total_time"] / data["calls"]
        data["max_time"] = max(data["max_time"], execution_time)
        data["min_time"] = min(data["min_time"], execution_time)
        data["text_lengths"].append(len(text))
        
        return result
    
    def get_profiling_report(self) -> List[Dict[str, Any]]:
        """
        Get a report of profiled regex operations.
        
        Returns:
            List of dictionaries with profiling data, sorted by total execution time
        """
        report = list(self.profiling_data.values())
        report.sort(key=lambda x: x["total_time"], reverse=True)
        return report
    
    def print_report(self):
        """Print profiling report to the console."""
        report = self.get_profiling_report()
        
        if not report:
            logger.info("No regex operations profiled.")
            return
        
        logger.info("===== Regex Profiling Report =====")
        logger.info("Total patterns profiled: %d", len(report))
        
        for i, data in enumerate(report[:10]):  # Show top 10 slowest patterns
            logger.info("%d. Pattern: %s", i+1, data['pattern'])
            logger.info("   Operation: %s", data['operation'])
            logger.info("   Calls: %d", data['calls'])
            logger.info("   Total time: %.6fs", data['total_time'])
            logger.info("   Avg time: %.6fs", data['avg_time'])
            logger.info("   Max time: %.6fs", data['max_time'])
            avg_text_length = sum(data['text_lengths']) / len(data['text_lengths'])
            logger.info("   Avg text length: %.1f chars", avg_text_length)
            logger.info("")
    
    def reset(self):
        """Reset profiling data."""
        self.profiling_data = {}
    
    def get_optimized_pattern(self, pattern: str) -> str:
        """
        Try to optimize a regex pattern.
        
        Args:
            pattern: The regex pattern to optimize
            
        Returns:
            An optimized version of the pattern if possible, otherwise the original
        """
        # Check for common inefficient patterns
        optimized = pattern
        
        # 1. Replace unnecessary wildcards
        if '.*.*' in optimized:
            optimized = optimized.replace('.*.*', '.*')
        
        # 2. Use non-capturing groups where appropriate
        if '(' in optimized and not all('?:' in group for group in re.findall(r'\([^?]', optimized)):
            # Replace capturing groups with non-capturing groups if they're not used for extraction
            optimized = re.sub(r'\((?!\?:)', '(?:', optimized)
        
        # 3. Optimize character classes
        if '\\w\\w\\w' in optimized:
            optimized = optimized.replace('\\w\\w\\w', '\\w{3}')
        
        # 4. Use possessive quantifiers for better performance
        # Note: This is only beneficial in certain cases and may change behavior
        # if '.*' in optimized and not '.*+' in optimized:
        #     optimized = optimized.replace('.*', '.*+')
        
        return optimized

# Global profiler instance
profiler = RegexProfiler()

def profile_function(func):
    """
    Decorator to profile a function using cProfile.
    
    Args:
        func: The function to profile
        
    Returns:
        Wrapped function with profiling
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        pr = cProfile.Profile()
        pr.enable()
        result = func(*args, **kwargs)
        pr.disable()
        
        s = io.StringIO()
        ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
        # Print stats to the string IO buffer
        ps.print_stats(20)  # Top 20 functions by cumulative time
        
        logger.info("Profiling results for %s:", func.__name__)
        logger.info(s.getvalue())
        
        return result
    
    return wrapper
