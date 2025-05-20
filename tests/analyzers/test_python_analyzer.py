"""
Tests for the Python analyzer implementation.
"""

import pytest
from code_analysis.analyzers.python import PythonAnalyzer
from code_analysis.models import ClassInfo, FunctionInfo, Documentation, MethodParameter


def test_python_analyzer_initialization():
    """Test Python analyzer initialization."""
    analyzer = PythonAnalyzer("/test/file.py", "")
    assert analyzer.get_language() == "python"
    assert analyzer.get_class_node_types() == ["class_definition"]


def test_class_extraction():
    """Test extraction of Python classes."""
    code = '''
    """Module docstring."""
    
    # Base class
    class BaseClass:
        """Base class docstring."""
        def __init__(self):
            self.field = 1
            
        def method(self):
            """Method docstring."""
            pass
            
    # Child class
    class ChildClass(BaseClass):
        """Child class docstring."""
        def __init__(self):
            super().__init__()
            self.child_field = 2
    '''
    
    analyzer = PythonAnalyzer("/test/file.py", code)
    classes = analyzer.extract_classes(analyzer.ast)
    
    assert len(classes) == 2
    
    # Check base class
    base = next(c for c in classes if c.name == "BaseClass")
    assert isinstance(base, ClassInfo)
    assert base.doc.summary == "Base class docstring."
    assert len(base.methods) == 2  # __init__ and method
    assert len(base.fields) == 1
    assert base.fields[0].name == "field"
    
    # Check child class
    child = next(c for c in classes if c.name == "ChildClass")
    assert isinstance(child, ClassInfo)
    assert child.doc.summary == "Child class docstring."
    assert len(child.methods) == 1  # __init__
    assert len(child.fields) == 1
    assert child.fields[0].name == "child_field"
    assert child.bases == ["BaseClass"]


def test_function_extraction():
    """Test extraction of Python functions."""
    code = '''
    def simple_function():
        """Simple function docstring."""
        pass
        
    def function_with_params(a, b=1, *args, **kwargs):
        """Function with parameters."""
        return a + b
        
    class Test:
        def method(self):
            pass
    '''
    
    analyzer = PythonAnalyzer("/test/file.py", code)
    functions = analyzer.extract_functions(analyzer.ast)
    
    assert len(functions) == 2  # Should not include the class method
    
    # Check simple function
    simple = next(f for f in functions if f.name == "simple_function")
    assert isinstance(simple, FunctionInfo)
    assert simple.doc.summary == "Simple function docstring."
    assert len(simple.parameters) == 0
    
    # Check function with parameters
    complex_func = next(f for f in functions if f.name == "function_with_params")
    assert isinstance(complex_func, FunctionInfo)
    assert complex_func.doc.summary == "Function with parameters."
    assert len(complex_func.parameters) == 4
    param_names = [p.name for p in complex_func.parameters]
    assert param_names == ["a", "b", "args", "kwargs"]


def test_dependency_extraction():
    """Test extraction of Python dependencies."""
    code = '''
    import os
    import sys as system
    from datetime import datetime, timedelta
    from .local_module import something
    from ..parent.module import another_thing
    
    def main():
        pass
    '''
    
    analyzer = PythonAnalyzer("/test/file.py", code)
    deps = analyzer.extract_dependencies()
    
    assert len(deps) == 5
    assert "os" in deps
    assert "sys" in deps
    assert "datetime" in deps
    assert "local_module" in deps
    assert "parent.module" in deps


def test_complete_analysis():
    """Test complete analysis of a Python file."""
    code = '''
    """Module docstring."""
    
    import os
    from datetime import datetime
    
    class Person:
        """Represents a person."""
        
        def __init__(self, name):
            self.name = name
            self._created = datetime.now()
            
        def greet(self):
            """Return a greeting."""
            return f"Hello, {self.name}!"
            
    def create_person(name):
        """Create a new person."""
        return Person(name)
    '''
    
    analyzer = PythonAnalyzer("/test/file.py", code)
    result = analyzer.analyze()
    
    assert result.language == "python"
    assert result.filepath == "/test/file.py"
    
    # Check classes
    assert len(result.classes) == 1
    person_class = result.classes[0]
    assert person_class.name == "Person"
    assert person_class.doc.summary == "Represents a person."
    assert len(person_class.methods) == 2
    assert len(person_class.fields) == 2
    
    # Check functions
    assert len(result.functions) == 1
    create_func = result.functions[0]
    assert create_func.name == "create_person"
    assert create_func.doc.summary == "Create a new person."
    
    # Check dependencies
    assert len(result.dependencies) == 2
    assert "os" in result.dependencies
    assert "datetime" in result.dependencies
    
    # Check metrics and code smells are present
    assert result.metrics is not None
    assert isinstance(result.code_smells, list)


def test_error_handling():
    """Test error handling in Python analyzer."""
    # Test with invalid Python code
    code = '''
    class Test
        def invalid_method(x y):
            pass
    '''
    
    analyzer = PythonAnalyzer("/test/file.py", code)
    result = analyzer.analyze()
    
    # Analysis should complete but may contain errors
    assert result is not None
    assert result.classes == []  # No classes should be extracted from invalid code
    assert result.functions == []  # No functions should be extracted from invalid code