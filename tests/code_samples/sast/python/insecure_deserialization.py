"""
Insecure Deserialization Vulnerability Test Fixture.

This file contains intentionally vulnerable code to test SAST detection.
DO NOT use these patterns in production code.

OWASP: A08:2021-Software-and-Data-Integrity-Failures
CWE-502: Deserialization of Untrusted Data
"""

import pickle
import yaml


def vulnerable_pickle_load(user_data):
    """Insecure pickle deserialization."""
    # VULNERABLE: pickle can execute arbitrary code
    obj = pickle.loads(user_data)
    return obj


def vulnerable_pickle_file(filename):
    """Insecure pickle file loading."""
    # VULNERABLE: Loading untrusted pickle file
    with open(filename, 'rb') as f:
        obj = pickle.load(f)
    return obj


def vulnerable_yaml_load(yaml_string):
    """Insecure YAML deserialization."""
    # VULNERABLE: yaml.load() can execute arbitrary code
    data = yaml.load(yaml_string)
    return data


def vulnerable_yaml_file(filename):
    """Insecure YAML file loading."""
    # VULNERABLE: yaml.load() on untrusted file
    with open(filename, 'r') as f:
        data = yaml.load(f)
    return data


def safe_yaml_safe_load(yaml_string):
    """Safe YAML deserialization."""
    # SAFE: yaml.safe_load() doesn't execute code
    data = yaml.safe_load(yaml_string)
    return data


def safe_json_load(json_string):
    """Safe: Use JSON instead of pickle."""
    import json

    # SAFE: JSON doesn't execute code
    data = json.loads(json_string)
    return data
