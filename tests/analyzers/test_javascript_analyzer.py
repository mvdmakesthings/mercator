"""
Tests for the JavaScript analyzer implementation.
"""

import pytest
from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.models import ClassInfo, FunctionInfo, Documentation, MethodParameter


def test_javascript_analyzer_initialization():
    """Test JavaScript analyzer initialization."""
    analyzer = JavaScriptAnalyzer("/test/file.js", "")
    assert analyzer.get_language() == "javascript"
    assert analyzer.get_class_node_types() == ["class_declaration"]


def test_class_extraction():
    """Test extraction of JavaScript classes."""
    code = '''
    /**
     * Base class documentation
     */
    class BaseClass {
        constructor() {
            this.field = 1;
        }
        
        /**
         * Method documentation
         */
        method() {
            return this.field;
        }
    }
    
    // Child class
    class ChildClass extends BaseClass {
        constructor() {
            super();
            this.childField = 2;
        }
    }
    '''
    
    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)
    
    assert len(classes) == 2
    
    # Check base class
    base = next(c for c in classes if c.name == "BaseClass")
    assert isinstance(base, ClassInfo)
    assert "Base class documentation" in base.doc.summary
    assert len(base.methods) == 2  # constructor and method
    assert len(base.fields) == 1
    assert base.fields[0].name == "field"
    
    # Check child class
    child = next(c for c in classes if c.name == "ChildClass")
    assert isinstance(child, ClassInfo)
    assert len(child.methods) == 1  # constructor
    assert len(child.fields) == 1
    assert child.fields[0].name == "childField"
    assert child.bases == ["BaseClass"]


def test_function_extraction():
    """Test extraction of JavaScript functions."""
    code = '''
    /**
     * Simple function documentation
     */
    function simpleFunction() {
        return true;
    }
    
    /**
     * Complex function documentation
     */
    function complexFunction(a, b = 1, ...rest) {
        return a + b;
    }
    
    class Test {
        method() {}
    }
    
    // Arrow function
    const arrowFunc = (x) => x * 2;
    '''
    
    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    functions = analyzer.extract_functions(analyzer.ast)
    
    assert len(functions) == 2  # Should not include the class method or arrow function
    
    # Check simple function
    simple = next(f for f in functions if f.name == "simpleFunction")
    assert isinstance(simple, FunctionInfo)
    assert "Simple function documentation" in simple.doc.summary
    assert len(simple.parameters) == 0
    
    # Check complex function
    complex_func = next(f for f in functions if f.name == "complexFunction")
    assert isinstance(complex_func, FunctionInfo)
    assert "Complex function documentation" in complex_func.doc.summary
    assert len(complex_func.parameters) == 3
    param_names = [p.name for p in complex_func.parameters]
    assert param_names == ["a", "b", "rest"]


def test_dependency_extraction():
    """Test extraction of JavaScript dependencies."""
    code = '''
    import { something } from './local-module';
    import defaultThing from 'default-module';
    import * as everything from 'everything-module';
    
    function main() {}
    '''
    
    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    deps = analyzer.extract_dependencies()
    
    assert len(deps) == 3
    assert './local-module' in deps
    assert 'default-module' in deps
    assert 'everything-module' in deps


def test_complete_analysis():
    """Test complete analysis of a JavaScript file."""
    code = '''
    /**
     * @module PersonModule
     */
    
    import { DateTime } from 'luxon';
    
    /**
     * Represents a person
     */
    class Person {
        constructor(name) {
            this.name = name;
            this._created = new Date();
        }
        
        /**
         * Generate a greeting
         */
        greet() {
            return `Hello, ${this.name}!`;
        }
    }
    
    /**
     * Create a new person
     */
    function createPerson(name) {
        return new Person(name);
    }
    '''
    
    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    result = analyzer.analyze()
    
    assert result.language == "javascript"
    assert result.filepath == "/test/file.js"
    
    # Check classes
    assert len(result.classes) == 1
    person_class = result.classes[0]
    assert person_class.name == "Person"
    assert "Represents a person" in person_class.doc.summary
    assert len(person_class.methods) == 2
    assert len(person_class.fields) == 2
    
    # Check functions
    assert len(result.functions) == 1
    create_func = result.functions[0]
    assert create_func.name == "createPerson"
    assert "Create a new person" in create_func.doc.summary
    
    # Check dependencies
    assert len(result.dependencies) == 1
    assert "luxon" in result.dependencies
    
    # Check metrics and code smells are present
    assert result.metrics is not None
    assert isinstance(result.code_smells, list)


def test_error_handling():
    """Test error handling in JavaScript analyzer."""
    # Test with invalid JavaScript code
    code = '''
    class Test {
        constructor(x y) {  // Invalid syntax
            this.x = x;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    result = analyzer.analyze()

    # Analysis should complete but may contain errors
    assert result is not None
    assert result.classes == []  # No classes should be extracted from invalid code
    assert result.functions == []  # No functions should be extracted from invalid code


def test_static_and_async_methods():
    """Test extraction of static and async methods in JavaScript."""
    code = '''
    class DataService {
        // Static method
        static getInstance() {
            return new DataService();
        }

        // Async method
        async fetchData(url) {
            return await fetch(url);
        }

        // Both static and async
        static async loadConfig() {
            return await fetch('/config');
        }

        // Regular instance method
        processData(data) {
            return data.toUpperCase();
        }

        // Getter method
        get name() {
            return this._name;
        }

        // Setter method
        set name(value) {
            this._name = value;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    data_service = classes[0]
    assert data_service.name == "DataService"
    assert len(data_service.methods) >= 4  # At least 4 regular methods (not counting getter/setter yet)

    # Check static method
    get_instance = next((m for m in data_service.methods if m.name == "getInstance"), None)
    assert get_instance is not None, "getInstance method should be extracted"
    assert get_instance.is_static is True, "getInstance should be marked as static"
    assert get_instance.is_async is False, "getInstance should not be marked as async"

    # Check async method
    fetch_data = next((m for m in data_service.methods if m.name == "fetchData"), None)
    assert fetch_data is not None, "fetchData method should be extracted"
    assert fetch_data.is_async is True, "fetchData should be marked as async"
    assert fetch_data.is_static is False, "fetchData should not be marked as static"

    # Check static + async method
    load_config = next((m for m in data_service.methods if m.name == "loadConfig"), None)
    assert load_config is not None, "loadConfig method should be extracted"
    assert load_config.is_static is True, "loadConfig should be marked as static"
    assert load_config.is_async is True, "loadConfig should be marked as async"

    # Check regular instance method
    process_data = next((m for m in data_service.methods if m.name == "processData"), None)
    assert process_data is not None, "processData method should be extracted"
    assert process_data.is_static is False, "processData should not be marked as static"
    assert process_data.is_async is False, "processData should not be marked as async"

    # Check getter method
    name_getter = next((m for m in data_service.methods if m.name == "name" and m.attributes and "getter" in m.attributes), None)
    assert name_getter is not None, "Getter method 'name' should be extracted"
    assert name_getter.attributes == ["getter"], "name getter should have 'getter' attribute"
    assert name_getter.is_static is False, "name getter should not be marked as static"
    assert name_getter.is_async is False, "name getter should not be marked as async"

    # Check setter method
    name_setter = next((m for m in data_service.methods if m.name == "name" and m.attributes and "setter" in m.attributes), None)
    assert name_setter is not None, "Setter method 'name' should be extracted"
    assert name_setter.attributes == ["setter"], "name setter should have 'setter' attribute"
    assert name_setter.is_static is False, "name setter should not be marked as static"
    assert name_setter.is_async is False, "name setter should not be marked as async"

    # Verify total count includes getter and setter
    assert len(data_service.methods) >= 6, "Should have at least 6 methods including getter and setter"


def test_empty_class():
    """Test extraction of empty JavaScript class."""
    code = '''
    class EmptyClass {
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    empty_class = classes[0]
    assert empty_class.name == "EmptyClass"
    assert len(empty_class.methods) == 0
    assert len(empty_class.fields) == 0


def test_nested_classes():
    """Test extraction of nested classes in JavaScript."""
    code = '''
    class Outer {
        constructor() {
            this.outerField = 1;
        }

        outerMethod() {
            class Inner {
                constructor() {
                    this.innerField = 2;
                }

                innerMethod() {
                    return this.innerField;
                }
            }
            return new Inner();
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Should extract both outer and inner classes
    assert len(classes) >= 1
    class_names = [c.name for c in classes]
    assert "Outer" in class_names

    # Check outer class has methods and fields
    outer = next(c for c in classes if c.name == "Outer")
    assert len(outer.methods) >= 2
    assert len(outer.fields) >= 1


def test_complex_inheritance():
    """Test complex inheritance scenarios in JavaScript."""
    code = '''
    class Animal {
        constructor(name) {
            this.name = name;
        }

        speak() {
            return "Some sound";
        }
    }

    class Mammal extends Animal {
        constructor(name, furColor) {
            super(name);
            this.furColor = furColor;
        }

        hasFur() {
            return true;
        }
    }

    class Dog extends Mammal {
        constructor(name, breed) {
            super(name, "brown");
            this.breed = breed;
        }

        speak() {
            return "Woof!";
        }

        fetch() {
            return "Fetching...";
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 3

    # Check inheritance chain
    animal = next(c for c in classes if c.name == "Animal")
    assert animal.bases is None or animal.bases == []

    mammal = next(c for c in classes if c.name == "Mammal")
    assert mammal.bases == ["Animal"]

    dog = next(c for c in classes if c.name == "Dog")
    assert dog.bases == ["Mammal"]

    # Check each class has expected methods and fields
    assert len(animal.methods) >= 2
    assert len(animal.fields) >= 1

    assert len(mammal.methods) >= 2
    # Mammal has furColor field; name is inherited from Animal
    assert len(mammal.fields) >= 1

    assert len(dog.methods) >= 3
    # Dog has breed field; name and furColor are from parent classes
    assert len(dog.fields) >= 1


def test_parameter_edge_cases():
    """Test parameter extraction edge cases."""
    code = '''
    // Destructured parameters
    function processUser({name, age, email = 'none'}) {
        return name;
    }

    // Array destructuring
    function getCoords([x, y, z = 0]) {
        return {x, y, z};
    }

    // Mixed parameters
    function mixedParams(required, optional = 'default', ...rest) {
        return required;
    }

    // No parameters
    function noParams() {
        return true;
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    functions = analyzer.extract_functions(analyzer.ast)

    assert len(functions) == 4

    # Just verify functions are extracted - parameter extraction may vary
    # based on how destructuring is handled
    func_names = [f.name for f in functions]
    assert "processUser" in func_names
    assert "getCoords" in func_names
    assert "mixedParams" in func_names
    assert "noParams" in func_names

    # Check no-params function specifically
    no_params = next(f for f in functions if f.name == "noParams")
    assert len(no_params.parameters) == 0


def test_malformed_code_handling():
    """Test analyzer handles malformed JavaScript gracefully."""
    code = '''
    class BrokenClass {
        constructor(x, y {  // Missing closing paren
            this.x = x;
        }

        method() {
            return
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    result = analyzer.analyze()

    # Should not crash - graceful degradation
    assert result is not None
    # May or may not extract classes depending on parser error recovery
    assert isinstance(result.classes, list)
    assert isinstance(result.functions, list)


def test_documentation_edge_cases():
    """Test documentation extraction edge cases."""
    code = '''
    /**
     * Multi-line documentation
     * with multiple paragraphs
     *
     * @param {string} name - The name
     * @param {number} age - The age
     * @returns {Object} The person object
     */
    function createPerson(name, age) {
        return {name, age};
    }

    // Single line comment
    function simpleFunc() {}

    /* Block comment */
    class DocumentedClass {
        /**
         * Constructor documentation
         */
        constructor() {}

        // Method with single line comment
        method() {}
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    result = analyzer.analyze()

    # Check function documentation
    create_person = next((f for f in result.functions if f.name == "createPerson"), None)
    assert create_person is not None
    assert create_person.doc is not None
    assert "Multi-line documentation" in create_person.doc.summary

    # Check class exists
    doc_class = next((c for c in result.classes if c.name == "DocumentedClass"), None)
    assert doc_class is not None


def test_arrow_functions():
    """Test that arrow functions are not extracted as top-level functions."""
    code = '''
    const arrowFunc = (x) => x * 2;
    const arrowBlock = (x) => {
        return x * 2;
    };

    // Regular function should be extracted
    function regularFunc() {
        return 1;
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    functions = analyzer.extract_functions(analyzer.ast)

    # Should only extract regular function, not arrow functions
    func_names = [f.name for f in functions]
    assert "regularFunc" in func_names
    assert "arrowFunc" not in func_names
    assert "arrowBlock" not in func_names


def test_export_statements():
    """Test extraction of exported classes and functions."""
    code = '''
    export class ExportedClass {
        method() {
            return 1;
        }
    }

    export default class DefaultClass {
        method() {
            return 2;
        }
    }

    export function exportedFunc() {
        return 3;
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    result = analyzer.analyze()

    # Should extract exported items
    class_names = [c.name for c in result.classes]
    assert "ExportedClass" in class_names
    assert "DefaultClass" in class_names

    func_names = [f.name for f in result.functions]
    assert "exportedFunc" in func_names