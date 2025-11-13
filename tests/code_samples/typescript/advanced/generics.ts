/**
 * TypeScript Generics Sample
 * Tests generic type parameters, constraints, and complex type relationships
 */

// Generic class with single type parameter
class Container<T> {
    private value: T;

    constructor(value: T) {
        this.value = value;
    }

    getValue(): T {
        return this.value;
    }

    setValue(value: T): void {
        this.value = value;
    }
}

// Generic class with type constraint
class Repository<T extends { id: number }> {
    private items: T[] = [];

    add(item: T): void {
        this.items.push(item);
    }

    findById(id: number): T | undefined {
        return this.items.find(item => item.id === id);
    }

    getAll(): T[] {
        return [...this.items];
    }
}

// Multiple type parameters
class KeyValuePair<K, V> {
    constructor(
        public key: K,
        public value: V
    ) {}

    getKey(): K {
        return this.key;
    }

    getValue(): V {
        return this.value;
    }
}

// Generic with complex constraints
class DataProcessor<
    TInput extends Record<string, unknown>,
    TOutput extends { processed: boolean }
> {
    process(input: TInput): TOutput {
        // Processing logic
        return { ...input, processed: true } as TOutput;
    }

    batchProcess(inputs: TInput[]): TOutput[] {
        return inputs.map(input => this.process(input));
    }
}

// Generic factory pattern
class Factory<T> {
    private creator: () => T;

    constructor(creator: () => T) {
        this.creator = creator;
    }

    create(): T {
        return this.creator();
    }

    createMany(count: number): T[] {
        return Array(count).fill(null).map(() => this.create());
    }
}

// Generic with default type parameter
class Cache<T = string> {
    private storage: Map<string, T> = new Map();

    set(key: string, value: T): void {
        this.storage.set(key, value);
    }

    get(key: string): T | undefined {
        return this.storage.get(key);
    }

    has(key: string): boolean {
        return this.storage.has(key);
    }

    clear(): void {
        this.storage.clear();
    }
}

// Generic with union type constraint
class Validator<T extends string | number | boolean> {
    validate(value: T, rules: Array<(val: T) => boolean>): boolean {
        return rules.every(rule => rule(value));
    }
}

export { Container, Repository, KeyValuePair, DataProcessor, Factory, Cache, Validator };
