"""
Tests for the TSX (TypeScript with JSX) analyzer.

These tests verify that TSX files are parsed correctly and that JSX syntax
doesn't break class/function extraction.
"""

import pytest
from pathlib import Path

from code_analysis.analyzers.tsx import TSXAnalyzer
from code_analysis.analyzers.base import AnalyzerConfig


@pytest.fixture
def tsx_sample_path():
    """Path to the TSX sample file."""
    return Path(__file__).parent.parent / "code_samples" / "tsx" / "sample_component.tsx"


@pytest.fixture
def tsx_analyzer(tsx_sample_path):
    """Create a TSXAnalyzer instance with the sample file."""
    code = tsx_sample_path.read_text()
    return TSXAnalyzer(str(tsx_sample_path), code)


def test_tsx_language_identifier(tsx_analyzer):
    """Test that TSXAnalyzer returns 'tsx' as the language identifier."""
    assert tsx_analyzer.get_language() == "tsx"


def test_tsx_parses_without_errors(tsx_analyzer):
    """Test that TSX files parse without errors despite JSX syntax."""
    result = tsx_analyzer.analyze()

    # Should have no errors
    assert len(result.errors) == 0, f"Expected no errors, but got: {result.errors}"


def test_tsx_extracts_typescript_classes(tsx_analyzer):
    """Test that TypeScript classes in TSX files are extracted correctly."""
    result = tsx_analyzer.analyze()

    # Should extract classes
    assert len(result.classes) > 0, "Expected to extract classes from TSX file"

    # Check for specific classes
    class_names = [cls.name for cls in result.classes]
    assert "UserService" in class_names, "Expected to find UserService class"


def test_tsx_extracts_interfaces(tsx_analyzer):
    """Test that TypeScript interfaces in TSX files are extracted."""
    result = tsx_analyzer.analyze()

    # Should extract interfaces
    interface_names = [cls.name for cls in result.classes if cls.kind == "interface"]
    assert len(interface_names) > 0, "Expected to extract interfaces from TSX file"

    # Check for specific interfaces
    assert "UserProps" in interface_names, "Expected to find UserProps interface"


def test_tsx_class_methods_extracted(tsx_analyzer):
    """Test that methods from classes in TSX files are extracted."""
    result = tsx_analyzer.analyze()

    # Find the UserService class
    user_service = next((cls for cls in result.classes if cls.name == "UserService"), None)
    assert user_service is not None, "UserService class should be extracted"

    # Check methods
    assert len(user_service.methods) > 0, "UserService should have methods"
    method_names = [m.name for m in user_service.methods]
    assert "constructor" in method_names, "Expected constructor method"


def test_tsx_jsx_does_not_break_extraction(tsx_analyzer):
    """Test that JSX elements don't cause extraction to fail."""
    result = tsx_analyzer.analyze()

    # Should successfully extract classes/functions
    assert len(result.classes) > 0, "Classes should be extracted despite JSX"

    # Should not have JSX-related errors
    jsx_errors = [err for err in result.errors if "jsx" in err.lower()]
    assert len(jsx_errors) == 0, f"JSX should not cause errors: {jsx_errors}"


def test_tsx_inherits_typescript_features(tsx_analyzer):
    """Test that TSX analyzer inherits TypeScript-specific features."""
    result = tsx_analyzer.analyze()

    # Check that TypeScript features are preserved
    # (interfaces, type annotations, etc.)
    has_interfaces = any(cls.kind == "interface" for cls in result.classes)
    assert has_interfaces, "TypeScript interface extraction should work in TSX"


def test_tsx_dependencies_extracted(tsx_analyzer):
    """Test that import dependencies are extracted from TSX files."""
    result = tsx_analyzer.analyze()

    # Should extract dependencies
    assert len(result.dependencies) > 0, "Expected to extract dependencies"

    # Should include React import
    assert "react" in result.dependencies, "Expected React import to be extracted"


def test_tsx_file_with_only_jsx():
    """Test TSX file that contains only JSX without classes."""
    tsx_code = """
import React from 'react';

const SimpleComponent = () => {
    return (
        <div>
            <h1>Hello World</h1>
            <p>This is a simple component</p>
        </div>
    );
};

export default SimpleComponent;
"""
    analyzer = TSXAnalyzer("test.tsx", tsx_code)
    result = analyzer.analyze()

    # Should parse without errors
    assert len(result.errors) == 0, "Simple JSX should not cause errors"


def test_tsx_nested_jsx_elements():
    """Test that deeply nested JSX elements are handled correctly."""
    tsx_code = """
import React from 'react';

const NestedComponent = () => {
    return (
        <div>
            <header>
                <nav>
                    <ul>
                        <li><a href="/">Home</a></li>
                        <li><a href="/about">About</a></li>
                    </ul>
                </nav>
            </header>
            <main>
                <article>
                    <h1>Title</h1>
                    <p>Content</p>
                </article>
            </main>
        </div>
    );
};
"""
    analyzer = TSXAnalyzer("nested.tsx", tsx_code)
    result = analyzer.analyze()

    # Should parse without errors
    assert len(result.errors) == 0, "Nested JSX should not cause errors"


def test_tsx_with_typescript_generics():
    """Test TSX file with TypeScript generics."""
    tsx_code = """
import React from 'react';

interface Props<T> {
    items: T[];
    renderItem: (item: T) => React.ReactNode;
}

class GenericList<T> {
    private items: T[];

    constructor(items: T[]) {
        this.items = items;
    }

    getItems(): T[] {
        return this.items;
    }
}
"""
    analyzer = TSXAnalyzer("generics.tsx", tsx_code)
    result = analyzer.analyze()

    # Should extract the generic class
    assert len(result.classes) > 0, "Generic classes should be extracted"

    # Check for GenericList class
    class_names = [cls.name for cls in result.classes]
    assert "GenericList" in class_names, "GenericList should be extracted"


def test_tsx_complex_jsx_expressions():
    """Test TSX with complex JSX expressions and conditional rendering."""
    tsx_code = """
import React from 'react';

const ComplexComponent = ({ items, isLoading }) => {
    return (
        <div>
            {isLoading ? (
                <div>Loading...</div>
            ) : (
                <ul>
                    {items.map((item, index) => (
                        <li key={index}>
                            {item.name} - {item.value}
                        </li>
                    ))}
                </ul>
            )}
        </div>
    );
};
"""
    analyzer = TSXAnalyzer("complex.tsx", tsx_code)
    result = analyzer.analyze()

    # Should parse without errors
    assert len(result.errors) == 0, "Complex JSX expressions should not cause errors"


def test_tsx_class_with_jsx_in_method():
    """Test TypeScript class with JSX in a method (e.g., React class component)."""
    tsx_code = """
import React from 'react';

interface State {
    count: number;
}

class Counter extends React.Component<{}, State> {
    constructor(props: {}) {
        super(props);
        this.state = { count: 0 };
    }

    increment(): void {
        this.setState({ count: this.state.count + 1 });
    }

    render() {
        return (
            <div>
                <p>Count: {this.state.count}</p>
                <button onClick={() => this.increment()}>
                    Increment
                </button>
            </div>
        );
    }
}
"""
    analyzer = TSXAnalyzer("class_component.tsx", tsx_code)
    result = analyzer.analyze()

    # Should extract the class
    class_names = [cls.name for cls in result.classes]
    assert "Counter" in class_names, "Counter class should be extracted"

    # Should extract methods
    counter_class = next(cls for cls in result.classes if cls.name == "Counter")
    method_names = [m.name for m in counter_class.methods]
    assert "render" in method_names, "render method should be extracted"
    assert "increment" in method_names, "increment method should be extracted"
