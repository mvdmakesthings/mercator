"""
Command Injection Vulnerability Test Fixture.

This file contains intentionally vulnerable code to test SAST detection.
DO NOT use these patterns in production code.

OWASP: A03:2021-Injection
CWE-78: OS Command Injection
"""

import os
import subprocess


def vulnerable_system_call(filename):
    """Command injection via os.system()."""
    # VULNERABLE: User input directly in shell command
    os.system(f"cat {filename}")


def vulnerable_popen(directory):
    """Command injection via os.popen()."""
    # VULNERABLE: Shell=True with user input
    result = os.popen(f"ls {directory}").read()
    return result


def vulnerable_subprocess(user_input):
    """Command injection via subprocess with shell=True."""
    # VULNERABLE: shell=True with user input
    result = subprocess.call(f"echo {user_input}", shell=True)
    return result


def vulnerable_subprocess_popen(command):
    """Command injection via subprocess.Popen with shell=True."""
    # VULNERABLE: shell=True allows command injection
    process = subprocess.Popen(
        command,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    output, error = process.communicate()
    return output


def safe_subprocess(filename):
    """Safe subprocess call without shell=True."""
    # SAFE: Array of arguments, shell=False
    result = subprocess.call(['cat', filename], shell=False)
    return result
