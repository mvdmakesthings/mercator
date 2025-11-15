"""
Clean Python Code (No Security Vulnerabilities).

This file contains secure code patterns for testing SAST tools.
SAST scanners should find zero vulnerabilities in this file.
"""

import hashlib
import json
import os
import secrets
import sqlite3
import subprocess


def safe_database_query(user_id: int) -> list:
    """Secure database query using parameterized statements."""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Use parameterized queries to prevent SQL injection
    query = "SELECT * FROM users WHERE id = ?"
    cursor.execute(query, (user_id,))

    return cursor.fetchall()


def safe_subprocess_call(filename: str) -> int:
    """Secure subprocess call without shell injection."""
    # Validate filename first
    if not os.path.exists(filename):
        raise ValueError("File not found")

    # Use list of arguments, shell=False
    result = subprocess.call(['cat', filename], shell=False)
    return result


def safe_password_hash(password: str) -> str:
    """Secure password hashing using strong algorithm."""
    import bcrypt

    # Use bcrypt or argon2 for password hashing
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed.decode()


def safe_data_hash(data: str) -> str:
    """Secure data hashing using SHA-256."""
    # SHA-256 is currently secure for non-password hashing
    hash_value = hashlib.sha256(data.encode()).hexdigest()
    return hash_value


def safe_random_token() -> str:
    """Secure random token generation."""
    # Use secrets module for cryptographic randomness
    token = secrets.token_urlsafe(32)
    return token


def safe_data_serialization(data: dict) -> str:
    """Secure data serialization using JSON."""
    # JSON is safe for data serialization
    serialized = json.dumps(data)
    return serialized


def safe_data_deserialization(json_string: str) -> dict:
    """Secure data deserialization using JSON."""
    # JSON doesn't execute code
    data = json.loads(json_string)
    return data


def safe_environment_config() -> dict:
    """Secure configuration loading from environment."""
    # Load credentials from environment variables
    config = {
        'database_url': os.environ.get('DATABASE_URL'),
        'api_key': os.environ.get('API_KEY'),
        'secret_key': os.environ.get('SECRET_KEY'),
    }
    return config


def safe_input_validation(user_input: str) -> bool:
    """Secure input validation."""
    # Validate and sanitize all user input
    import re

    # Only allow alphanumeric characters
    if not re.match(r'^[a-zA-Z0-9_]+$', user_input):
        return False

    return True
