"""
Code Injection Vulnerability Test Fixture.

This file contains intentionally vulnerable code to test SAST detection.
DO NOT use these patterns in production code.

OWASP: A03:2021-Injection
CWE-95: Improper Neutralization of Directives in Dynamically Evaluated Code
"""


def vulnerable_eval(user_code):
    """Code injection via eval()."""
    # VULNERABLE: eval() executes arbitrary code
    result = eval(user_code)
    return result


def vulnerable_exec(user_script):
    """Code injection via exec()."""
    # VULNERABLE: exec() executes arbitrary code
    exec(user_script)


def vulnerable_compile(source_code):
    """Code injection via compile() + exec()."""
    # VULNERABLE: Compiling and executing user code
    compiled_code = compile(source_code, '<string>', 'exec')
    exec(compiled_code)


def vulnerable_input_eval():
    """Code injection via eval() with input()."""
    # VULNERABLE: eval() on user input
    user_input = input("Enter expression: ")
    result = eval(user_input)
    return result


def safe_literal_eval():
    """Safe evaluation using ast.literal_eval()."""
    import ast

    # SAFE: literal_eval only evaluates literals
    user_input = input("Enter Python literal: ")
    result = ast.literal_eval(user_input)
    return result
