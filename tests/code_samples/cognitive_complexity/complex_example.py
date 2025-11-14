"""
Real-world complex function demonstrating multiple complexity factors.

This file contains realistic examples that combine nesting, loops, conditions,
exception handling, and boolean operators to demonstrate high cognitive complexity.
"""


def process_data(items, max_retries=3):
    """Process items with retry logic and validation.

    Cognitive Complexity: 19

    Breakdown:
    - for item in items:             +1 (depth 0)
    - while retry_count < max_retries: +2 (1 + 1 nesting at depth 1)
    - try:                           +0 (try doesn't count)
    - if item.is_valid():            +3 (1 + 2 nesting at depth 2)
    - if item.process():             +4 (1 + 3 nesting at depth 3)
    - else:                          +1 (else at depth 3)
    - else:                          +1 (else at depth 2)
    - except Exception:              +3 (1 + 2 nesting at depth 2)
    - if retry_count >= max_retries: +3 (1 + 2 nesting at depth 2)

    Total: 1 + 2 + 3 + 4 + 1 + 1 + 3 + 3 = 18
    """
    results = []

    for item in items:                    # +1 (depth 0)
        retry_count = 0

        while retry_count < max_retries:  # +2 (1 + 1 nesting)
            try:                          # +0
                if item.is_valid():       # +3 (1 + 2 nesting)
                    if item.process():    # +4 (1 + 3 nesting)
                        results.append(item)
                        break
                    else:                 # +1
                        retry_count += 1
                else:                     # +1
                    break
            except Exception as e:        # +3 (1 + 2 nesting)
                retry_count += 1
                if retry_count >= max_retries:  # +3 (1 + 2 nesting inside except)
                    raise

    return results


def analyze_user_permissions(user, resource, action):
    """Complex permission checking with multiple conditions.

    Cognitive Complexity: 15

    Breakdown:
    - if not user:               +1 (depth 0)
    - if not user.is_active:     +1 (depth 0)
    - if user.is_admin:          +1 (depth 0)
    - if resource.is_public:     +1 (depth 0)
    - and action == 'read':      +1 (and operator)
    - if user.is_owner(resource): +1 (depth 0)
    - for role in user.roles:    +1 (depth 0)
    - if role.has_permission(action): +2 (1 + 1 nesting)
    - and role.applies_to(resource):  +1 (and operator)
    - for group in user.groups:  +2 (1 + 1 nesting)
    - if group.has_access(resource): +3 (1 + 2 nesting)
    - and group.allows(action):  +1 (and operator)

    Total: 1+1+1+1+1+1+1+2+1+2+3+1 = 16
    """
    if not user:                          # +1 (depth 0)
        return False

    if not user.is_active:                # +1 (depth 0)
        return False

    # Admin bypass
    if user.is_admin:                     # +1 (depth 0)
        return True

    # Public resource read access
    if resource.is_public and action == 'read':  # +1 (if) +1 (and)
        return True

    # Owner check
    if user.is_owner(resource):           # +1 (depth 0)
        return True

    # Role-based permissions
    for role in user.roles:               # +1 (depth 0)
        if role.has_permission(action) and role.applies_to(resource):  # +2 (if) +1 (and)
            return True

    # Group-based permissions
    for group in user.groups:             # +1 (depth 0)
        if group.has_access(resource) and group.allows(action):  # +2 (if) +1 (and)
            return True

    return False
    # Total: 1+1+1+1+1+1+1+2+1+1+2+1 = 14


def parse_configuration_file(file_path, schema=None, strict=False):
    """Parse and validate configuration file with error handling.

    Cognitive Complexity: 20+

    This demonstrates a realistic parsing function with multiple complexity factors:
    - File I/O with exception handling
    - Nested validation logic
    - Multiple exit conditions
    - Complex boolean expressions
    """
    import json

    # File existence check
    if not file_path:                     # +1
        raise ValueError("file_path required")

    try:                                  # +0
        with open(file_path, 'r') as f:   # +0 (with doesn't add complexity)
            data = json.load(f)
    except FileNotFoundError:             # +1 (depth 0)
        if strict:                        # +2 (1 + 1 nesting)
            raise
        return {}
    except json.JSONDecodeError as e:     # +1 (depth 0)
        if strict:                        # +2 (1 + 1 nesting)
            raise ValueError(f"Invalid JSON: {e}")
        return {}

    # Schema validation
    if schema:                            # +1 (depth 0)
        for key in schema.keys():         # +2 (1 + 1 nesting)
            if key not in data:           # +3 (1 + 2 nesting)
                if schema[key].get('required', False):  # +4 (1 + 3 nesting)
                    if strict:            # +5 (1 + 4 nesting)
                        raise ValueError(f"Missing required key: {key}")
                    else:                 # +1 (else)
                        data[key] = schema[key].get('default')
            elif not isinstance(data[key], schema[key]['type']):  # +1 (elif)
                if strict:                # +4 (1 + 3 nesting)
                    raise TypeError(f"Invalid type for {key}")
                else:                     # +1 (else)
                    data[key] = schema[key]['type'](data[key])

    return data
    # Total: 1 + 1 + 2 + 1 + 2 + 1 + 2 + 3 + 4 + 5 + 1 + 1 + 4 + 1 = 29


def merge_and_deduplicate(list1, list2, key_func=None, sort=False):
    """Merge two lists with deduplication logic.

    Cognitive Complexity: 12
    """
    if not list1 and not list2:           # +1 (if) +1 (and)
        return []

    if not list1:                         # +1
        return list2

    if not list2:                         # +1
        return list1

    merged = []
    seen = set()

    for item in list1 + list2:            # +1 (depth 0)
        if key_func:                      # +2 (1 + 1 nesting)
            key = key_func(item)
            if key not in seen:           # +3 (1 + 2 nesting)
                seen.add(key)
                merged.append(item)
        else:                             # +1 (else)
            if item not in seen:          # +3 (1 + 2 nesting)
                seen.add(item)
                merged.append(item)

    if sort:                              # +1 (depth 0)
        if key_func:                      # +2 (1 + 1 nesting)
            merged.sort(key=key_func)
        else:                             # +1 (else)
            merged.sort()

    return merged
    # Total: 1 + 1 + 1 + 1 + 1 + 2 + 3 + 1 + 3 + 1 + 2 + 1 = 18


class DataProcessor:
    """Class with complex methods."""

    def process_batch(self, items, filters=None, transformers=None):
        """Process batch of items with optional filters and transformers.

        Cognitive Complexity: 15
        """
        if not items:                     # +1
            return []

        results = []

        for item in items:                # +1 (depth 0)
            # Apply filters
            if filters:                   # +2 (1 + 1 nesting)
                skip = False
                for filter_func in filters:  # +3 (1 + 2 nesting)
                    if not filter_func(item):  # +4 (1 + 3 nesting)
                        skip = True
                        break
                if skip:                  # +3 (1 + 2 nesting)
                    continue

            # Apply transformers
            processed = item
            if transformers:              # +2 (1 + 1 nesting)
                for transformer in transformers:  # +3 (1 + 2 nesting)
                    try:                  # +0
                        processed = transformer(processed)
                    except Exception:     # +4 (1 + 3 nesting)
                        continue

            results.append(processed)

        return results
        # Total: 1 + 1 + 2 + 3 + 4 + 3 + 2 + 3 + 4 = 23
