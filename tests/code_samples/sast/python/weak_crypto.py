"""
Weak Cryptography Vulnerability Test Fixture.

This file contains intentionally vulnerable code to test SAST detection.
DO NOT use these patterns in production code.

OWASP: A02:2021-Cryptographic-Failures
CWE-327: Use of a Broken or Risky Cryptographic Algorithm
"""

import hashlib
import random


def vulnerable_md5_hash(data):
    """Weak cryptographic hash: MD5."""
    # VULNERABLE: MD5 is cryptographically broken
    hash_value = hashlib.md5(data.encode()).hexdigest()
    return hash_value


def vulnerable_sha1_hash(password):
    """Weak cryptographic hash: SHA1."""
    # VULNERABLE: SHA1 is deprecated for security
    hash_value = hashlib.sha1(password.encode()).hexdigest()
    return hash_value


def vulnerable_weak_random():
    """Weak random number generation for security."""
    # VULNERABLE: random module not cryptographically secure
    token = random.randint(1000, 9999)
    session_id = f"session_{token}"
    return session_id


def vulnerable_weak_key():
    """Weak cryptographic key size."""
    # VULNERABLE: 512-bit RSA key is too weak
    from Crypto.PublicKey import RSA

    key = RSA.generate(512)  # Too small, should be >= 2048
    return key


def safe_strong_hash(data):
    """Safe: Use SHA-256 or better."""
    # SAFE: SHA-256 is currently secure
    hash_value = hashlib.sha256(data.encode()).hexdigest()
    return hash_value


def safe_crypto_random():
    """Safe: Use secrets module for cryptographic randomness."""
    import secrets

    # SAFE: cryptographically secure random
    token = secrets.token_urlsafe(32)
    return token


def safe_strong_key():
    """Safe: Use strong key size."""
    from Crypto.PublicKey import RSA

    # SAFE: 2048-bit or higher
    key = RSA.generate(2048)
    return key
