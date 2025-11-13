/**
 * TypeScript Interfaces Sample
 * Tests interface declarations, inheritance, and advanced interface features
 */

// Basic interface
interface ILogger {
    log(message: string): void;
    error(message: string): void;
    warn(message: string): void;
}

// Interface with properties and methods
interface IUser {
    id: number;
    username: string;
    email: string;
    createdAt: Date;

    getDisplayName(): string;
    isActive(): boolean;
}

// Interface inheritance
interface IAdminUser extends IUser {
    permissions: string[];
    role: string;

    hasPermission(permission: string): boolean;
}

// Multiple interface inheritance
interface IAuditable {
    createdBy: string;
    modifiedBy: string;
    lastModified: Date;
}

interface IDeletable {
    deleted: boolean;
    deletedAt?: Date;
}

interface IDocument extends IAuditable, IDeletable {
    id: string;
    title: string;
    content: string;
}

// Interface with index signature
interface IStringMap {
    [key: string]: string;
}

interface ITypedDictionary<T> {
    [key: string]: T;
    length: number;
}

// Interface with optional properties
interface IConfig {
    host: string;
    port: number;
    timeout?: number;
    retries?: number;
}

// Interface with readonly properties
interface IPoint {
    readonly x: number;
    readonly y: number;
}

// Interface with call signature
interface IComparator<T> {
    (a: T, b: T): number;
}

// Interface with construct signature
interface IConstructable<T> {
    new (...args: any[]): T;
}

// Interface for class implementation
class ConsoleLogger implements ILogger {
    log(message: string): void {
        console.log(message);
    }

    error(message: string): void {
        console.error(message);
    }

    warn(message: string): void {
        console.warn(message);
    }
}

class User implements IUser {
    constructor(
        public id: number,
        public username: string,
        public email: string,
        public createdAt: Date
    ) {}

    getDisplayName(): string {
        return this.username;
    }

    isActive(): boolean {
        return true;
    }
}

class AdminUser extends User implements IAdminUser {
    constructor(
        id: number,
        username: string,
        email: string,
        createdAt: Date,
        public permissions: string[],
        public role: string
    ) {
        super(id, username, email, createdAt);
    }

    hasPermission(permission: string): boolean {
        return this.permissions.includes(permission);
    }
}

// Generic interface
interface IRepository<T> {
    findById(id: string): Promise<T | null>;
    findAll(): Promise<T[]>;
    save(entity: T): Promise<T>;
    delete(id: string): Promise<boolean>;
}

// Interface with method overloads
interface IConverter {
    convert(value: string): number;
    convert(value: number): string;
    convert(value: boolean): string;
}

export {
    ILogger,
    IUser,
    IAdminUser,
    IDocument,
    IStringMap,
    ITypedDictionary,
    IConfig,
    IPoint,
    IComparator,
    IConstructable,
    IRepository,
    IConverter,
    ConsoleLogger,
    User,
    AdminUser
};
