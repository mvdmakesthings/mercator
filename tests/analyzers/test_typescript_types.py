"""
Tests for TypeScript type extraction utilities.

This module tests the TypeScriptTypeExtractor class which extracts complex
TypeScript type information from Tree-sitter AST nodes.
"""

import pytest

from code_analysis.analyzers.typescript import TypeScriptAnalyzer
from code_analysis.analyzers.typescript_types import TypeScriptTypeExtractor


class TestTypeScriptTypeExtractor:
    """Tests for TypeScriptTypeExtractor class."""

    @pytest.fixture
    def analyzer(self):
        """Create a TypeScript analyzer for testing."""
        code = "class Test {}"
        return TypeScriptAnalyzer("test.ts", code)

    @pytest.fixture
    def extractor(self, analyzer):
        """Create a type extractor instance."""
        return TypeScriptTypeExtractor(analyzer)

    def test_extract_simple_type_parameter(self, analyzer, extractor):
        """Test extraction of simple generic type parameter."""
        code = "class Container<T> { value: T; }"
        analyzer.code = code
        analyzer._ast = None  # Force re-parse

        root = analyzer.ast
        # Find type_parameters node
        type_params_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "type_parameters":
                type_params_node = node[0]
                break

        assert type_params_node is not None
        result = extractor.extract_type_parameters(type_params_node)

        assert len(result) == 1
        assert result[0]["name"] == "T"
        assert result[0]["constraint"] is None
        assert result[0]["default"] is None

    def test_extract_constrained_type_parameter(self, analyzer, extractor):
        """Test extraction of type parameter with constraint."""
        code = "class Repository<T extends BaseEntity> {}"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        type_params_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "type_parameters":
                type_params_node = node[0]
                break

        assert type_params_node is not None
        result = extractor.extract_type_parameters(type_params_node)

        assert len(result) == 1
        assert result[0]["name"] == "T"
        assert result[0]["constraint"] is not None
        assert result[0]["constraint"]["type"] == "reference"
        assert result[0]["constraint"]["name"] == "BaseEntity"

    def test_extract_type_parameter_with_default(self, analyzer, extractor):
        """Test extraction of type parameter with default value."""
        code = "class Cache<T = string> {}"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        type_params_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "type_parameters":
                type_params_node = node[0]
                break

        assert type_params_node is not None
        result = extractor.extract_type_parameters(type_params_node)

        assert len(result) == 1
        assert result[0]["name"] == "T"
        assert result[0]["default"] is not None
        assert result[0]["default"]["type"] == "predefined"
        assert result[0]["default"]["name"] == "string"

    def test_extract_multiple_type_parameters(self, analyzer, extractor):
        """Test extraction of multiple type parameters."""
        code = "class KeyValuePair<K, V> {}"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        type_params_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "type_parameters":
                type_params_node = node[0]
                break

        assert type_params_node is not None
        result = extractor.extract_type_parameters(type_params_node)

        assert len(result) == 2
        assert result[0]["name"] == "K"
        assert result[1]["name"] == "V"

    def test_extract_union_type(self, analyzer, extractor):
        """Test extraction of union type."""
        code = "type Value = string | number | boolean;"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        # Find union_type node
        union_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "union_type":
                union_node = node[0]
                break

        assert union_node is not None
        result = extractor.extract_union_type(union_node)

        assert result["type"] == "union"
        assert len(result["types"]) == 3
        assert result["types"][0]["type"] == "predefined"
        assert result["types"][0]["name"] == "string"
        assert result["types"][1]["name"] == "number"
        assert result["types"][2]["name"] == "boolean"

    def test_extract_intersection_type(self, analyzer, extractor):
        """Test extraction of intersection type."""
        code = "type Combined = TypeA & TypeB & TypeC;"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        intersection_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "intersection_type":
                intersection_node = node[0]
                break

        assert intersection_node is not None
        result = extractor.extract_intersection_type(intersection_node)

        assert result["type"] == "intersection"
        assert len(result["types"]) == 3
        assert result["types"][0]["type"] == "reference"
        assert result["types"][0]["name"] == "TypeA"

    def test_extract_tuple_type(self, analyzer, extractor):
        """Test extraction of tuple type."""
        code = "type Tuple = [string, number, boolean];"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        tuple_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "tuple_type":
                tuple_node = node[0]
                break

        assert tuple_node is not None
        result = extractor.extract_tuple_type(tuple_node)

        assert result["type"] == "tuple"
        assert len(result["elements"]) == 3
        assert result["elements"][0]["kind"] == "required"
        assert result["elements"][0]["type"]["name"] == "string"

    def test_extract_array_type(self, analyzer, extractor):
        """Test extraction of array type."""
        code = "type Numbers = number[];"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        array_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "array_type":
                array_node = node[0]
                break

        assert array_node is not None
        result = extractor._extract_array_type(array_node)

        assert result["type"] == "array"
        assert result["elementType"]["type"] == "predefined"
        assert result["elementType"]["name"] == "number"

    def test_extract_generic_type(self, analyzer, extractor):
        """Test extraction of generic type with type arguments."""
        code = "type Items = Array<string>;"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        generic_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "generic_type":
                generic_node = node[0]
                break

        assert generic_node is not None
        result = extractor._extract_generic_type(generic_node)

        assert result["type"] == "generic"
        assert result["name"] == "Array"
        assert len(result["typeArguments"]) == 1
        assert result["typeArguments"][0]["type"] == "predefined"
        assert result["typeArguments"][0]["name"] == "string"

    def test_extract_function_type(self, analyzer, extractor):
        """Test extraction of function type."""
        code = "type Callback = (value: string) => number;"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        function_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "function_type":
                function_node = node[0]
                break

        assert function_node is not None
        result = extractor._extract_function_type(function_node)

        assert result["type"] == "function"
        assert len(result["parameters"]) == 1
        assert result["parameters"][0]["name"] == "value"
        assert result["returnType"]["type"] == "predefined"
        assert result["returnType"]["name"] == "number"

    def test_extract_keyof_type(self, analyzer, extractor):
        """Test extraction of keyof type."""
        code = "type Keys = keyof MyType;"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        keyof_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "index_type_query":
                keyof_node = node[0]
                break

        assert keyof_node is not None
        result = extractor.extract_index_type_query(keyof_node)

        assert result["type"] == "keyof"
        assert result["target"]["type"] == "reference"
        assert result["target"]["name"] == "MyType"

    def test_extract_lookup_type(self, analyzer, extractor):
        """Test extraction of lookup/indexed access type."""
        code = "type Value = MyType[KeyType];"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        lookup_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "lookup_type":
                lookup_node = node[0]
                break

        assert lookup_node is not None
        result = extractor.extract_lookup_type(lookup_node)

        assert result["type"] == "lookup"
        assert result["object"]["type"] == "reference"
        assert result["object"]["name"] == "MyType"
        assert result["index"]["type"] == "reference"
        assert result["index"]["name"] == "KeyType"

    def test_extract_readonly_type(self, analyzer, extractor):
        """Test extraction of readonly type."""
        code = "type ReadonlyArray = readonly string[];"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        readonly_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "readonly_type":
                readonly_node = node[0]
                break

        assert readonly_node is not None
        result = extractor._extract_readonly_type(readonly_node)

        assert result["type"] == "readonly"
        assert result["innerType"]["type"] == "array"

    def test_extract_type_annotation(self, analyzer, extractor):
        """Test extraction of type annotation."""
        code = "const value: string | number = 'test';"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        type_annotation_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "type_annotation":
                type_annotation_node = node[0]
                break

        assert type_annotation_node is not None
        result = extractor.extract_type_annotation(type_annotation_node)

        assert result is not None
        assert result["type"] == "union"
        assert len(result["types"]) == 2

    def test_extract_complex_constraint(self, analyzer, extractor):
        """Test extraction of complex type constraint."""
        code = "class Processor<T extends Record<string, unknown>> {}"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        type_params_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "type_parameters":
                type_params_node = node[0]
                break

        assert type_params_node is not None
        result = extractor.extract_type_parameters(type_params_node)

        assert len(result) == 1
        assert result[0]["name"] == "T"
        assert result[0]["constraint"] is not None
        # The constraint should be a generic type (Record<...>)
        constraint = result[0]["constraint"]
        assert constraint["type"] == "generic"
        assert constraint["name"] == "Record"

    def test_extract_object_type(self, analyzer, extractor):
        """Test extraction of object type with properties and methods."""
        code = "type Person = { name: string; age: number; greet(): void; };"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        object_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "object_type":
                object_node = node[0]
                break

        assert object_node is not None
        result = extractor._extract_object_type(object_node)

        assert result["type"] == "object"
        assert len(result["members"]) == 3
        # Check property
        prop_member = next(m for m in result["members"] if m.get("kind") == "property")
        assert prop_member["name"] == "name"
        # Check method
        method_member = next(m for m in result["members"] if m.get("kind") == "method")
        assert method_member["name"] == "greet"

    def test_extract_conditional_type(self, analyzer, extractor):
        """Test extraction of conditional type."""
        code = "type Unwrap<T> = T extends Promise<infer U> ? U : T;"
        analyzer.code = code
        analyzer._ast = None

        root = analyzer.ast
        conditional_node = None
        for node in analyzer.walk_ast(root):
            if analyzer.get_node_type(node[0]) == "conditional_type":
                conditional_node = node[0]
                break

        assert conditional_node is not None
        result = extractor.extract_conditional_type(conditional_node)

        assert result["type"] == "conditional"
        assert result["check"] is not None
        assert result["extends"] is not None
        assert result["trueType"] is not None
        assert result["falseType"] is not None


class TestTypeScriptAnalyzerTypeIntegration:
    """Tests for TypeScript analyzer integration with type extractor."""

    def test_class_with_generic_type_parameters(self):
        """Test that class extraction uses type extractor for generics."""
        code = """
class Repository<T extends BaseEntity> {
    private items: T[] = [];

    add(item: T): void {
        this.items.push(item);
    }

    findById(id: string): T | undefined {
        return this.items.find(i => i.id === id);
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.classes) == 1
        cls = result.classes[0]
        assert cls.name == "Repository"
        assert cls.generics is not None
        assert len(cls.generics) == 1
        # Should have full constraint info
        assert "extends" in cls.generics[0]
        assert "BaseEntity" in cls.generics[0]

    def test_field_with_complex_type(self):
        """Test that field types are extracted correctly."""
        code = """
class DataStore {
    private cache: Map<string, Array<number | string>>;
    readonly config: { timeout: number; retries?: number };
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.classes) == 1
        cls = result.classes[0]
        assert cls.fields is not None
        assert len(cls.fields) >= 1

        # Check that complex types are extracted
        cache_field = next((f for f in cls.fields if f.name == "cache"), None)
        assert cache_field is not None
        assert "Map" in cache_field.type

    def test_method_with_complex_return_type(self):
        """Test that method return types are extracted correctly."""
        code = """
class AsyncService {
    async fetchData(): Promise<{ data: string[]; total: number }> {
        return { data: [], total: 0 };
    }

    getCallback(): (value: string) => number {
        return (v) => parseInt(v);
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.classes) == 1
        cls = result.classes[0]
        assert len(cls.methods) == 2

        # Check Promise return type
        fetch_method = next((m for m in cls.methods if m.name == "fetchData"), None)
        assert fetch_method is not None
        assert "Promise" in fetch_method.return_type

        # Check function type return
        callback_method = next((m for m in cls.methods if m.name == "getCallback"), None)
        assert callback_method is not None
        assert "=>" in callback_method.return_type

    def test_union_type_extraction(self):
        """Test extraction of union types in fields and return types."""
        code = """
class Validator {
    result: string | number | boolean;

    validate(value: any): string | Error {
        return "valid";
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.classes) == 1
        cls = result.classes[0]

        # Check field union type
        result_field = next((f for f in cls.fields if f.name == "result"), None)
        assert result_field is not None
        assert "|" in result_field.type

        # Check method return union type
        validate_method = next((m for m in cls.methods if m.name == "validate"), None)
        assert validate_method is not None
        assert "|" in validate_method.return_type
