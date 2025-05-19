"""
Maintainability Index (MI).
The Maintainability Index is a software metric used to measure how maintainable 
a piece of software is.
"""
import math

def calculate_maintainability_index(halstead_volume, cyclomatic_complexity, loc):
    """
    Calculate the Maintainability Index (MI).
    """
    try:
        mi = 171 - 5.2 * math.log(max(halstead_volume, 1))
        mi = mi - 0.23 * cyclomatic_complexity
        mi = mi - 16.2 * math.log(max(loc, 1))
        mi = mi * 100 / 171
        mi = round(max(0, mi), 2)
        return {
            "maintainability_index": mi
        }
    except (ValueError, ZeroDivisionError, OverflowError):
        return {
            "maintainability_index": 0
        }
