"""
Tests for APISurfaceExtractor.

This module tests API surface area calculation, which counts public
methods, fields, and properties per class.
"""

import pytest

from code_analysis.metrics.extractors.api_surface import APISurfaceExtractor
from code_analysis.models import ClassInfo, FieldInfo, FunctionInfo


class TestAPISurfaceExtractor:
    """Test suite for APISurfaceExtractor."""

    def setup_method(self):
        """Set up test fixtures."""
        self.extractor = APISurfaceExtractor()

    def test_extract_empty_code(self):
        """Test extraction with no classes."""
        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 0
        assert result["api_surface_area_per_class"] == {}

    def test_extract_class_with_no_public_members(self):
        """Test class with only private members."""
        private_method = FunctionInfo(
            name="privateMethod",
            signature="private void privateMethod()",
            doc=None,
            metrics=None,
            access="private",
            parameters=[],
        )

        private_field = FieldInfo(
            name="privateField",
            type="int",
            doc=None,
            access="private",
        )

        cls = ClassInfo(
            name="PrivateClass",
            doc=None,
            methods=[private_method],
            fields=[private_field],
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 0
        assert result["api_surface_area_per_class"] == {}

    def test_extract_class_with_only_public_methods(self):
        """Test class with only public methods."""
        method1 = FunctionInfo(
            name="method1",
            signature="public void method1()",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        method2 = FunctionInfo(
            name="method2",
            signature="public void method2()",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method1, method2],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 2
        assert result["api_surface_area_per_class"]["TestClass"] == 2

    def test_extract_class_with_only_public_fields(self):
        """Test class with only public fields."""
        field1 = FieldInfo(name="field1", type="int", doc=None, access="public")
        field2 = FieldInfo(name="field2", type="string", doc=None, access="public")

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[],
            fields=[field1, field2],
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 2
        assert result["api_surface_area_per_class"]["TestClass"] == 2

    def test_extract_class_with_mixed_access_modifiers(self):
        """Test class with mixed public/private members."""
        public_method = FunctionInfo(
            name="publicMethod",
            signature="public void publicMethod()",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        private_method = FunctionInfo(
            name="privateMethod",
            signature="private void privateMethod()",
            doc=None,
            metrics=None,
            access="private",
            parameters=[],
        )

        protected_method = FunctionInfo(
            name="protectedMethod",
            signature="protected void protectedMethod()",
            doc=None,
            metrics=None,
            access="protected",
            parameters=[],
        )

        public_field = FieldInfo(name="publicField", type="int", doc=None, access="public")
        private_field = FieldInfo(name="privateField", type="int", doc=None, access="private")

        cls = ClassInfo(
            name="MixedClass",
            doc=None,
            methods=[public_method, private_method, protected_method],
            fields=[public_field, private_field],
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Only 1 public method + 1 public field = 2
        assert result["total_api_surface_area"] == 2
        assert result["api_surface_area_per_class"]["MixedClass"] == 2

    def test_extract_multiple_classes(self):
        """Test extraction with multiple classes."""
        # Class 1: 2 public methods
        cls1_method1 = FunctionInfo(name="m1", signature="public void m1()", doc=None, metrics=None, access="public", parameters=[])
        cls1_method2 = FunctionInfo(name="m2", signature="public void m2()", doc=None, metrics=None, access="public", parameters=[])
        cls1 = ClassInfo(name="Class1", doc=None, methods=[cls1_method1, cls1_method2], fields=None, bases=None)

        # Class 2: 3 public fields
        cls2_field1 = FieldInfo(name="f1", type="int", doc=None, access="public")
        cls2_field2 = FieldInfo(name="f2", type="int", doc=None, access="public")
        cls2_field3 = FieldInfo(name="f3", type="int", doc=None, access="public")
        cls2 = ClassInfo(name="Class2", doc=None, methods=[], fields=[cls2_field1, cls2_field2, cls2_field3], bases=None)

        result = self.extractor.extract(
            code="",
            classes=[cls1, cls2],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 5  # 2 + 3
        assert result["api_surface_area_per_class"]["Class1"] == 2
        assert result["api_surface_area_per_class"]["Class2"] == 3

    def test_extract_excludes_constructors_csharp(self):
        """Test that C# constructors are excluded from API surface."""
        constructor = FunctionInfo(
            name="TestClass",  # Constructor name matches class name
            signature="public TestClass()",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        regular_method = FunctionInfo(
            name="doSomething",
            signature="public void doSomething()",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[constructor, regular_method],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Only regular_method counts, constructor excluded
        assert result["total_api_surface_area"] == 1
        assert result["api_surface_area_per_class"]["TestClass"] == 1

    def test_extract_excludes_constructors_python(self):
        """Test that Python __init__ is excluded from API surface."""
        init_method = FunctionInfo(
            name="__init__",
            signature="def __init__(self):",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        regular_method = FunctionInfo(
            name="do_something",
            signature="def do_something(self):",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[init_method, regular_method],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 1
        assert result["api_surface_area_per_class"]["TestClass"] == 1

    def test_extract_excludes_constructors_javascript(self):
        """Test that JavaScript constructors are excluded from API surface."""
        constructor = FunctionInfo(
            name="constructor",
            signature="constructor()",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        regular_method = FunctionInfo(
            name="doSomething",
            signature="doSomething()",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[constructor, regular_method],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 1
        assert result["api_surface_area_per_class"]["TestClass"] == 1

    def test_extract_excludes_constructors_ruby(self):
        """Test that Ruby initialize is excluded from API surface."""
        initialize_method = FunctionInfo(
            name="initialize",
            signature="def initialize",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        regular_method = FunctionInfo(
            name="do_something",
            signature="def do_something",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[initialize_method, regular_method],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 1
        assert result["api_surface_area_per_class"]["TestClass"] == 1

    def test_extract_handles_null_access_modifier(self):
        """Test handling of methods/fields with no access modifier."""
        method_no_access = FunctionInfo(
            name="method",
            signature="void method()",
            doc=None,
            metrics=None,
            access=None,  # No access modifier
            parameters=[],
        )

        field_no_access = FieldInfo(
            name="field",
            type="int",
            doc=None,
            access=None,  # No access modifier
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method_no_access],
            fields=[field_no_access],
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # With access=None, they shouldn't be counted as public
        assert result["total_api_surface_area"] == 0
        assert result["api_surface_area_per_class"] == {}

    def test_extract_handles_empty_string_access_modifier(self):
        """Test handling of empty string access modifier (common in Python)."""
        method_empty_access = FunctionInfo(
            name="method",
            signature="def method(self):",
            doc=None,
            metrics=None,
            access="",  # Empty string (Python default)
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method_empty_access],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Empty string should be treated as public
        assert result["total_api_surface_area"] == 1
        assert result["api_surface_area_per_class"]["TestClass"] == 1

    def test_extract_case_insensitive_access_modifiers(self):
        """Test that access modifiers are case-insensitive."""
        method_uppercase = FunctionInfo(
            name="method1",
            signature="PUBLIC void method1()",
            doc=None,
            metrics=None,
            access="PUBLIC",
            parameters=[],
        )

        method_mixedcase = FunctionInfo(
            name="method2",
            signature="Public void method2()",
            doc=None,
            metrics=None,
            access="Public",
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[method_uppercase, method_mixedcase],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 2
        assert result["api_surface_area_per_class"]["TestClass"] == 2

    def test_extract_handles_internal_and_protected_internal(self):
        """Test that internal and protected internal are not counted as public."""
        internal_method = FunctionInfo(
            name="internalMethod",
            signature="internal void internalMethod()",
            doc=None,
            metrics=None,
            access="internal",
            parameters=[],
        )

        protected_internal_method = FunctionInfo(
            name="protectedInternalMethod",
            signature="protected internal void protectedInternalMethod()",
            doc=None,
            metrics=None,
            access="protected internal",
            parameters=[],
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[internal_method, protected_internal_method],
            fields=None,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # internal and protected internal are not public
        assert result["total_api_surface_area"] == 0
        assert result["api_surface_area_per_class"] == {}

    def test_extract_ignores_standalone_functions(self):
        """Test that standalone functions (not in classes) are ignored."""
        standalone_func = FunctionInfo(
            name="standaloneFunction",
            signature="public void standaloneFunction()",
            doc=None,
            metrics=None,
            access="public",
            parameters=[],
        )

        result = self.extractor.extract(
            code="",
            classes=[],
            functions=[standalone_func],
            ast_root=None,
            context=None,
        )

        # Standalone functions don't contribute to class API surface
        assert result["total_api_surface_area"] == 0
        assert result["api_surface_area_per_class"] == {}

    def test_extract_handles_properties(self):
        """Test that properties are counted in API surface."""
        property_field = FieldInfo(
            name="Name",
            type="string",
            doc=None,
            access="public",
            is_property=True,
        )

        regular_field = FieldInfo(
            name="age",
            type="int",
            doc=None,
            access="public",
            is_property=False,
        )

        cls = ClassInfo(
            name="TestClass",
            doc=None,
            methods=[],
            fields=[property_field, regular_field],
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        # Both property and regular field count
        assert result["total_api_surface_area"] == 2
        assert result["api_surface_area_per_class"]["TestClass"] == 2

    def test_extractor_has_correct_metadata(self):
        """Test that extractor has correct name and dependencies."""
        assert self.extractor.name == "api_surface"
        assert self.extractor.depends_on == []

    def test_extract_large_api_surface(self):
        """Test extraction with a class having many public members."""
        methods = [
            FunctionInfo(
                name=f"method{i}",
                signature=f"public void method{i}()",
                doc=None,
                metrics=None,
                access="public",
                parameters=[],
            )
            for i in range(20)
        ]

        fields = [
            FieldInfo(name=f"field{i}", type="int", doc=None, access="public")
            for i in range(15)
        ]

        cls = ClassInfo(
            name="LargeClass",
            doc=None,
            methods=methods,
            fields=fields,
            bases=None,
        )

        result = self.extractor.extract(
            code="",
            classes=[cls],
            functions=[],
            ast_root=None,
            context=None,
        )

        assert result["total_api_surface_area"] == 35  # 20 methods + 15 fields
        assert result["api_surface_area_per_class"]["LargeClass"] == 35
