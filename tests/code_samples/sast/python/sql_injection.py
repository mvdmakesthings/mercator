"""
SQL Injection Vulnerability Test Fixture.

This file contains intentionally vulnerable code to test SAST detection.
DO NOT use these patterns in production code.

OWASP: A03:2021-Injection
CWE-89: SQL Injection
"""

import sqlite3


def vulnerable_query(user_id):
    """SQL injection vulnerability - user input not sanitized."""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # VULNERABLE: Direct string concatenation
    query = "SELECT * FROM users WHERE id = '" + user_id + "'"
    cursor.execute(query)

    return cursor.fetchall()


def vulnerable_format_query(username):
    """SQL injection via string formatting."""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # VULNERABLE: String formatting
    query = "SELECT * FROM users WHERE username = '%s'" % username
    cursor.execute(query)

    return cursor.fetchall()


def vulnerable_fstring_query(email):
    """SQL injection via f-string."""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # VULNERABLE: F-string interpolation
    query = f"SELECT * FROM users WHERE email = '{email}'"
    cursor.execute(query)

    return cursor.fetchall()


def safe_query(user_id):
    """Safe query using parameterized statements."""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # SAFE: Parameterized query
    query = "SELECT * FROM users WHERE id = ?"
    cursor.execute(query, (user_id,))

    return cursor.fetchall()
