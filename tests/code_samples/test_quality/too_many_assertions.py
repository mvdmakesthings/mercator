"""
Too Many Assertions Test Example - Python
This file demonstrates test smell: tests with too many assertions.
Tests should be focused and verify one logical concept.
Multiple assertions are acceptable when testing the same concept,
but these tests go overboard and test multiple unrelated things.
"""

import pytest
from typing import Dict, List
from datetime import datetime


class User:
    """User model for testing."""

    def __init__(self, username: str, email: str, age: int):
        self.username = username
        self.email = email
        self.age = age
        self.created_at = datetime.now()
        self.is_active = True
        self.login_count = 0

    def to_dict(self) -> Dict:
        return {
            "username": self.username,
            "email": self.email,
            "age": self.age,
            "is_active": self.is_active,
            "login_count": self.login_count
        }


def test_user_creation_with_excessive_checks():
    """Test user creation - SMELL: Too many assertions (10+)."""
    # SMELL: Testing too many things in one test
    user = User("john_doe", "john@example.com", 30)

    # Basic properties
    assert user.username == "john_doe"
    assert user.email == "john@example.com"
    assert user.age == 30

    # Default values
    assert user.is_active is True
    assert user.login_count == 0

    # Type checks
    assert isinstance(user.username, str)
    assert isinstance(user.email, str)
    assert isinstance(user.age, int)
    assert isinstance(user.is_active, bool)
    assert isinstance(user.login_count, int)

    # Additional checks
    assert len(user.username) > 0
    assert "@" in user.email
    assert user.age > 0
    assert user.created_at is not None


def test_user_dictionary_conversion():
    """Test converting user to dictionary - SMELL: Too many assertions (8)."""
    # SMELL: Testing every single field when a few key ones would suffice
    user = User("jane_smith", "jane@example.com", 25)
    user_dict = user.to_dict()

    assert "username" in user_dict
    assert "email" in user_dict
    assert "age" in user_dict
    assert "is_active" in user_dict
    assert "login_count" in user_dict
    assert user_dict["username"] == "jane_smith"
    assert user_dict["email"] == "jane@example.com"
    assert user_dict["age"] == 25


class TestDataValidation:
    """Test suite with excessive assertions per test."""

    def test_list_operations_over_verification(self):
        """Test list operations - SMELL: Too many assertions (12)."""
        # SMELL: Testing every aspect of list behavior
        items: List[int] = [1, 2, 3, 4, 5]

        # Length checks
        assert len(items) == 5
        assert len(items) > 0
        assert len(items) < 10

        # Content checks
        assert 1 in items
        assert 2 in items
        assert 3 in items
        assert 4 in items
        assert 5 in items

        # Index checks
        assert items[0] == 1
        assert items[-1] == 5

        # Type checks
        assert isinstance(items, list)
        assert all(isinstance(x, int) for x in items)

    def test_string_validation_excessive(self):
        """Test string validation - SMELL: Too many assertions (15)."""
        # SMELL: Overly thorough checking of string properties
        text = "Hello World"

        assert text is not None
        assert len(text) == 11
        assert len(text) > 0
        assert len(text) < 100
        assert isinstance(text, str)
        assert text.startswith("Hello")
        assert text.endswith("World")
        assert " " in text
        assert "Hello" in text
        assert "World" in text
        assert text.split()[0] == "Hello"
        assert text.split()[1] == "World"
        assert text.upper() == "HELLO WORLD"
        assert text.lower() == "hello world"
        assert text.replace(" ", "_") == "Hello_World"

    def test_dictionary_validation_exhaustive(self):
        """Test dictionary validation - SMELL: Too many assertions (13)."""
        # SMELL: Checking every possible property
        config: Dict = {
            "host": "localhost",
            "port": 8080,
            "debug": True,
            "timeout": 30
        }

        # Existence checks
        assert "host" in config
        assert "port" in config
        assert "debug" in config
        assert "timeout" in config

        # Value checks
        assert config["host"] == "localhost"
        assert config["port"] == 8080
        assert config["debug"] is True
        assert config["timeout"] == 30

        # Type checks
        assert isinstance(config["host"], str)
        assert isinstance(config["port"], int)
        assert isinstance(config["debug"], bool)
        assert isinstance(config["timeout"], int)

        # Additional checks
        assert len(config) == 4
