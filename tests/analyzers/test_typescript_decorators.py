"""
Tests for TypeScript analyzer - Decorators.
Covers decorator extraction on classes, methods, fields, and complex decorator patterns.
"""

import pytest
from code_analysis.analyzers.typescript import TypeScriptAnalyzer
from code_analysis.models import ClassInfo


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
    assert user.fields is not None
    assert len(user.fields) >= 2
    assert len(user.methods) >= 2


def test_decorator_extraction_on_class():
    """Test extraction of decorators on class declarations."""
    code = '''@Entity
@Table("users")
class User {
    name: string;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    user_class = classes[0]
    assert user_class.name == "User"
    assert user_class.attributes is not None
    assert len(user_class.attributes) >= 1
    # Should have at least one decorator extracted (without @ prefix)
    assert any("Entity" in attr or 'Table("users")' in attr for attr in user_class.attributes)


def test_decorator_extraction_on_methods():
    """Test extraction of decorators on method declarations."""
    code = '''class Controller {
    @Get("/users")
    @Auth("admin")
    getUsers(): User[] {
        return [];
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    controller_class = classes[0]
    get_users = next((m for m in controller_class.methods if m.name == "getUsers"), None)
    assert get_users is not None
    assert get_users.attributes is not None
    assert len(get_users.attributes) >= 1
    # Should have decorators extracted
    assert any("@Get" in attr or "@Auth" in attr for attr in get_users.attributes)


def test_decorator_extraction_on_fields():
    """Test extraction of decorators on field declarations."""
    code = '''class User {
    @Column()
    @Index()
    email: string;

    @Column({ nullable: true })
    phoneNumber: string;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    user_class = classes[0]
    assert user_class.fields is not None

    email_field = next((f for f in user_class.fields if f.name == "email"), None)
    assert email_field is not None
    assert email_field.attributes is not None
    assert len(email_field.attributes) >= 1
    # Should have decorators extracted
    assert any("@Column" in attr or "@Index" in attr for attr in email_field.attributes)


def test_multiple_decorators_on_single_element():
    """Test extraction of multiple decorators on a single class/method/field."""
    code = '''@Injectable()
@Singleton()
@Log()
class Service {
    @Validate()
    @Transform()
    data: string;

    @Async()
    @Retry(3)
    @Timeout(5000)
    async process(): Promise<void> {}
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    service_class = classes[0]

    # Class should have multiple decorators
    assert service_class.attributes is not None
    assert len(service_class.attributes) >= 2

    # Field should have multiple decorators
    assert service_class.fields is not None
    data_field = next((f for f in service_class.fields if f.name == "data"), None)
    assert data_field is not None
    assert data_field.attributes is not None
    assert len(data_field.attributes) >= 2

    # Method should have multiple decorators
    process_method = next((m for m in service_class.methods if m.name == "process"), None)
    assert process_method is not None
    assert process_method.attributes is not None
    assert len(process_method.attributes) >= 2


def test_decorator_with_complex_arguments():
    """Test extraction of decorators with complex arguments."""
    code = '''class User {
    @Column({ type: "varchar", length: 255, nullable: false })
    email: string;

    @Index("idx_username", { unique: true })
    @Column({ type: "varchar" })
    username: string;

    @Route("/users/:id", { method: "GET", auth: true })
    getUser(id: string): User {
        return this;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    assert len(classes) == 1
    user = classes[0]

    # Check email field with complex decorator
    assert user.fields is not None
    email_field = next((f for f in user.fields if f.name == "email"), None)
    assert email_field is not None
    assert email_field.attributes is not None
    assert len(email_field.attributes) >= 1
    # Decorator should preserve arguments
    email_attrs = email_field.attributes
    assert email_attrs is not None
    column_decorator = next((d for d in email_attrs if "@Column" in d), None)
    assert column_decorator is not None
    assert "varchar" in column_decorator
    assert "255" in column_decorator

    # Check username field with multiple decorators
    username_field = next((f for f in user.fields if f.name == "username"), None)
    assert username_field is not None
    assert username_field.attributes is not None
    assert len(username_field.attributes) >= 2

    # Check method with decorator
    get_user = next((m for m in user.methods if m.name == "getUser"), None)
    assert get_user is not None
    assert get_user.attributes is not None
    route_decorator = next((d for d in get_user.attributes if "@Route" in d), None)
    assert route_decorator is not None
    assert "/users/:id" in route_decorator
