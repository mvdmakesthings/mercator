"""
Edge case tests for TypeScript analyzer.

Tests unusual, boundary, and error conditions to ensure robustness.
"""

import pytest
from code_analysis.analyzers.typescript import TypeScriptAnalyzer


class TestEmptyAndMinimalCases:
    """Test empty and minimal TypeScript constructs."""

    def test_empty_interface(self):
        """Test interface with no members."""
        code = """
interface Empty {
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        interfaces = [c for c in result.classes if c.kind == "interface"]
        assert len(interfaces) == 1
        assert interfaces[0].name == "Empty"
        assert len(interfaces[0].methods) == 0

    def test_interface_only_index_signature(self):
        """Test interface with only index signature."""
        code = """
interface StringMap {
    [key: string]: any;
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        interfaces = [c for c in result.classes if c.kind == "interface"]
        assert len(interfaces) == 1
        assert interfaces[0].name == "StringMap"

    def test_namespace_no_exports(self):
        """Test namespace with no exported members."""
        code = """
namespace Empty {
    const internal = "private";
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        namespaces = analyzer.extract_namespaces(analyzer.ast)
        assert len(namespaces) >= 1


class TestComplexInheritance:
    """Test complex inheritance scenarios."""

    def test_class_implements_five_interfaces(self):
        """Test class implementing multiple interfaces."""
        code = """
interface I1 { method1(): void; }
interface I2 { method2(): void; }
interface I3 { method3(): void; }
interface I4 { method4(): void; }
interface I5 { method5(): void; }

class Multi implements I1, I2, I3, I4, I5 {
    method1() {}
    method2() {}
    method3() {}
    method4() {}
    method5() {}
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        multi = next(c for c in result.classes if c.name == "Multi")
        assert multi is not None
        # Should have at least 5 methods
        assert len(multi.methods) >= 5


class TestComplexGenerics:
    """Test complex generic scenarios."""

    def test_five_type_parameters(self):
        """Test class with 5 generic type parameters."""
        code = """
class FiveGenerics<A, B, C, D, E> {
    constructor(
        public a: A,
        public b: B,
        public c: C,
        public d: D,
        public e: E
    ) {}
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        cls = result.classes[0]
        assert cls.generics is not None
        # Should capture multiple type parameters
        assert len(cls.generics) == 5

    def test_deeply_nested_conditional_type(self):
        """Test deeply nested conditional type."""
        code = """
type DeepConditional<T> = 
    T extends string ? "string" :
    T extends number ? "number" :
    T extends boolean ? "boolean" :
    T extends object ? "object" :
    "unknown";

class TypeProcessor {
    process<T>(value: DeepConditional<T>): void {}
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        assert len(result.classes) >= 1


class TestPrivateFieldCollisions:
    """Test private field name collisions in inheritance."""

    def test_same_private_field_parent_child(self):
        """Test private field with same name in parent and child."""
        code = """
class Parent {
    #value: string = "parent";
    
    getParentValue() {
        return this.#value;
    }
}

class Child extends Parent {
    #value: number = 42;
    
    getChildValue() {
        return this.#value;
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        # Should not error - private fields are scoped to class
        assert len(result.errors) == 0
        assert len(result.classes) == 2


class TestDecoratorEdgeCases:
    """Test decorator edge cases."""

    def test_decorator_with_spread_arguments(self):
        """Test decorator with spread operator in arguments."""
        code = """
function log(...args: any[]) {
    return function(target: any) {};
}

@log("a", "b", "c")
class Logged {
    @log(...["x", "y"])
    method() {}
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        # Should handle decorator arguments
        assert len(result.classes) >= 1
        
    def test_multiple_decorators_all_types(self):
        """Test decorators on class, method, field, parameter."""
        code = """
@classDecorator
class FullyDecorated {
    @propertyDecorator
    field: string = "";
    
    @methodDecorator
    method(@paramDecorator param: string): void {}
    
    @accessorDecorator
    get value(): string {
        return this.field;
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        cls = result.classes[0]
        assert cls.attributes is not None
        assert "classDecorator" in cls.attributes


class TestComplexModifiers:
    """Test complex modifier combinations."""

    def test_all_modifiers_combined(self):
        """Test method with maximum modifier combination."""
        code = """
abstract class AllModifiers {
    protected static readonly abstract async method(): Promise<void>;
    
    private static readonly override async concreteMethod(): Promise<void> {
        return Promise.resolve();
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        # Should parse without errors
        # Note: Some combinations may be invalid TypeScript but parser should handle gracefully


class TestUnionIntersectionEdgeCases:
    """Test edge cases for union and intersection types."""

    def test_field_with_complex_union(self):
        """Test field with deeply nested union type."""
        code = """
class ComplexUnion {
    value: string | number | boolean | null | undefined | { nested: string | number };
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        cls = result.classes[0]
        assert len(cls.fields) >= 1
        # Type should contain union operator
        assert "|" in cls.fields[0].type

    def test_return_type_intersection(self):
        """Test method returning intersection type."""
        code = """
type A = { a: string };
type B = { b: number };

class IntersectionReturn {
    method(): A & B {
        return { a: "test", b: 42 };
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        cls = result.classes[0]
        method = cls.methods[0]
        # Return type should contain intersection operator
        assert "&" in method.return_type


class TestMalformedCode:
    """Test graceful handling of malformed TypeScript."""

    def test_incomplete_class(self):
        """Test incomplete class declaration."""
        code = """
class Incomplete {
    method() {
        // Missing closing brace
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        # Should not crash, may have errors
        assert isinstance(result.errors, list)

    def test_invalid_decorator_syntax(self):
        """Test invalid decorator syntax."""
        code = """
@@invalid
class BadDecorator {
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        # Should not crash
        assert result is not None

    def test_incomplete_type_annotation(self):
        """Test incomplete type annotation."""
        code = """
class IncompleteType {
    field: ;
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        # Should not crash
        assert result is not None


class TestDeepNesting:
    """Test deeply nested structures."""

    def test_deeply_nested_namespace(self):
        """Test 5-level deep namespace nesting."""
        code = """
namespace Level1 {
    export namespace Level2 {
        export namespace Level3 {
            export namespace Level4 {
                export namespace Level5 {
                    export class DeepClass {
                        method() {}
                    }
                }
            }
        }
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        namespaces = analyzer.extract_namespaces(analyzer.ast)
        assert len(namespaces) > 0

    def test_deeply_nested_generic_constraint(self):
        """Test deeply nested generic constraint."""
        code = """
class Nested<T extends Record<string, Record<string, Record<string, unknown>>>> {
    process(value: T): void {}
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        assert len(result.classes) == 1


class TestAbstractMixedMembers:
    """Test abstract classes with mix of abstract and concrete members."""

    def test_abstract_class_mixed_methods(self):
        """Test abstract class with both abstract and concrete methods."""
        code = """
abstract class Mixed {
    abstract abstractMethod1(): void;
    abstract abstractMethod2(): void;
    
    concreteMethod1(): void {
        console.log("concrete");
    }
    
    abstract abstractMethod3(): void;
    
    concreteMethod2(): void {
        console.log("concrete");
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        cls = result.classes[0]
        assert cls.is_abstract is True
        
        abstract_methods = [m for m in cls.methods if m.is_abstract]
        concrete_methods = [m for m in cls.methods if not m.is_abstract]
        
        assert len(abstract_methods) == 3
        assert len(concrete_methods) == 2


class TestNamespaceMerging:
    """Test namespace merging behavior."""

    def test_namespace_multiple_declarations(self):
        """Test multiple declarations of same namespace (merging)."""
        code = """
namespace Config {
    export class Settings {}
}

namespace Config {
    export function loadSettings() {}
}

namespace Config {
    export const VERSION = "1.0";
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        namespaces = analyzer.extract_namespaces(analyzer.ast)
        # Should recognize namespace merging
        assert len([ns for ns in namespaces if ns.name == "Config"]) >= 1


class TestTypeAliasComplexity:
    """Test complex type alias scenarios."""

    def test_recursive_type_alias(self):
        """Test recursive type alias."""
        code = """
type TreeNode<T> = {
    value: T;
    children?: TreeNode<T>[];
};

class Tree {
    root: TreeNode<string>;
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        assert len(result.classes) >= 1

    def test_mapped_type(self):
        """Test mapped type."""
        code = """
type Readonly<T> = {
    readonly [P in keyof T]: T[P];
};

class Example {
    data: Readonly<{ x: number; y: number }>;
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        assert len(result.classes) >= 1


class TestAccessorEdgeCases:
    """Test getter/setter edge cases."""

    def test_readonly_getter_only(self):
        """Test readonly property with only getter."""
        code = """
class ReadOnly {
    private _value: string = "test";
    
    get value(): string {
        return this._value;
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        cls = result.classes[0]
        # Should extract getter
        getters = [m for m in cls.methods if "get" in m.attributes]
        assert len(getters) >= 1

    def test_setter_different_type_parameter(self):
        """Test setter with different parameter name than getter."""
        code = """
class SetterName {
    private _value: string = "";
    
    get value(): string {
        return this._value;
    }
    
    set value(newValue: string) {
        this._value = newValue;
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0


class TestConstructorEdgeCases:
    """Test constructor edge cases."""

    def test_constructor_parameter_properties(self):
        """Test constructor with parameter properties."""
        code = """
class ParameterProperties {
    constructor(
        public x: number,
        protected y: number,
        private z: number,
        readonly w: number
    ) {}
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        cls = result.classes[0]
        # Parameter properties should be extracted as fields
        assert len(cls.fields) >= 4

    def test_protected_constructor_singleton(self):
        """Test protected constructor (singleton pattern)."""
        code = """
class Singleton {
    private static instance: Singleton;
    
    protected constructor() {}
    
    static getInstance(): Singleton {
        if (!Singleton.instance) {
            Singleton.instance = new Singleton();
        }
        return Singleton.instance;
    }
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        cls = result.classes[0]
        constructor = next(m for m in cls.methods if m.name == "constructor")
        assert "protected" in constructor.access.lower()


class TestOptionalChaining:
    """Test optional chaining and nullish coalescing."""

    def test_optional_properties(self):
        """Test interface with optional properties."""
        code = """
interface Config {
    required: string;
    optional?: number;
    nested?: {
        value?: string;
    };
}

class ConfigHandler {
    process(config: Config): void {}
}
"""
        analyzer = TypeScriptAnalyzer("test.ts", code)
        result = analyzer.analyze()

        assert len(result.errors) == 0
        interfaces = [c for c in result.classes if c.kind == "interface"]
        assert len(interfaces) >= 1
