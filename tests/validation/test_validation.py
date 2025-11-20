"""
Tests for input validation utilities.

Verifies that validation functions correctly identify and reject invalid inputs
while allowing valid inputs to pass through.
"""

import pytest
from code_analysis.models import ClassInfo, FunctionInfo
from code_analysis.utils.validation import (
    ValidationError,
    validate_ast_root,
    validate_class_list,
    validate_code_string,
    validate_function_list,
    validate_optional_dict,
    validate_all_extractor_inputs,
)


class TestValidateCodeString:
    """Test code string validation."""

    def test_valid_code_string(self):
        """Valid code strings should pass."""
        validate_code_string("def foo(): pass")
        validate_code_string("")  # Empty string is valid
        validate_code_string("x = 1")

    def test_none_code_raises_validation_error(self):
        """None code should raise ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            validate_code_string(None)

        assert "cannot be None" in str(exc_info.value)
        assert "code" in str(exc_info.value)

    def test_non_string_code_raises_type_error(self):
        """Non-string code should raise TypeError."""
        with pytest.raises(TypeError) as exc_info:
            validate_code_string(123)

        assert "must be a string" in str(exc_info.value)
        assert "int" in str(exc_info.value)

    def test_list_code_raises_type_error(self):
        """List instead of string should raise TypeError."""
        with pytest.raises(TypeError) as exc_info:
            validate_code_string(["line1", "line2"])

        assert "must be a string" in str(exc_info.value)

    def test_custom_param_name_in_error(self):
        """Custom parameter name should appear in error message."""
        with pytest.raises(ValidationError) as exc_info:
            validate_code_string(None, "source_code")

        assert "source_code" in str(exc_info.value)


class TestValidateClassList:
    """Test class list validation."""

    def test_valid_empty_list(self):
        """Empty list should be valid."""
        validate_class_list([])

    def test_valid_class_list(self):
        """List of ClassInfo objects should pass."""
        classes = [
            ClassInfo(name="Foo", doc=None, methods=[], fields=[]),
            ClassInfo(name="Bar", doc=None, methods=[], fields=[]),
        ]
        validate_class_list(classes)

    def test_none_classes_raises_validation_error(self):
        """None classes should raise ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            validate_class_list(None)

        assert "cannot be None" in str(exc_info.value)
        assert "classes" in str(exc_info.value)

    def test_none_allowed_when_specified(self):
        """None should be allowed when allow_none=True."""
        validate_class_list(None, allow_none=True)  # Should not raise

    def test_non_list_raises_type_error(self):
        """Non-list should raise TypeError."""
        with pytest.raises(TypeError) as exc_info:
            validate_class_list("not a list")

        assert "must be a list" in str(exc_info.value)

    def test_list_with_non_classinfo_raises_type_error(self):
        """List with non-ClassInfo items should raise TypeError."""
        invalid_list = [
            ClassInfo(name="Foo", doc=None, methods=[], fields=[]),
            "not a ClassInfo",
        ]

        with pytest.raises(TypeError) as exc_info:
            validate_class_list(invalid_list)

        assert "must be a ClassInfo object" in str(exc_info.value)
        assert "[1]" in str(exc_info.value)  # Index in error

    def test_dict_instead_of_list_raises_type_error(self):
        """Dict instead of list should raise TypeError."""
        with pytest.raises(TypeError) as exc_info:
            validate_class_list({"class": "data"})

        assert "must be a list" in str(exc_info.value)


class TestValidateFunctionList:
    """Test function list validation."""

    def test_valid_empty_list(self):
        """Empty list should be valid."""
        validate_function_list([])

    def test_valid_function_list(self):
        """List of FunctionInfo objects should pass."""
        functions = [
            FunctionInfo(name="foo", signature="def foo()", doc=None, metrics=None),
            FunctionInfo(name="bar", signature="def bar()", doc=None, metrics=None),
        ]
        validate_function_list(functions)

    def test_none_functions_raises_validation_error(self):
        """None functions should raise ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            validate_function_list(None)

        assert "cannot be None" in str(exc_info.value)
        assert "functions" in str(exc_info.value)

    def test_none_allowed_when_specified(self):
        """None should be allowed when allow_none=True."""
        validate_function_list(None, allow_none=True)  # Should not raise

    def test_non_list_raises_type_error(self):
        """Non-list should raise TypeError."""
        with pytest.raises(TypeError) as exc_info:
            validate_function_list(42)

        assert "must be a list" in str(exc_info.value)

    def test_list_with_non_functioninfo_raises_type_error(self):
        """List with non-FunctionInfo items should raise TypeError."""
        invalid_list = [
            FunctionInfo(name="foo", signature="def foo()", doc=None, metrics=None),
            123,
        ]

        with pytest.raises(TypeError) as exc_info:
            validate_function_list(invalid_list)

        assert "must be a FunctionInfo object" in str(exc_info.value)
        assert "[1]" in str(exc_info.value)


class TestValidateOptionalDict:
    """Test optional dict validation."""

    def test_valid_dict(self):
        """Valid dict should pass."""
        validate_optional_dict({"key": "value"})

    def test_empty_dict(self):
        """Empty dict should pass."""
        validate_optional_dict({})

    def test_none_allowed_by_default(self):
        """None should be allowed by default."""
        validate_optional_dict(None)  # Should not raise

    def test_none_disallowed_when_specified(self):
        """None should raise error when allow_none=False."""
        with pytest.raises(ValidationError) as exc_info:
            validate_optional_dict(None, allow_none=False)

        assert "cannot be None" in str(exc_info.value)

    def test_non_dict_raises_type_error(self):
        """Non-dict should raise TypeError."""
        with pytest.raises(TypeError) as exc_info:
            validate_optional_dict([1, 2, 3])

        assert "must be a dict" in str(exc_info.value)


class TestValidateAstRoot:
    """Test AST root validation."""

    def test_none_allowed_by_default(self):
        """None should be allowed by default."""
        validate_ast_root(None)  # Should not raise

    def test_none_disallowed_when_specified(self):
        """None should raise error when allow_none=False."""
        with pytest.raises(ValidationError) as exc_info:
            validate_ast_root(None, allow_none=False)

        assert "cannot be None" in str(exc_info.value)

    def test_primitive_types_rejected(self):
        """Primitive types should be rejected."""
        primitives = ["string", 123, 45.67, True, ["list"], {"dict": 1}, (1, 2)]

        for primitive in primitives:
            with pytest.raises(TypeError) as exc_info:
                validate_ast_root(primitive)

            assert "primitive type" in str(exc_info.value)

    def test_mock_ast_node_accepted(self):
        """Mock AST node object should be accepted."""
        class MockASTNode:
            type = "program"
            children = []

        validate_ast_root(MockASTNode())  # Should not raise


class TestValidateAllExtractorInputs:
    """Test combined validation function."""

    def test_valid_inputs(self):
        """All valid inputs should pass."""
        validate_all_extractor_inputs(
            code="def foo(): pass",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

    def test_invalid_code_raises_error(self):
        """Invalid code should raise error."""
        with pytest.raises(ValidationError):
            validate_all_extractor_inputs(
                code=None,
                classes=[],
                functions=[],
                ast_root=None,
                context=None,
            )

    def test_invalid_classes_raises_error(self):
        """Invalid classes should raise error."""
        with pytest.raises(ValidationError):
            validate_all_extractor_inputs(
                code="code",
                classes=None,
                functions=[],
                ast_root=None,
                context=None,
            )

    def test_invalid_functions_raises_error(self):
        """Invalid functions should raise error."""
        with pytest.raises(TypeError):
            validate_all_extractor_inputs(
                code="code",
                classes=[],
                functions="not a list",
                ast_root=None,
                context=None,
            )


class TestErrorMessages:
    """Test that error messages are helpful and actionable."""

    def test_error_message_includes_parameter_name(self):
        """Error messages should include parameter name."""
        with pytest.raises(ValidationError) as exc_info:
            validate_code_string(None, "my_param")

        assert "my_param" in str(exc_info.value)

    def test_error_message_includes_expected_type(self):
        """Error messages should describe expected type."""
        with pytest.raises(TypeError) as exc_info:
            validate_code_string(123)

        assert "string" in str(exc_info.value)

    def test_error_message_includes_actual_type(self):
        """Error messages should describe actual type received."""
        with pytest.raises(TypeError) as exc_info:
            validate_code_string(123)

        assert "int" in str(exc_info.value)

    def test_list_error_includes_index(self):
        """List validation errors should include the problematic index."""
        invalid_list = [
            ClassInfo(name="Good", doc=None, methods=[], fields=[]),
            "bad",
            ClassInfo(name="AlsoGood", doc=None, methods=[], fields=[]),
        ]

        with pytest.raises(TypeError) as exc_info:
            validate_class_list(invalid_list)

        # Should show that item at index 1 is the problem
        assert "[1]" in str(exc_info.value)
