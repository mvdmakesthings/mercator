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