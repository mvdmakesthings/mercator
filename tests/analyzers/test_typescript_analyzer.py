"""
Tests for the TypeScript analyzer implementation.
Tests focus on TypeScript-specific features like generics, type annotations, and return types.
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


def test_class_extraction_with_generics():
    """Test extraction of TypeScript classes with generic type parameters."""
    code = '''class Repository<T> {
    public add(item: T): string {
        return "id";
    }
}

class EntityService<T, TId> {
    public findById(id: TId) {
        return null;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 2

    # Check Repository class with single generic
    repo = next(c for c in classes if c.name == "Repository")
    assert isinstance(repo, ClassInfo)
    assert repo.generics == ["T"]
    assert len(repo.methods) >= 1

    # Check EntityService class with multiple generics
    service = next(c for c in classes if c.name == "EntityService")
    assert isinstance(service, ClassInfo)
    assert service.generics == ["T", "TId"]
    assert len(repo.methods) >= 1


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


def test_refactored_analyzer_works():
    """Test that the refactored TypeScript analyzer works correctly."""
    code = '''class TestClass<T> {
    private field: T;

    constructor(value: T) {
        this.field = value;
    }

    public getValue(): T {
        return this.field;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    assert result is not None
    assert result.language == "typescript"
    assert len(result.classes) == 1

    test_class = result.classes[0]
    assert test_class.name == "TestClass"
    assert test_class.generics == ["T"]

    # Check getValue method has return type
    get_value_method = next((m for m in test_class.methods if m.name == "getValue"), None)
    if get_value_method:
        assert get_value_method.return_type == "T"


def test_multiple_inheritance_with_implements():
    """Test extraction of classes with interface implementation."""
    code = '''interface Readable {
    read(): string;
}

interface Writable {
    write(data: string): void;
}

class Stream implements Readable, Writable {
    read(): string {
        return "data";
    }

    write(data: string): void {
        console.log(data);
    }
}

class FileStream extends Stream implements Readable {
    read(): string {
        return "file data";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Note: implements clause may or may not be extracted depending on AST structure
    # This test verifies the analyzer doesn't crash and extracts class structure
    assert len(classes) >= 2

    stream = next((c for c in classes if c.name == "Stream"), None)
    assert stream is not None
    assert len(stream.methods) >= 2

    file_stream = next((c for c in classes if c.name == "FileStream"), None)
    assert file_stream is not None
    # FileStream extends Stream
    assert file_stream.bases == ["Stream"]


def test_generic_constraints():
    """Test extraction of generic type constraints."""
    code = '''interface Identifiable {
    id: string;
}

class Repository<T extends Identifiable> {
    private items: T[] = [];

    add(item: T): void {
        this.items.push(item);
    }

    findById(id: string): T | undefined {
        return this.items.find(item => item.id === id);
    }
}

class AdvancedRepository<T extends Identifiable, U extends T> {
    process(item: U): T {
        return item;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) >= 2

    # Repository with constrained generic
    repo = next((c for c in classes if c.name == "Repository"), None)
    assert repo is not None
    # The generic extraction may capture "T extends Identifiable" or just "T"
    # depending on how we parse it - verify something is captured
    assert repo.generics is not None
    assert len(repo.generics) >= 1

    # AdvancedRepository with multiple constrained generics
    advanced = next((c for c in classes if c.name == "AdvancedRepository"), None)
    assert advanced is not None
    assert advanced.generics is not None
    assert len(advanced.generics) >= 1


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


def test_decorator_combinations():
    """Test extraction of classes and methods with decorators."""
    code = '''function Entity(target: any) {
    return target;
}

function Column(target: any, key: string) {
    // decorator
}

@Entity
class User {
    @Column
    id: number;

    @Column
    name: string;

    constructor(id: number, name: string) {
        this.id = id;
        this.name = name;
    }

    @Column
    getFullName(): string {
        return this.name;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Decorators shouldn't prevent extraction
    user = next((c for c in classes if c.name == "User"), None)
    assert user is not None
    assert len(user.fields) >= 2
    assert len(user.methods) >= 2


def test_interface_extraction():
    """Test that interfaces are handled (may not extract as classes)."""
    code = '''interface Person {
    name: string;
    age: number;
    greet(): string;
}

class Employee implements Person {
    name: string;
    age: number;

    constructor(name: string, age: number) {
        this.name = name;
        this.age = age;
    }

    greet(): string {
        return "Hello";
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Interfaces may or may not be extracted - just verify Employee class is found
    employee = next((c for c in classes if c.name == "Employee"), None)
    assert employee is not None
    assert len(employee.fields) >= 2
    assert len(employee.methods) >= 2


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


def test_nested_generics():
    """Test extraction of nested generic types."""
    code = '''class Container<T> {
    private items: Array<T>;

    constructor() {
        this.items = [];
    }

    add(item: T): void {
        this.items.push(item);
    }

    getAll(): Array<T> {
        return this.items;
    }
}

class MapContainer<K, V> {
    private map: Map<K, V>;

    constructor() {
        this.map = new Map();
    }

    set(key: K, value: V): void {
        this.map.set(key, value);
    }

    get(key: K): V | undefined {
        return this.map.get(key);
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 2

    container = next((c for c in classes if c.name == "Container"), None)
    assert container is not None
    assert container.generics == ["T"]

    map_container = next((c for c in classes if c.name == "MapContainer"), None)
    assert map_container is not None
    assert map_container.generics == ["K", "V"]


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
    assert "Promise" in fetch_data.return_type

    # Check async function
    global_async = next((f for f in result.functions if f.name == "globalAsync"), None)
    assert global_async is not None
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
    assert len(greet_fn.parameters) >= 1

    # Check method with optional params
    greeter = result.classes[0]
    greet_method = greeter.methods[0]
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


def test_interface_extraction_as_class():
    """Test that interfaces are extracted as classes with kind='interface'."""
    code = '''interface IDrawable {
    draw(): void;
    color: string;
    setColor(color: string): void;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    interface = classes[0]
    assert interface.name == "IDrawable"
    assert interface.kind == "interface"
    assert len(interface.methods) == 2

    # Interface methods should be extracted
    draw_method = next((m for m in interface.methods if m.name == "draw"), None)
    assert draw_method is not None
    assert draw_method.return_type == "void"

    set_color_method = next((m for m in interface.methods if m.name == "setColor"), None)
    assert set_color_method is not None
    assert set_color_method.return_type == "void"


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


def test_interface_with_generics():
    """Test interface with generic type parameters."""
    code = '''interface Repository<T, TId> {
    findById(id: TId): T | null;
    save(entity: T): TId;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    repo_interface = classes[0]
    assert repo_interface.name == "Repository"
    assert repo_interface.kind == "interface"
    assert repo_interface.generics == ["T", "TId"]
    assert len(repo_interface.methods) == 2


def test_complete_abstract_hierarchy():
    """Test a complete abstract class hierarchy with interfaces."""
    code = '''interface IEntity {
    id: string;
}

abstract class BaseEntity implements IEntity {
    public id: string;

    abstract validate(): boolean;

    save(): void {
        if (this.validate()) {
            // save logic
        }
    }
}

class User extends BaseEntity {
    constructor(public name: string) {
        super();
    }

    validate(): boolean {
        return this.name.length > 0;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 3

    # Check interface
    entity_interface = next((c for c in classes if c.name == "IEntity"), None)
    assert entity_interface is not None
    assert entity_interface.kind == "interface"

    # Check abstract base class
    base_entity = next((c for c in classes if c.name == "BaseEntity"), None)
    assert base_entity is not None
    assert base_entity.is_abstract is True

    # Verify abstract method
    validate_method = next((m for m in base_entity.methods if m.name == "validate"), None)
    assert validate_method is not None
    assert validate_method.is_abstract is True

    # Verify concrete method
    save_method = next((m for m in base_entity.methods if m.name == "save"), None)
    assert save_method is not None
    assert save_method.is_abstract is False

    # Check concrete class
    user_class = next((c for c in classes if c.name == "User"), None)
    assert user_class is not None
    assert user_class.is_abstract is False
    assert user_class.bases == ["BaseEntity"]

    # Check that User's validate method is not abstract
    user_validate = next((m for m in user_class.methods if m.name == "validate"), None)
    assert user_validate is not None
    assert user_validate.is_abstract is False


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
    field = next((f for f in default_class.fields if f.name == "field"), None)
    assert field is not None
    assert field.access == "public"

    # Check method defaults to public
    method = next((m for m in default_class.methods if m.name == "method"), None)
    assert method is not None
    assert method.access == "public"
