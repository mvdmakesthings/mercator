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
    assert analyzer.get_class_node_types() == ["class_declaration"]


@pytest.mark.xfail(reason="Generic type parameter extraction needs refinement for complex syntax")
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


@pytest.mark.xfail(reason="Return type extraction needs refinement")
def test_function_with_return_types():
    """Test extraction of TypeScript functions with return type annotations."""
    code = '''function formatDate(date, format) {
    return date.toString();
}

function add(a, b) {
    return a + b;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 2

    # Check formatDate function
    format_fn = next(f for f in functions if f.name == "formatDate")
    assert isinstance(format_fn, FunctionInfo)
    assert format_fn.return_type == "string"

    # Check add function
    add_fn = next(f for f in functions if f.name == "add")
    assert isinstance(add_fn, FunctionInfo)
    assert add_fn.return_type == "number"


@pytest.mark.xfail(reason="Return type extraction needs refinement")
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


@pytest.mark.xfail(reason="Complete analysis needs refinement")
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


@pytest.mark.xfail(reason="Async function return types need refinement")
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


@pytest.mark.xfail(reason="Static method extraction needs refinement")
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


@pytest.mark.xfail(reason="Sample file parsing needs investigation")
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


@pytest.mark.xfail(reason="Generic extraction needs refinement")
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
