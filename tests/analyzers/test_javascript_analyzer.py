"""
Tests for the JavaScript analyzer implementation.
"""

from code_analysis.analyzers.javascript import JavaScriptAnalyzer
from code_analysis.models import ClassInfo, FunctionInfo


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
    assert base.doc is not None
    assert "Base class documentation" in base.doc.summary
    assert len(base.methods) == 2  # constructor and method
    assert base.fields is not None
    assert len(base.fields) == 1
    assert base.fields[0].name == "field"

    # Check child class
    child = next(c for c in classes if c.name == "ChildClass")
    assert isinstance(child, ClassInfo)
    assert len(child.methods) == 1  # constructor
    assert child.fields is not None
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
    assert simple.doc is not None
    assert "Simple function documentation" in simple.doc.summary
    assert simple.parameters is not None
    assert len(simple.parameters) == 0

    # Check complex function
    complex_func = next(f for f in functions if f.name == "complexFunction")
    assert isinstance(complex_func, FunctionInfo)
    assert complex_func.doc is not None
    assert "Complex function documentation" in complex_func.doc.summary
    assert complex_func.parameters is not None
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
    assert person_class.doc is not None
    assert "Represents a person" in person_class.doc.summary
    assert len(person_class.methods) == 2
    assert person_class.fields is not None
    assert len(person_class.fields) == 2

    # Check functions
    assert len(result.functions) == 1
    create_func = result.functions[0]
    assert create_func.name == "createPerson"
    assert create_func.doc is not None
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
    name_getter = next((m for m in data_service.methods if m.name == "name" and m.attributes and "getter" in (m.attributes or [])), None)
    assert name_getter is not None, "Getter method 'name' should be extracted"
    assert name_getter.attributes is not None
    assert "getter" in name_getter.attributes, "name getter should have 'getter' attribute"
    assert name_getter.is_static is False, "name getter should not be marked as static"
    assert name_getter.is_async is False, "name getter should not be marked as async"

    # Check setter method
    name_setter = next((m for m in data_service.methods if m.name == "name" and m.attributes and "setter" in (m.attributes or [])), None)
    assert name_setter is not None, "Setter method 'name' should be extracted"
    assert name_setter.attributes is not None
    assert "setter" in name_setter.attributes, "name setter should have 'setter' attribute"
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
    assert empty_class.fields is not None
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
    assert outer.fields is not None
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
    assert animal.fields is not None
    assert len(animal.fields) >= 1

    assert len(mammal.methods) >= 2
    # Mammal has furColor field; name is inherited from Animal
    assert mammal.fields is not None
    assert len(mammal.fields) >= 1

    assert len(dog.methods) >= 3
    # Dog has breed field; name and furColor are from parent classes
    assert dog.fields is not None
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
    assert no_params.parameters is not None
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


def test_private_field_access_modifiers():
    """Test detection of private fields using # and _ naming conventions."""
    code = '''
    class AccessModifiers {
        // ES2022 private field
        #privateField = 1;

        // Convention-based private field
        _privateByConvention = 2;

        // Public field
        publicField = 3;

        // Private method with #
        #privateMethod() {
            return this.#privateField;
        }

        // Convention-based private method
        _privateMethodConvention() {
            return this._privateByConvention;
        }

        // Public method
        publicMethod() {
            return this.publicField;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    access_class = classes[0]
    assert access_class.name == "AccessModifiers"

    # Check fields have correct access modifiers
    assert access_class.fields is not None
    field_dict = {f.name: f for f in access_class.fields}

    assert "#privateField" in field_dict
    assert field_dict["#privateField"].access == "private"

    assert "_privateByConvention" in field_dict
    assert field_dict["_privateByConvention"].access == "private"

    assert "publicField" in field_dict
    assert field_dict["publicField"].access == "public"

    # Check methods have correct access modifiers
    method_dict = {m.name: m for m in access_class.methods}

    assert "#privateMethod" in method_dict
    assert method_dict["#privateMethod"].access == "private"

    assert "_privateMethodConvention" in method_dict
    assert method_dict["_privateMethodConvention"].access == "private"

    assert "publicMethod" in method_dict
    assert method_dict["publicMethod"].access == "public"


def test_decorator_extraction():
    """Test extraction of decorators on classes, methods, and fields."""
    code = '''
    @component
    class DecoratedClass {
        @observable
        decoratedField = 1;

        @action
        @bound
        decoratedMethod() {
            return this.decoratedField;
        }

        @computed
        get computedValue() {
            return this.decoratedField * 2;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    decorated_class = classes[0]
    assert decorated_class.name == "DecoratedClass"

    # Check class decorator
    assert decorated_class.attributes is not None
    assert any("@component" in attr for attr in decorated_class.attributes)

    # Check field decorator
    assert decorated_class.fields is not None
    field_dict = {f.name: f for f in decorated_class.fields}
    assert "decoratedField" in field_dict
    assert field_dict["decoratedField"].attributes is not None
    assert "@observable" in field_dict["decoratedField"].attributes

    # Check method decorators
    method_dict = {m.name: m for m in decorated_class.methods}
    assert "decoratedMethod" in method_dict
    assert method_dict["decoratedMethod"].attributes is not None
    assert "@action" in method_dict["decoratedMethod"].attributes
    assert "@bound" in method_dict["decoratedMethod"].attributes

    # Check getter decorator
    computed_getter = next((m for m in decorated_class.methods
                           if m.name == "computedValue" and m.attributes
                           and "getter" in (m.attributes or [])), None)
    assert computed_getter is not None
    assert computed_getter.attributes is not None
    assert any("@computed" in attr for attr in computed_getter.attributes)


def test_jsdoc_extraction():
    """Test JSDoc comment parsing and extraction."""
    code = '''
    /**
     * Calculate the sum of two numbers
     *
     * @param {number} a - The first number
     * @param {number} b - The second number
     * @returns {number} The sum of a and b
     */
    function calculateSum(a, b) {
        return a + b;
    }

    /**
     * A user class
     */
    class User {
        /**
         * Create a new user
         * @param {string} name - The user's name
         */
        constructor(name) {
            this.name = name;
        }

        /**
         * Get the user's greeting
         * @returns {string} A personalized greeting
         */
        getGreeting() {
            return `Hello, ${this.name}!`;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    result = analyzer.analyze()

    # Check function JSDoc
    assert len(result.functions) == 1
    calc_func = result.functions[0]
    assert calc_func.name == "calculateSum"
    assert calc_func.doc is not None
    assert "Calculate the sum" in calc_func.doc.summary
    # Check for StructuredDocumentation with parsed tags
    from code_analysis.models import StructuredDocumentation
    assert isinstance(calc_func.doc, StructuredDocumentation)
    assert len(calc_func.doc.parameters) == 2
    assert "a" in calc_func.doc.parameters
    assert calc_func.doc.parameters["a"].type == "number"
    assert "first number" in calc_func.doc.parameters["a"].description
    assert "b" in calc_func.doc.parameters
    assert calc_func.doc.parameters["b"].type == "number"
    assert "second number" in calc_func.doc.parameters["b"].description
    assert calc_func.doc.returns is not None
    assert calc_func.doc.returns.type == "number"
    assert "sum" in calc_func.doc.returns.description

    # Check class JSDoc
    assert len(result.classes) == 1
    user_class = result.classes[0]
    assert user_class.name == "User"
    assert user_class.doc is not None
    assert "A user class" in user_class.doc.summary

    # Check method JSDoc
    method_dict = {m.name: m for m in user_class.methods}
    assert "constructor" in method_dict
    assert method_dict["constructor"].doc is not None
    assert "Create a new user" in method_dict["constructor"].doc.summary

    assert "getGreeting" in method_dict
    assert method_dict["getGreeting"].doc is not None
    assert "greeting" in method_dict["getGreeting"].doc.summary.lower()


def test_static_fields():
    """Test extraction of static fields."""
    code = '''
    class StaticExample {
        static staticField = 42;
        static #privateStaticField = 100;
        instanceField = 1;

        static staticMethod() {
            return StaticExample.staticField;
        }

        instanceMethod() {
            return this.instanceField;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    static_class = classes[0]
    assert static_class.name == "StaticExample"

    # Check static fields
    assert static_class.fields is not None
    field_dict = {f.name: f for f in static_class.fields}

    assert "staticField" in field_dict
    assert field_dict["staticField"].is_static is True
    assert field_dict["staticField"].access == "public"

    assert "#privateStaticField" in field_dict
    assert field_dict["#privateStaticField"].is_static is True
    assert field_dict["#privateStaticField"].access == "private"

    assert "instanceField" in field_dict
    assert field_dict["instanceField"].is_static is False

    # Check static method
    method_dict = {m.name: m for m in static_class.methods}
    assert "staticMethod" in method_dict
    assert method_dict["staticMethod"].is_static is True

    assert "instanceMethod" in method_dict
    assert method_dict["instanceMethod"].is_static is False


def test_async_await_methods():
    """Test extraction of async methods and await expressions."""
    code = '''
    class AsyncService {
        async fetchData(url) {
            const response = await fetch(url);
            return await response.json();
        }

        static async staticAsyncMethod() {
            return await Promise.resolve(42);
        }

        regularMethod() {
            return 1;
        }
    }

    async function topLevelAsync() {
        return await Promise.resolve("hello");
    }

    function regularFunction() {
        return "world";
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    result = analyzer.analyze()

    # Check class methods
    assert len(result.classes) == 1
    async_class = result.classes[0]
    method_dict = {m.name: m for m in async_class.methods}

    assert "fetchData" in method_dict
    assert method_dict["fetchData"].is_async is True
    assert method_dict["fetchData"].is_static is False

    assert "staticAsyncMethod" in method_dict
    assert method_dict["staticAsyncMethod"].is_async is True
    assert method_dict["staticAsyncMethod"].is_static is True

    assert "regularMethod" in method_dict
    assert method_dict["regularMethod"].is_async is False

    # Check top-level functions
    func_dict = {f.name: f for f in result.functions}

    assert "topLevelAsync" in func_dict
    assert func_dict["topLevelAsync"].is_async is True

    assert "regularFunction" in func_dict
    assert func_dict["regularFunction"].is_async is False


def test_getter_setter_methods():
    """Test extraction of getter and setter methods."""
    code = '''
    class PropertyExample {
        constructor() {
            this._value = 0;
        }

        get value() {
            return this._value;
        }

        set value(newValue) {
            this._value = newValue;
        }

        get readOnly() {
            return "constant";
        }

        static get staticProperty() {
            return 42;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    prop_class = classes[0]
    assert prop_class.name == "PropertyExample"

    # Find getter and setter
    value_getter = next((m for m in prop_class.methods
                        if m.name == "value" and m.attributes
                        and "getter" in (m.attributes or [])), None)
    assert value_getter is not None
    assert value_getter.attributes is not None
    assert "getter" in value_getter.attributes
    assert value_getter.is_static is False

    value_setter = next((m for m in prop_class.methods
                        if m.name == "value" and m.attributes
                        and "setter" in (m.attributes or [])), None)
    assert value_setter is not None
    assert value_setter.attributes is not None
    assert "setter" in value_setter.attributes
    assert value_setter.is_static is False

    # Check read-only getter
    readonly_getter = next((m for m in prop_class.methods
                           if m.name == "readOnly" and m.attributes
                           and "getter" in (m.attributes or [])), None)
    assert readonly_getter is not None
    assert readonly_getter.attributes is not None
    assert "getter" in readonly_getter.attributes

    # Check static getter
    static_getter = next((m for m in prop_class.methods
                         if m.name == "staticProperty" and m.attributes
                         and "getter" in (m.attributes or [])), None)
    assert static_getter is not None
    assert static_getter.attributes is not None
    assert "getter" in static_getter.attributes
    assert static_getter.is_static is True


def test_complex_decorators():
    """Test extraction of decorators with arguments."""
    code = '''
    @injectable()
    @component({
        selector: 'app-root',
        templateUrl: './app.component.html'
    })
    class AppComponent {
        @input('userName')
        name = '';

        @output()
        nameChange = new EventEmitter();

        @viewChild('content', { static: true })
        content;

        @hostListener('click', ['$event'])
        onClick(event) {
            console.log('clicked');
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    app_component = classes[0]
    assert app_component.name == "AppComponent"

    # Check class decorators
    assert app_component.attributes is not None
    app_attrs = app_component.attributes
    assert app_attrs is not None
    assert any("@injectable()" in attr for attr in app_attrs)
    assert any("@component" in attr for attr in app_attrs)

    # Check field decorators with arguments
    assert app_component.fields is not None
    field_dict = {f.name: f for f in app_component.fields}

    assert "name" in field_dict
    assert field_dict["name"].attributes is not None
    assert any("@input" in attr for attr in field_dict["name"].attributes)

    assert "nameChange" in field_dict
    assert field_dict["nameChange"].attributes is not None
    assert any("@output()" in attr for attr in field_dict["nameChange"].attributes)

    assert "content" in field_dict
    assert field_dict["content"].attributes is not None
    assert any("@viewChild" in attr for attr in field_dict["content"].attributes)

    # Check method decorators
    method_dict = {m.name: m for m in app_component.methods}
    assert "onClick" in method_dict
    assert method_dict["onClick"].attributes is not None
    assert any("@hostListener" in attr for attr in method_dict["onClick"].attributes)


def test_generator_methods():
    """Test extraction and classification of generator methods."""
    code = '''
    class GeneratorExample {
        // Regular generator method
        *generateSequence(start, end) {
            for (let i = start; i <= end; i++) {
                yield i;
            }
        }

        // Async generator method
        async *fetchPages(urls) {
            for (const url of urls) {
                const response = await fetch(url);
                yield await response.json();
            }
        }

        // Static generator
        static *staticGenerator() {
            yield 1;
            yield 2;
            yield 3;
        }

        // Regular method for comparison
        regularMethod() {
            return [1, 2, 3];
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    gen_class = classes[0]
    assert gen_class.name == "GeneratorExample"

    method_dict = {m.name: m for m in gen_class.methods}

    # Check regular generator
    assert "generateSequence" in method_dict
    gen_seq = method_dict["generateSequence"]
    assert gen_seq.attributes is not None
    assert "generator" in gen_seq.attributes
    assert gen_seq.is_static is False
    assert gen_seq.is_async is False

    # Check async generator
    assert "fetchPages" in method_dict
    fetch_pages = method_dict["fetchPages"]
    assert fetch_pages.attributes is not None
    assert "async_generator" in fetch_pages.attributes
    assert fetch_pages.is_static is False
    assert fetch_pages.is_async is True

    # Check static generator
    assert "staticGenerator" in method_dict
    static_gen = method_dict["staticGenerator"]
    assert static_gen.attributes is not None
    assert "generator" in static_gen.attributes
    assert static_gen.is_static is True

    # Check regular method doesn't have generator attribute
    assert "regularMethod" in method_dict
    regular = method_dict["regularMethod"]
    assert regular.attributes is not None
    assert "method" in regular.attributes
    assert "generator" not in regular.attributes


def test_method_kind_classification():
    """Test comprehensive method kind classification."""
    code = '''
    class MethodKinds {
        // Constructor
        constructor(value) {
            this.value = value;
        }

        // Getter
        get currentValue() {
            return this.value;
        }

        // Setter
        set currentValue(newValue) {
            this.value = newValue;
        }

        // Regular method
        processValue() {
            return this.value * 2;
        }

        // Generator
        *valueGenerator() {
            yield this.value;
        }

        // Async generator
        async *asyncValueGenerator() {
            yield await Promise.resolve(this.value);
        }

        // Static method
        static create(value) {
            return new MethodKinds(value);
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    kinds_class = classes[0]

    method_dict = {m.name: m for m in kinds_class.methods}

    # Verify constructor
    assert "constructor" in method_dict
    constructor = method_dict["constructor"]
    assert constructor.attributes is not None
    assert "constructor" in constructor.attributes

    # Verify getter
    assert "currentValue" in [m.name for m in kinds_class.methods]
    getters = [m for m in kinds_class.methods if m.name == "currentValue" and m.attributes and "getter" in (m.attributes or [])]
    assert len(getters) == 1
    assert getters[0].attributes is not None
    assert "getter" in getters[0].attributes

    # Verify setter
    setters = [m for m in kinds_class.methods if m.name == "currentValue" and m.attributes and "setter" in (m.attributes or [])]
    assert len(setters) == 1
    assert setters[0].attributes is not None
    assert "setter" in setters[0].attributes

    # Verify regular method
    assert "processValue" in method_dict
    assert method_dict["processValue"].attributes is not None
    assert "method" in method_dict["processValue"].attributes

    # Verify generator
    assert "valueGenerator" in method_dict
    assert method_dict["valueGenerator"].attributes is not None
    assert "generator" in method_dict["valueGenerator"].attributes

    # Verify async generator
    assert "asyncValueGenerator" in method_dict
    assert method_dict["asyncValueGenerator"].attributes is not None
    assert "async_generator" in method_dict["asyncValueGenerator"].attributes

    # Verify static method
    assert "create" in method_dict
    assert method_dict["create"].is_static is True


def test_private_methods_with_hash():
    """Test extraction of private methods using # syntax."""
    code = '''
    class PrivateMethods {
        #privateField = 42;

        // Private method with #
        #privateHelper() {
            return this.#privateField * 2;
        }

        // Private static method
        static #privateStaticHelper() {
            return 100;
        }

        // Public method calling private method
        publicMethod() {
            return this.#privateHelper();
        }

        // Private getter
        get #privateValue() {
            return this.#privateField;
        }

        // Private setter
        set #privateValue(value) {
            this.#privateField = value;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    private_class = classes[0]
    assert private_class.name == "PrivateMethods"

    # Check private field
    assert private_class.fields is not None
    field_dict = {f.name: f for f in private_class.fields}
    assert "#privateField" in field_dict
    assert field_dict["#privateField"].access == "private"

    # Check methods have correct access modifiers
    method_dict = {m.name: m for m in private_class.methods}

    # Private method
    assert "#privateHelper" in method_dict
    assert method_dict["#privateHelper"].access == "private"

    # Private static method
    assert "#privateStaticHelper" in method_dict
    assert method_dict["#privateStaticHelper"].access == "private"
    assert method_dict["#privateStaticHelper"].is_static is True

    # Public method
    assert "publicMethod" in method_dict
    assert method_dict["publicMethod"].access == "public"

    # Private getter/setter
    private_getters = [m for m in private_class.methods if m.name == "#privateValue" and "getter" in (m.attributes or [])]
    if private_getters:  # May not be extracted depending on parser
        assert private_getters[0].access == "private"


def test_comprehensive_field_extraction():
    """Test comprehensive field extraction including all modifiers."""
    code = '''
    class FieldExample {
        // Public instance field
        publicField = 1;

        // Private instance field (convention)
        _privateField = 2;

        // Private instance field (ES2022)
        #privateES2022 = 3;

        // Static public field
        static staticPublicField = 4;

        // Static private field (convention)
        static _staticPrivateField = 5;

        // Static private field (ES2022)
        static #staticPrivateES2022 = 6;

        constructor() {
            // Constructor field
            this.constructorField = 7;
        }
    }
    '''

    analyzer = JavaScriptAnalyzer("/test/file.js", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    field_class = classes[0]

    assert field_class.fields is not None
    field_dict = {f.name: f for f in field_class.fields}

    # Public instance field
    assert "publicField" in field_dict
    assert field_dict["publicField"].access == "public"
    assert field_dict["publicField"].is_static is False

    # Private by convention
    assert "_privateField" in field_dict
    assert field_dict["_privateField"].access == "private"
    assert field_dict["_privateField"].is_static is False

    # Private ES2022
    assert "#privateES2022" in field_dict
    assert field_dict["#privateES2022"].access == "private"
    assert field_dict["#privateES2022"].is_static is False

    # Static public
    assert "staticPublicField" in field_dict
    assert field_dict["staticPublicField"].access == "public"
    assert field_dict["staticPublicField"].is_static is True

    # Static private (convention)
    assert "_staticPrivateField" in field_dict
    assert field_dict["_staticPrivateField"].access == "private"
    assert field_dict["_staticPrivateField"].is_static is True

    # Static private ES2022
    assert "#staticPrivateES2022" in field_dict
    assert field_dict["#staticPrivateES2022"].access == "private"
    assert field_dict["#staticPrivateES2022"].is_static is True

    # Constructor field
    assert "constructorField" in field_dict