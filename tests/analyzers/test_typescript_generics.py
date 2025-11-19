"""
Tests for TypeScript analyzer - Generics.
Covers generic type parameters, constraints, nested generics, and generic functions.
"""

import pytest
from code_analysis.analyzers.typescript import TypeScriptAnalyzer
from code_analysis.models import ClassInfo, FunctionInfo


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


def test_generic_constraints_detailed():
    """Test extraction of generic type constraints with detailed assertions."""
    code = '''interface Identifiable {
    id: string;
}

class Repository<T extends Identifiable> {
    items: T[];
}

class AdvancedRepo<T extends Identifiable, U extends T> {
    process(item: U): T {
        return item;
    }
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    # Find Repository class
    repo = next((c for c in classes if c.name == "Repository"), None)
    assert repo is not None
    assert repo.generics is not None
    assert len(repo.generics) == 1
    # Should include the constraint
    assert "extends" in repo.generics[0].lower()
    assert "Identifiable" in repo.generics[0]

    # Find AdvancedRepo class
    advanced = next((c for c in classes if c.name == "AdvancedRepo"), None)
    assert advanced is not None
    assert advanced.generics is not None
    assert len(advanced.generics) == 2
    # Both generics should have constraints
    assert any("extends" in g.lower() for g in advanced.generics)


def test_complex_generic_constraints():
    """Test extraction of complex generic constraints with multiple bounds."""
    code = '''class Container<T extends Serializable & Comparable> {
    item: T;
}

interface Repository<K extends string | number, V extends object> {
    get(key: K): V;
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    classes = analyzer.extract_classes(analyzer.ast)

    container = next((c for c in classes if c.name == "Container"), None)
    assert container is not None
    assert container.generics is not None
    assert len(container.generics) >= 1
    # Should capture the constraint
    assert "extends" in container.generics[0].lower()


def test_interface_with_generics():
    """Test interface extraction with generic type parameters."""
    code = '''
interface IRepository<T> {
    findById(id: string): Promise<T | null>;
    findAll(): Promise<T[]>;
    save(entity: T): Promise<T>;
}
'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    interfaces = analyzer.extract_interfaces(analyzer.ast)

    assert len(interfaces) == 1
    repo_interface = interfaces[0]
    assert repo_interface.name == "IRepository"
    assert len(repo_interface.type_parameters) == 1
    assert repo_interface.type_parameters[0].name == "T"

    # Check methods
    assert len(repo_interface.method_signatures) == 3


def test_interface_with_generics_extraction():
    """Test interface with generic type parameters extraction."""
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


def test_feature_parity_summary():
    """Comprehensive test validating feature parity with C# analyzer."""
    # Note: tree-sitter-typescript has a parser limitation where decorators on methods
    # inside abstract classes cause syntax errors, so we test with a regular class
    code = '''/**
 * Generic repository with constraints
 */
class BaseRepository<T extends Entity, TId extends string | number> {
    /**
     * Collection of items
     */
    @Inject()
    protected readonly items: T[];

    /**
     * Find entity by ID
     * @param id - The entity ID
     * @returns The found entity or null
     */
    @Cache()
    public findById(id: TId): T | null {
        return null;
    }

    /**
     * Save entity
     */
    @Transaction()
    private async save(entity: T): Promise<void> {
        // implementation
    }
}

/**
 * User service interface
 */
interface IUserService<T> {
    getUser(id: string): T;
    users: T[];
}'''

    analyzer = TypeScriptAnalyzer("/test/file.ts", code)
    result = analyzer.analyze()

    assert len(result.classes) >= 1

    # Find the BaseRepository class
    base_repo = next((c for c in result.classes if c.name == "BaseRepository"), None)
    assert base_repo is not None

    # Verify all features:
    # 1. Generic constraints
    assert base_repo.generics is not None
    assert len(base_repo.generics) == 2
    assert any("extends" in g for g in base_repo.generics)

    # 2. Documentation
    assert base_repo.doc is not None

    # 3. Fields with access modifiers, decorators
    assert base_repo.fields is not None
    items_field = next((f for f in base_repo.fields if f.name == "items"), None)
    if items_field:
        assert items_field.access is not None
        access_lower = items_field.access.lower()
        assert "protected" in access_lower
        assert "readonly" in access_lower
        # Field should have decorator
        assert items_field.attributes is not None
        assert len(items_field.attributes) >= 1

    # 4. Methods with access modifiers, decorators
    find_by_id = next((m for m in base_repo.methods if m.name == "findById"), None)
    assert find_by_id is not None
    assert find_by_id.access == "public"
    # Method should have decorator
    assert find_by_id.attributes is not None
    assert len(find_by_id.attributes) >= 1

    save_method = next((m for m in base_repo.methods if m.name == "save"), None)
    assert save_method is not None
    assert save_method.access == "private"
    # Method should have decorator
    assert save_method.attributes is not None
    assert len(save_method.attributes) >= 1

    # 5. Interface extraction
    interface = next((c for c in result.classes if c.name == "IUserService"), None)
    assert interface is not None
    assert interface.kind == "interface"
    assert interface.generics is not None
