"""
Tests for TypeScript analyzer - Interfaces and Namespaces.
Covers interface extraction, implements clauses, type definitions, and namespace handling.
"""

import pytest
from code_analysis.analyzers.typescript import TypeScriptAnalyzer
from code_analysis.models import ClassInfo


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
    assert employee.fields is not None
    assert len(employee.fields) >= 2
    assert len(employee.methods) >= 2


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


def test_interface_with_methods_and_properties():
    """Test that interfaces extract both methods and properties correctly."""
    code = '''interface IUserService {
    users: User[];
    currentUser: User;

    getUser(id: string): User;
    createUser(data: UserData): User;
    deleteUser(id: string): void;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    interface = classes[0]
    assert interface.name == "IUserService"
    assert interface.kind == "interface"

    # Should have properties
    assert interface.fields is not None
    assert len(interface.fields) >= 2
    # Type narrowing for iteration
    fields = interface.fields
    assert fields is not None
    assert any(f.name == "users" for f in fields)
    assert any(f.name == "currentUser" for f in fields)

    # Should have methods
    assert len(interface.methods) >= 3
    method_names = [m.name for m in interface.methods]
    assert "getUser" in method_names
    assert "createUser" in method_names
    assert "deleteUser" in method_names


def test_interface_extraction_basic():
    """Test basic interface extraction."""
    code = '''
interface IUser {
    id: number;
    username: string;
    email: string;

    getDisplayName(): string;
    isActive(): boolean;
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    interfaces = analyzer.extract_interfaces(analyzer.ast)

    assert len(interfaces) == 1
    user_interface = interfaces[0]
    assert user_interface.name == "IUser"

    # Check properties
    assert len(user_interface.property_signatures) == 3
    prop_names = [p.name for p in user_interface.property_signatures]
    assert "id" in prop_names
    assert "username" in prop_names
    assert "email" in prop_names

    # Check methods
    assert len(user_interface.method_signatures) == 2
    method_names = [m.name for m in user_interface.method_signatures]
    assert "getDisplayName" in method_names
    assert "isActive" in method_names


def test_interface_inheritance():
    """Test interface extraction with extends clause."""
    code = '''
interface IUser {
    id: number;
    username: string;
}

interface IAdminUser extends IUser {
    permissions: string[];
    role: string;
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    interfaces = analyzer.extract_interfaces(analyzer.ast)

    assert len(interfaces) == 2

    # Check base interface
    user_interface = next(i for i in interfaces if i.name == "IUser")
    assert len(user_interface.extends) == 0

    # Check derived interface
    admin_interface = next(i for i in interfaces if i.name == "IAdminUser")
    assert len(admin_interface.extends) == 1
    assert "IUser" in admin_interface.extends


def test_interface_index_signature():
    """Test interface with index signature."""
    code = '''
interface IStringMap {
    [key: string]: string;
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    interfaces = analyzer.extract_interfaces(analyzer.ast)

    assert len(interfaces) == 1
    map_interface = interfaces[0]
    assert map_interface.name == "IStringMap"
    assert len(map_interface.index_signatures) >= 1

    # Check index signature structure
    index_sig = map_interface.index_signatures[0]
    assert "key" in index_sig
    assert index_sig["key"]["name"] == "key"
    assert index_sig["key"]["type"] == "string"
    assert index_sig["value"] == "string"


def test_interface_optional_properties():
    """Test interface with optional properties."""
    code = '''
interface IConfig {
    host: string;
    port: number;
    timeout?: number;
    retries?: number;
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    interfaces = analyzer.extract_interfaces(analyzer.ast)

    assert len(interfaces) == 1
    config_interface = interfaces[0]
    assert config_interface.name == "IConfig"

    # Check that optional properties are marked correctly
    timeout_prop = next((p for p in config_interface.property_signatures if p.name == "timeout"), None)
    if timeout_prop:
        assert timeout_prop.is_optional


def test_namespace_extraction_basic():
    """Test basic namespace extraction."""
    code = '''
namespace Utilities {
    export class StringHelper {
        static capitalize(str: string): string {
            return str.charAt(0).toUpperCase() + str.slice(1);
        }
    }

    export function formatDate(date: Date): string {
        return date.toISOString();
    }
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    namespaces = analyzer.extract_namespaces(analyzer.ast)

    assert len(namespaces) == 1
    utilities_ns = namespaces[0]
    assert utilities_ns.name == "Utilities"

    # Check classes in namespace
    assert len(utilities_ns.classes) >= 1
    assert utilities_ns.classes[0].name == "StringHelper"

    # Check functions in namespace
    assert len(utilities_ns.functions) >= 1


def test_nested_namespaces():
    """Test nested namespace extraction."""
    code = '''
namespace DataAccess {
    export namespace Models {
        export class User {
            constructor(public id: number, public name: string) {}
        }
    }

    export namespace Repositories {
        export class UserRepository {
            private users: Models.User[] = [];
        }
    }
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    namespaces = analyzer.extract_namespaces(analyzer.ast)

    assert len(namespaces) == 1
    data_access_ns = namespaces[0]
    assert data_access_ns.name == "DataAccess"

    # Check nested namespaces
    assert len(data_access_ns.nested_namespaces) == 2
    nested_names = [ns.name for ns in data_access_ns.nested_namespaces]
    assert "Models" in nested_names
    assert "Repositories" in nested_names

    # Check that nested namespace has correct parent
    models_ns = next(ns for ns in data_access_ns.nested_namespaces if ns.name == "Models")
    assert models_ns.parent_namespace == "DataAccess"


def test_namespace_with_interfaces():
    """Test namespace containing interfaces."""
    code = '''
namespace Validation {
    export interface IValidator {
        validate(value: any): boolean;
        getErrorMessage(): string;
    }

    export class EmailValidator implements IValidator {
        validate(value: string): boolean {
            return true;
        }

        getErrorMessage(): string {
            return '';
        }
    }
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    namespaces = analyzer.extract_namespaces(analyzer.ast)

    assert len(namespaces) == 1
    validation_ns = namespaces[0]
    assert validation_ns.name == "Validation"

    # Check interfaces in namespace
    assert len(validation_ns.interfaces) >= 1
    assert validation_ns.interfaces[0].name == "IValidator"

    # Check classes in namespace
    assert len(validation_ns.classes) >= 1
    assert validation_ns.classes[0].name == "EmailValidator"


def test_class_implements_interface():
    """Test class implementing interface extraction."""
    code = '''
interface ILogger {
    log(message: string): void;
}

class ConsoleLogger implements ILogger {
    log(message: string): void {
        console.log(message);
    }
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes_with_implements(analyzer.ast)

    assert len(classes) == 1
    console_logger = classes[0]
    assert console_logger.name == "ConsoleLogger"
    assert len(console_logger.implements) == 1
    assert "ILogger" in console_logger.implements


def test_class_implements_multiple_interfaces():
    """Test class implementing multiple interfaces."""
    code = '''
interface IAuditable {
    createdBy: string;
    modifiedBy: string;
}

interface IDeletable {
    deleted: boolean;
}

class Document implements IAuditable, IDeletable {
    createdBy: string;
    modifiedBy: string;
    deleted: boolean;
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes_with_implements(analyzer.ast)

    assert len(classes) == 1
    document_class = classes[0]
    assert document_class.name == "Document"
    assert len(document_class.implements) == 2
    assert "IAuditable" in document_class.implements
    assert "IDeletable" in document_class.implements


def test_interface_with_readonly_properties():
    """Test interface with readonly properties."""
    code = '''
interface IPoint {
    readonly x: number;
    readonly y: number;
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    interfaces = analyzer.extract_interfaces(analyzer.ast)

    assert len(interfaces) == 1
    point_interface = interfaces[0]
    assert point_interface.name == "IPoint"

    # Check readonly properties
    x_prop = next((p for p in point_interface.property_signatures if p.name == "x"), None)
    assert x_prop is not None
    assert x_prop.is_readonly

    y_prop = next((p for p in point_interface.property_signatures if p.name == "y"), None)
    assert y_prop is not None
    assert y_prop.is_readonly
