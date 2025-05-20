"""
API Surface Area Metrics
-----------------------
Measures the number of public methods and properties exposed by each class (the API surface area).

A large API surface area can increase the complexity of a class, making it harder to test,
maintain, and refactor. It also increases the potential for misuse by clients and can
make the codebase more fragile to change. Keeping the API surface minimal and
intentional is a key principle of good software design.
"""

import logging
import re

logger = logging.getLogger(__name__)


def calculate_api_surface_area_metrics(code: str, class_names):
    """
    Calculates API surface area metrics for the given code and class names.
    API surface area is the number of public methods and properties exposed by each class.
    Returns total and per-class API surface area.
    """
    api_surface = {}
    total_api = 0
    for cls in class_names:
        class_body_pattern = re.compile(
            r"class\s+" + re.escape(cls) + r"[^\{]*\{([\s\S]*)\}", re.DOTALL
        )
        match = class_body_pattern.search(code)
        if not match:
            continue
        # Find the start of the class
        class_start = match.start(1)
        # Find the matching closing brace for the class
        open_braces = 1
        i = class_start
        while open_braces > 0 and i < len(code):
            if code[i] == "{":
                open_braces += 1
            elif code[i] == "}":
                open_braces -= 1
            i += 1
        body = code[class_start : i - 1]
        # Match public methods
        method_pattern = re.compile(
            r"public\s+(?:void|int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*\([^)]*\)\s*\{",
            re.DOTALL,
        )
        public_methods = set(method_pattern.findall(body))
        # Match public fields
        field_pattern = re.compile(
            r"public\s+(?:static\s+)?(?:readonly\s+)?(?:void|int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*(=|;)",
            re.DOTALL,
        )
        public_fields = set([name for name, _ in field_pattern.findall(body)])
        # Match public auto-properties (e.g., public string Name { get; set; })
        property_pattern = re.compile(
            r"public\s+(?:static\s+)?(?:readonly\s+)?(?:void|int|float|double|var|bool|char|String|\w+)\s+(\w+)\s*\{[^\}]*\}",
            re.DOTALL,
        )
        public_properties = set(property_pattern.findall(body))
        # Union all public API members (avoid double-counting)
        api_members = public_methods | public_fields | public_properties
        # Debug: log what is being counted
        logger.debug("%s public_methods: %s", cls, public_methods)
        logger.debug("%s public_fields: %s", cls, public_fields)
        logger.debug("%s public_properties: %s", cls, public_properties)
        logger.debug("%s api_members: %s", cls, api_members)
        api_count = len(api_members)
        api_surface[cls] = api_count
        total_api += api_count
    return {
        "total_api_surface_area": total_api,
        "api_surface_area_per_class": api_surface,
    }
