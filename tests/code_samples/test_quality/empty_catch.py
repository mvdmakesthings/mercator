"""
Empty Catch Block in Tests Example - Python
This file demonstrates test smell: empty exception handlers.
Empty except blocks (catch blocks) hide errors and make tests
pass when they should fail, masking real bugs.
"""

import pytest
import json
from typing import Dict, List, Optional


class DataProcessor:
    """Data processor for testing."""

    def __init__(self):
        self.data: List[Dict] = []

    def process_item(self, item: Dict) -> Dict:
        if "required_field" not in item:
            raise ValueError("Missing required field")
        return {"processed": True, **item}

    def load_json(self, json_string: str) -> Dict:
        return json.loads(json_string)


def test_process_item_with_empty_except():
    """Test item processing - SMELL: Empty except block."""
    processor = DataProcessor()

    # SMELL: Empty except hides the error
    try:
        result = processor.process_item({"name": "test"})
        assert result["processed"] is True
    except ValueError:
        pass  # Empty except block - test passes even on error


def test_json_parsing_with_empty_except():
    """Test JSON parsing - SMELL: Catches and ignores exceptions."""
    processor = DataProcessor()

    # SMELL: Invalid JSON would be silently ignored
    try:
        data = processor.load_json('{"invalid json"}')
        assert "key" in data
    except json.JSONDecodeError:
        pass  # Silently ignoring parsing errors


def test_multiple_operations_with_broad_except():
    """Test multiple operations - SMELL: Broad except catches everything."""
    processor = DataProcessor()

    # SMELL: Catching all exceptions hides bugs
    try:
        processor.process_item({"required_field": "value"})
        processor.load_json('{"valid": "json"}')
        result = processor.data
    except Exception:
        pass  # Too broad - catches everything


class TestWithEmptyCatchBlocks:
    """Test suite with various empty exception handler smells."""

    def test_list_access_with_empty_except(self):
        """Test list access - SMELL: Empty except for index errors."""
        items = [1, 2, 3]

        # SMELL: IndexError would be silently ignored
        try:
            value = items[10]  # This will raise IndexError
            assert value == 1
        except IndexError:
            pass  # Empty except - test still passes

    def test_dictionary_access_with_pass(self):
        """Test dictionary access - SMELL: KeyError silently caught."""
        data: Dict[str, int] = {"a": 1, "b": 2}

        # SMELL: Missing key error is hidden
        try:
            value = data["missing_key"]
            assert value > 0
        except KeyError:
            pass

    def test_file_operation_with_empty_except(self):
        """Test file operation - SMELL: IOError silently ignored."""
        # SMELL: File not found error is hidden
        try:
            with open("/nonexistent/file.txt", "r") as f:
                content = f.read()
                assert len(content) > 0
        except IOError:
            pass

    def test_type_conversion_with_empty_except(self):
        """Test type conversion - SMELL: ValueError ignored."""
        value = "not a number"

        # SMELL: Conversion error is silently ignored
        try:
            number = int(value)
            assert number > 0
        except ValueError:
            pass  # Empty except

    def test_nested_empty_excepts(self):
        """Test nested operations - SMELL: Multiple empty excepts."""
        processor = DataProcessor()

        # SMELL: Multiple levels of empty exception handling
        try:
            try:
                data = processor.load_json('invalid')
            except json.JSONDecodeError:
                pass  # Inner empty except

            processor.process_item({})
        except ValueError:
            pass  # Outer empty except

    def test_with_comment_in_except(self):
        """Test with comment - SMELL: Comment doesn't make it better."""
        items: List[int] = []

        # SMELL: Comment doesn't justify empty except
        try:
            first = items[0]
            assert first > 0
        except IndexError:
            # TODO: Fix this later
            pass  # Still an empty except

    def test_with_multiple_exception_types(self):
        """Test multiple exceptions - SMELL: All silently caught."""
        processor = DataProcessor()

        # SMELL: Multiple exception types all ignored
        try:
            data = processor.load_json('{"test": "data"}')
            result = processor.process_item(data)
            assert result["processed"]
        except (ValueError, KeyError, json.JSONDecodeError):
            pass  # Multiple exceptions all silently ignored

    def test_with_bare_except(self):
        """Test with bare except - SMELL: Catches everything."""
        value = None

        # SMELL: Bare except is even worse - catches everything
        try:
            result = value.some_method()  # This will raise AttributeError
            assert result is not None
        except:  # Bare except - extremely bad practice
            pass
