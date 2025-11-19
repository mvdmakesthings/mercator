"""
Tests for TypeScript analyzer - Core functionality.
Covers basic parsing, classes, functions, methods, properties, and fundamental TypeScript features.
"""

import pytest
from code_analysis.analyzers.typescript import TypeScriptAnalyzer
from code_analysis.models import ClassInfo, FunctionInfo


def test_typescript_analyzer_initialization():
    """Test TypeScript analyzer initialization."""
    analyzer = TypeScriptAnalyzer("/test/file.ts", "")
    assert analyzer.get_language() == "typescript"
    # TypeScript includes interface and abstract class declarations
    assert "class_declaration" in analyzer.get_class_node_types()


def test_class_inheritance():
    """Test extraction of TypeScript classes with inheritance."""
    code = '''class Entity {
    public id: string;
}

class Person extends Entity {
    public name: string;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 2

    # Check Person class inheritance
    person = next(c for c in classes if c.name == "Person")
    assert isinstance(person, ClassInfo)
    assert person.bases == ["Entity"]


def test_function_with_return_types():
    """Test extraction of TypeScript functions with explicit return type annotations."""
    code = '''function formatDate(date: Date, format: string): string {
    return date.toString();
}

function add(a: number, b: number): number {
    return a + b;
}

function greet(name: string): void {
    console.log("Hello, " + name);
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 3

    # Check formatDate function
    format_fn = next(f for f in functions if f.name == "formatDate")
    assert isinstance(format_fn, FunctionInfo)
    assert format_fn.return_type == "string"

    # Check add function
    add_fn = next(f for f in functions if f.name == "add")
    assert isinstance(add_fn, FunctionInfo)
    assert add_fn.return_type == "number"

    # Check greet function with void return type
    greet_fn = next(f for f in functions if f.name == "greet")
    assert isinstance(greet_fn, FunctionInfo)
    assert greet_fn.return_type == "void"


def test_method_return_types():
    """Test extraction of return types from class methods."""
    code = '''class Calculator {
    public add(a: number, b: number): number {
        return a + b;
    }

    public getResult(): string {
        return "result";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    calc_class = classes[0]
    assert len(calc_class.methods) == 2

    # Check add method return type
    add_method = next(m for m in calc_class.methods if m.name == "add")
    assert add_method.return_type == "number"

    # Check getResult method return type
    get_result = next(m for m in calc_class.methods if m.name == "getResult")
    assert get_result.return_type == "string"


def test_parameter_extraction():
    """Test extraction of parameters with TypeScript type annotations."""
    code = '''function test(required: string, optional?: number, defaultVal: boolean = false) {
    return true;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    func = functions[0]
    assert func.parameters is not None
    assert len(func.parameters) >= 1

    # At least the required parameter should be extracted
    param_names = [p.name for p in func.parameters]
    assert "required" in param_names or "optional" in param_names or "defaultVal" in param_names


def test_dependency_extraction():
    """Test extraction of TypeScript import dependencies."""
    code = '''import { Something } from './local-module';
import DefaultThing from 'default-module';
import * as Everything from 'everything-module';

function main() {}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    deps = analyzer.extract_dependencies()

    assert len(deps) >= 3
    assert './local-module' in deps
    assert 'default-module' in deps
    assert 'everything-module' in deps


def test_complete_analysis():
    """Test complete analysis of a TypeScript file."""
    code = '''import { DateTime } from 'luxon';

class Person {
    constructor(private name: string, private age: number) {}

    public greet(): string {
        return "Hello";
    }
}

function createPerson(name: string, age: number): Person {
    return new Person(name, age);
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    assert result.language == "typescript"
    assert result.filepath == "/test/file.ts"

    # Check classes
    assert len(result.classes) == 1
    person_class = result.classes[0]
    assert person_class.name == "Person"
    assert len(person_class.methods) >= 1

    # Check functions
    assert len(result.functions) == 1
    create_func = result.functions[0]
    assert create_func.name == "createPerson"
    assert create_func.return_type == "Person"

    # Check dependencies
    assert len(result.dependencies) >= 1
    assert "luxon" in result.dependencies

    # Check metrics and code smells
    assert result.metrics is not None
    assert isinstance(result.code_smells, list)


def test_error_handling():
    """Test error handling in TypeScript analyzer."""
    code = '''class Test {
    method() {}
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    assert result is not None
    assert isinstance(result.classes, list)
    assert isinstance(result.functions, list)


def test_async_functions():
    """Test extraction of async functions in TypeScript."""
    code = '''async function fetchData(url: string): Promise<string> {
    return "data";
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 1
    fetch_fn = functions[0]
    assert fetch_fn.name == "fetchData"
    assert fetch_fn.return_type is not None
    assert "Promise" in fetch_fn.return_type


def test_constructor_with_parameters():
    """Test extraction of constructor with typed parameters."""
    code = '''class Person {
    constructor(public firstName: string, public lastName: string, private age: number) {}
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    person_class = classes[0]

    # Should extract constructor
    constructor = next((m for m in person_class.methods if m.name == "constructor"), None)
    assert constructor is not None


def test_static_methods():
    """Test extraction of static methods in TypeScript."""
    code = '''class MathUtils {
    public static add(a: number, b: number): number {
        return a + b;
    }

    public instanceMethod(): void {
        return;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    math_class = classes[0]

    # Should extract all methods (static and instance)
    assert len(math_class.methods) >= 2
    method_names = [m.name for m in math_class.methods]
    assert "add" in method_names
    assert "instanceMethod" in method_names


def test_generic_extraction_from_sample_file():
    """Test using the actual sample TypeScript file."""
    import os
    sample_path = "/Users/michael.vandyke@fidelitylife.com/Dev/mercator/tests/code_samples/sample.ts"

    if not os.path.exists(sample_path):
        pytest.skip("Sample TypeScript file not found")

    with open(sample_path, 'r') as f:
        code = f.read()

    analyzer = TypeScriptAnalyzer(sample_path, code)
    classes = analyzer.extract_classes(analyzer.ast)

    # The sample file has several classes with generics
    generic_classes = [c for c in classes if c.generics]
    assert len(generic_classes) > 0, "Sample file should have classes with generics"


def test_access_modifiers():
    """Test extraction of methods with various access modifiers."""
    code = '''class AccessTest {
    public publicField: string;
    private privateField: number;
    protected protectedField: boolean;

    public publicMethod(): void {}
    private privateMethod(): void {}
    protected protectedMethod(): void {}

    readonly readonlyField: string = "test";
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    access_test = classes[0]

    # Should extract fields and methods regardless of access modifier
    assert access_test.fields is not None
    assert len(access_test.fields) >= 3
    assert len(access_test.methods) >= 3


def test_abstract_classes():
    """Test extraction of abstract classes and methods."""
    code = '''abstract class Animal {
    abstract makeSound(): string;

    move(): void {
        console.log("Moving...");
    }
}

class Dog extends Animal {
    makeSound(): string {
        return "Woof";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 2

    animal = next((c for c in classes if c.name == "Animal"), None)
    assert animal is not None
    assert len(animal.methods) >= 2

    dog = next((c for c in classes if c.name == "Dog"), None)
    assert dog is not None
    assert dog.bases == ["Animal"]


def test_async_await():
    """Test extraction of async functions and methods."""
    code = '''class AsyncService {
    async fetchData(url: string): Promise<string> {
        const response = await fetch(url);
        return response.text();
    }

    async processMultiple(...urls: string[]): Promise<string[]> {
        return Promise.all(urls.map(url => this.fetchData(url)));
    }
}

async function globalAsync(): Promise<void> {
    console.log("async");
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    # Check async class methods
    service = result.classes[0]
    fetch_data = next((m for m in service.methods if m.name == "fetchData"), None)
    assert fetch_data is not None
    assert fetch_data.return_type is not None
    assert "Promise" in fetch_data.return_type

    # Check async function
    global_async = next((f for f in result.functions if f.name == "globalAsync"), None)
    assert global_async is not None
    assert global_async.return_type is not None
    assert "Promise" in global_async.return_type


def test_empty_class():
    """Test extraction of empty TypeScript class."""
    code = '''class EmptyClass {
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    empty = classes[0]
    assert empty.name == "EmptyClass"
    assert len(empty.methods) == 0
    assert empty.fields is not None
    assert len(empty.fields) == 0


def test_optional_parameters():
    """Test extraction of optional parameters."""
    code = '''function greet(name: string, title?: string, suffix?: string): string {
    return title ? `${title} ${name}` : name;
}

class Greeter {
    greet(name: string, formal?: boolean): string {
        return formal ? `Hello, ${name}` : `Hi ${name}`;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    # Check function with optional params
    greet_fn = result.functions[0]
    assert greet_fn.name == "greet"
    assert greet_fn.parameters is not None
    assert len(greet_fn.parameters) >= 1

    # Check method with optional params
    greeter = result.classes[0]
    greet_method = greeter.methods[0]
    assert greet_method.parameters is not None
    assert len(greet_method.parameters) >= 1


def test_enum_handling():
    """Test that enums don't break analyzer."""
    code = '''enum Color {
    Red,
    Green,
    Blue
}

class ColorManager {
    getColor(color: Color): string {
        return Color[color];
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    # Enums might not be extracted, but classes should be
    manager = next((c for c in result.classes if c.name == "ColorManager"), None)
    assert manager is not None


def test_abstract_class_with_is_abstract_flag():
    """Test that abstract classes are marked with is_abstract=True."""
    code = '''abstract class AbstractShape {
    abstract area(): number;
    abstract perimeter(): number;

    public describe(): string {
        return "A shape";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    shape_class = classes[0]
    assert shape_class.name == "AbstractShape"
    assert shape_class.is_abstract is True
    assert len(shape_class.methods) == 3

    # Check abstract methods have is_abstract=True
    area_method = next((m for m in shape_class.methods if m.name == "area"), None)
    assert area_method is not None
    assert area_method.is_abstract is True
    assert area_method.return_type == "number"

    perimeter_method = next((m for m in shape_class.methods if m.name == "perimeter"), None)
    assert perimeter_method is not None
    assert perimeter_method.is_abstract is True
    assert perimeter_method.return_type == "number"

    # Check concrete method has is_abstract=False
    describe_method = next((m for m in shape_class.methods if m.name == "describe"), None)
    assert describe_method is not None
    assert describe_method.is_abstract is False
    assert describe_method.return_type == "string"


def test_concrete_class_not_abstract():
    """Test that concrete (non-abstract) classes have is_abstract=False."""
    code = '''class Circle {
    constructor(private radius: number) {}

    area(): number {
        return Math.PI * this.radius * this.radius;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    circle_class = classes[0]
    assert circle_class.name == "Circle"
    assert circle_class.is_abstract is False

    # Methods should not be abstract
    area_method = next((m for m in circle_class.methods if m.name == "area"), None)
    if area_method:
        assert area_method.is_abstract is False


def test_abstract_class_inheritance():
    """Test abstract class that extends another class."""
    code = '''abstract class Animal {
    abstract makeSound(): string;

    move(): void {
        console.log("Moving...");
    }
}

class Dog extends Animal {
    makeSound(): string {
        return "Woof!";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 2

    # Check abstract class
    animal_class = next((c for c in classes if c.name == "Animal"), None)
    assert animal_class is not None
    assert animal_class.is_abstract is True

    # Check that abstract method is marked
    make_sound = next((m for m in animal_class.methods if m.name == "makeSound"), None)
    assert make_sound is not None
    assert make_sound.is_abstract is True

    # Check that concrete method is not marked as abstract
    move = next((m for m in animal_class.methods if m.name == "move"), None)
    assert move is not None
    assert move.is_abstract is False

    # Check concrete subclass
    dog_class = next((c for c in classes if c.name == "Dog"), None)
    assert dog_class is not None
    assert dog_class.is_abstract is False
    assert dog_class.bases == ["Animal"]

    # Check that Dog's makeSound implementation is not abstract
    dog_make_sound = next((m for m in dog_class.methods if m.name == "makeSound"), None)
    assert dog_make_sound is not None
    assert dog_make_sound.is_abstract is False


def test_method_access_modifiers():
    """Test extraction of access modifiers from TypeScript methods."""
    code = '''class AccessTest {
    public publicMethod(): void {}
    private privateMethod(): void {}
    protected protectedMethod(): void {}
    implicitPublicMethod(): void {}
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    access_test = classes[0]
    assert len(access_test.methods) == 4

    # Check public method
    public_method = next((m for m in access_test.methods if m.name == "publicMethod"), None)
    assert public_method is not None
    assert public_method.access == "public"

    # Check private method
    private_method = next((m for m in access_test.methods if m.name == "privateMethod"), None)
    assert private_method is not None
    assert private_method.access == "private"

    # Check protected method
    protected_method = next((m for m in access_test.methods if m.name == "protectedMethod"), None)
    assert protected_method is not None
    assert protected_method.access == "protected"

    # Check implicit public method (no modifier means public in TypeScript)
    implicit_method = next((m for m in access_test.methods if m.name == "implicitPublicMethod"), None)
    assert implicit_method is not None
    assert implicit_method.access == "public"


def test_field_access_modifiers():
    """Test extraction of access modifiers from TypeScript fields."""
    code = '''class FieldTest {
    public publicField: string;
    private privateField: number;
    protected protectedField: boolean;
    implicitPublicField: string;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    field_test = classes[0]
    assert field_test.fields is not None
    assert len(field_test.fields) == 4

    # Check public field
    public_field = next((f for f in field_test.fields if f.name == "publicField"), None)
    assert public_field is not None
    assert public_field.access == "public"
    assert public_field.type == "string"

    # Check private field
    private_field = next((f for f in field_test.fields if f.name == "privateField"), None)
    assert private_field is not None
    assert private_field.access == "private"
    assert private_field.type == "number"

    # Check protected field
    protected_field = next((f for f in field_test.fields if f.name == "protectedField"), None)
    assert protected_field is not None
    assert protected_field.access == "protected"
    assert protected_field.type == "boolean"

    # Check implicit public field (no modifier means public in TypeScript)
    implicit_field = next((f for f in field_test.fields if f.name == "implicitPublicField"), None)
    assert implicit_field is not None
    assert implicit_field.access == "public"


def test_readonly_modifier():
    """Test extraction of readonly modifier from TypeScript fields."""
    code = '''class ReadonlyTest {
    readonly readonlyField: string;
    public readonly publicReadonly: number;
    private readonly privateReadonly: boolean;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    readonly_test = classes[0]
    assert readonly_test.fields is not None
    assert len(readonly_test.fields) == 3

    # Check readonly field (implicitly public)
    readonly_field = next((f for f in readonly_test.fields if f.name == "readonlyField"), None)
    assert readonly_field is not None
    assert readonly_field.access == "public readonly"

    # Check public readonly field
    public_readonly = next((f for f in readonly_test.fields if f.name == "publicReadonly"), None)
    assert public_readonly is not None
    assert public_readonly.access == "public readonly"

    # Check private readonly field
    private_readonly = next((f for f in readonly_test.fields if f.name == "privateReadonly"), None)
    assert private_readonly is not None
    assert private_readonly.access == "private readonly"


def test_mixed_access_modifiers():
    """Test class with mixed access modifiers on methods and fields."""
    code = '''class MixedAccessTest {
    private name: string;
    protected age: number;
    public readonly id: string;

    constructor(name: string, age: number, id: string) {
        this.name = name;
        this.age = age;
        this.id = id;
    }

    public getName(): string {
        return this.name;
    }

    protected getAge(): number {
        return this.age;
    }

    private validateAge(): boolean {
        return this.age > 0;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    assert len(result.classes) == 1
    mixed_class = result.classes[0]

    # Check fields
    assert mixed_class.fields is not None
    assert len(mixed_class.fields) == 3

    name_field = next((f for f in mixed_class.fields if f.name == "name"), None)
    assert name_field is not None
    assert name_field.access == "private"

    age_field = next((f for f in mixed_class.fields if f.name == "age"), None)
    assert age_field is not None
    assert age_field.access == "protected"

    id_field = next((f for f in mixed_class.fields if f.name == "id"), None)
    assert id_field is not None
    assert id_field.access == "public readonly"

    # Check methods
    assert len(mixed_class.methods) >= 3

    get_name = next((m for m in mixed_class.methods if m.name == "getName"), None)
    assert get_name is not None
    assert get_name.access == "public"

    get_age = next((m for m in mixed_class.methods if m.name == "getAge"), None)
    assert get_age is not None
    assert get_age.access == "protected"

    validate_age = next((m for m in mixed_class.methods if m.name == "validateAge"), None)
    assert validate_age is not None
    assert validate_age.access == "private"


def test_default_public_access():
    """Test that methods and fields without explicit access modifiers default to public."""
    code = '''class DefaultAccessTest {
    field: string;
    method(): void {}
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    default_class = classes[0]

    # Check field defaults to public
    assert default_class.fields is not None
    field = next((f for f in default_class.fields if f.name == "field"), None)
    assert field is not None
    assert field.access == "public"

    # Check method defaults to public
    method = next((m for m in default_class.methods if m.name == "method"), None)
    assert method is not None
    assert method.access == "public"


def test_union_and_intersection_types():
    """Test extraction of union and intersection types."""
    code = '''type StringOrNumber = string | number;
type StringAndPrintable = string & { print(): void };

class TypeHandler {
    handleUnion(value: string | number): string {
        return String(value);
    }

    handleIntersection(value: { name: string } & { age: number }): string {
        return value.name;
    }

    handleComplexUnion(value: string | number | boolean | null): string {
        return String(value);
    }

    returnUnion(): string | number {
        return "test";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    handler = classes[0]
    assert handler.name == "TypeHandler"
    assert len(handler.methods) >= 4

    # Check that methods with union types are extracted
    method_names = [m.name for m in handler.methods]
    assert "handleUnion" in method_names
    assert "handleIntersection" in method_names
    assert "returnUnion" in method_names


def test_tsdoc_comment_extraction():
    """Test extraction of TSDoc comments (JSDoc-style)."""
    code = '''/**
 * User entity class
 * @description Represents a user in the system
 */
class User {
    /**
     * User's email address
     */
    email: string;

    /**
     * Get the user's full name
     * @returns Full name as string
     */
    getFullName(): string {
        return this.firstName + " " + this.lastName;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    assert len(result.classes) == 1
    user_class = result.classes[0]

    # Class should have documentation
    assert user_class.doc is not None

    # Field should have documentation
    assert user_class.fields is not None
    email_field = next((f for f in user_class.fields if f.name == "email"), None)
    if email_field:
        assert email_field.doc is not None

    # Method should have documentation
    get_name_method = next((m for m in user_class.methods if m.name == "getFullName"), None)
    if get_name_method:
        assert get_name_method.doc is not None


def test_const_type_parameters():
    """Test extraction of const type parameters (TypeScript 5.0+)."""
    code = '''function identity<const T>(value: T): T {
    return value;
}

class Box<const T> {
    value: T;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    functions = analyzer.extract_functions(analyzer.ast)

    # Should extract function even with const type parameter
    assert len(functions) >= 1
    identity_fn = next((f for f in functions if f.name == "identity"), None)
    assert identity_fn is not None


def test_override_modifier():
    """Test extraction of override modifier on methods."""
    code = '''abstract class Shape {
    abstract getArea(): number;
}

class Circle extends Shape {
    constructor(private radius: number) {
        super();
    }

    override getArea(): number {
        return Math.PI * this.radius * this.radius;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Find Circle class
    circle = next((c for c in classes if c.name == "Circle"), None)
    assert circle is not None

    # Find getArea method
    get_area = next((m for m in circle.methods if m.name == "getArea"), None)
    assert get_area is not None
    assert get_area.access is not None
    assert "override" in get_area.access.lower()
    assert get_area.is_abstract is False


def test_static_readonly_modifiers():
    """Test extraction of static and readonly modifiers on fields."""
    code = '''class Constants {
    static readonly PI = 3.14159;
    static readonly E = 2.71828;
    private static instance: Constants;
    public readonly id: string;

    constructor() {
        this.id = "unique";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    constants = classes[0]

    # Check static readonly field
    assert constants.fields is not None
    pi_field = next((f for f in constants.fields if f.name == "PI"), None)
    assert pi_field is not None
    assert pi_field.access is not None
    assert "static" in pi_field.access
    assert "readonly" in pi_field.access

    # Check private static field
    instance_field = next((f for f in constants.fields if f.name == "instance"), None)
    assert instance_field is not None
    assert instance_field.access is not None
    assert "private" in instance_field.access
    assert "static" in instance_field.access

    # Check public readonly field
    id_field = next((f for f in constants.fields if f.name == "id"), None)
    assert id_field is not None
    assert id_field.access is not None
    assert "public" in id_field.access
    assert "readonly" in id_field.access


def test_modifier_combinations():
    """Test complex combinations of modifiers."""
    code = '''class Test {
    public static readonly staticField = "value";
    private readonly privateReadonly: string;

    constructor() {
        this.privateReadonly = "init";
    }

    public static staticMethod(): void {}
    protected override overrideMethod(): void {}
    private static readonly get accessor(): string {
        return "value";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    test_class = classes[0]

    # Check public static readonly field
    assert test_class.fields is not None
    static_field = next((f for f in test_class.fields if f.name == "staticField"), None)
    assert static_field is not None
    assert static_field.access is not None
    assert "public" in static_field.access
    assert "static" in static_field.access
    assert "readonly" in static_field.access

    # Check private readonly field
    private_readonly = next((f for f in test_class.fields if f.name == "privateReadonly"), None)
    assert private_readonly is not None
    assert private_readonly.access is not None
    assert "private" in private_readonly.access
    assert "readonly" in private_readonly.access

    # Check public static method
    static_method = next((m for m in test_class.methods if m.name == "staticMethod"), None)
    assert static_method is not None
    assert static_method.access is not None
    assert "public" in static_method.access
    assert "static" in static_method.access

    # Check protected override method
    override_method = next((m for m in test_class.methods if m.name == "overrideMethod"), None)
    assert override_method is not None
    assert override_method.access is not None
    assert "protected" in override_method.access
    assert "override" in override_method.access


def test_abstract_class_extraction():
    """Test abstract class extraction."""
    code = '''
abstract class Shape {
    abstract getArea(): number;
    abstract getPerimeter(): number;

    describe(): string {
        return `Area: ${this.getArea()}`;
    }
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    shape_class = classes[0]
    assert shape_class.name == "Shape"
    assert shape_class.is_abstract

    # Check abstract methods
    get_area = next((m for m in shape_class.methods if m.name == "getArea"), None)
    assert get_area is not None
    assert get_area.is_abstract

    get_perimeter = next((m for m in shape_class.methods if m.name == "getPerimeter"), None)
    assert get_perimeter is not None
    assert get_perimeter.is_abstract

    # Check concrete method
    describe = next((m for m in shape_class.methods if m.name == "describe"), None)
    assert describe is not None
    assert not describe.is_abstract
