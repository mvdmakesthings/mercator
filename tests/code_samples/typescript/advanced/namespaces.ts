/**
 * TypeScript Namespaces Sample
 * Tests namespace declarations, nested namespaces, and namespace merging
 */

// Basic namespace
namespace Utilities {
    export class StringHelper {
        static capitalize(str: string): string {
            return str.charAt(0).toUpperCase() + str.slice(1);
        }

        static reverse(str: string): string {
            return str.split('').reverse().join('');
        }
    }

    export class NumberHelper {
        static isEven(num: number): boolean {
            return num % 2 === 0;
        }

        static isOdd(num: number): boolean {
            return num % 2 !== 0;
        }
    }

    export function formatDate(date: Date): string {
        return date.toISOString();
    }
}

// Nested namespaces
namespace DataAccess {
    export namespace Models {
        export class User {
            constructor(
                public id: number,
                public name: string
            ) {}
        }

        export class Product {
            constructor(
                public id: number,
                public name: string,
                public price: number
            ) {}
        }
    }

    export namespace Repositories {
        export class UserRepository {
            private users: Models.User[] = [];

            add(user: Models.User): void {
                this.users.push(user);
            }

            findById(id: number): Models.User | undefined {
                return this.users.find(u => u.id === id);
            }

            getAll(): Models.User[] {
                return [...this.users];
            }
        }

        export class ProductRepository {
            private products: Models.Product[] = [];

            add(product: Models.Product): void {
                this.products.push(product);
            }

            findById(id: number): Models.Product | undefined {
                return this.products.find(p => p.id === id);
            }

            getAll(): Models.Product[] {
                return [...this.products];
            }
        }
    }

    export namespace Services {
        export class UserService {
            private repository = new Repositories.UserRepository();

            createUser(name: string): Models.User {
                const user = new Models.User(
                    this.repository.getAll().length + 1,
                    name
                );
                this.repository.add(user);
                return user;
            }

            getUser(id: number): Models.User | undefined {
                return this.repository.findById(id);
            }
        }
    }
}

// Namespace with interface
namespace Validation {
    export interface IValidator {
        validate(value: any): boolean;
        getErrorMessage(): string;
    }

    export class EmailValidator implements IValidator {
        private error: string = '';

        validate(value: string): boolean {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            const isValid = emailRegex.test(value);
            if (!isValid) {
                this.error = 'Invalid email format';
            }
            return isValid;
        }

        getErrorMessage(): string {
            return this.error;
        }
    }

    export class RequiredValidator implements IValidator {
        private error: string = '';

        validate(value: any): boolean {
            const isValid = value != null && value !== '';
            if (!isValid) {
                this.error = 'Value is required';
            }
            return isValid;
        }

        getErrorMessage(): string {
            return this.error;
        }
    }
}

// Namespace merging (multiple namespace declarations with same name)
namespace Configuration {
    export interface ISettings {
        theme: string;
        language: string;
    }

    export class SettingsManager {
        private settings: ISettings;

        constructor(settings: ISettings) {
            this.settings = settings;
        }

        get theme(): string {
            return this.settings.theme;
        }

        get language(): string {
            return this.settings.language;
        }
    }
}

namespace Configuration {
    export function loadSettings(): ISettings {
        return {
            theme: 'dark',
            language: 'en'
        };
    }

    export function saveSettings(settings: ISettings): void {
        console.log('Saving settings:', settings);
    }
}

// Namespace with constants
namespace Constants {
    export const API_BASE_URL = 'https://api.example.com';
    export const API_VERSION = 'v1';
    export const MAX_RETRIES = 3;
    export const TIMEOUT_MS = 5000;

    export namespace HttpStatus {
        export const OK = 200;
        export const CREATED = 201;
        export const BAD_REQUEST = 400;
        export const UNAUTHORIZED = 401;
        export const NOT_FOUND = 404;
        export const SERVER_ERROR = 500;
    }
}

// Namespace with enum
namespace Types {
    export enum UserRole {
        Admin = 'ADMIN',
        User = 'USER',
        Guest = 'GUEST'
    }

    export enum OrderStatus {
        Pending,
        Processing,
        Shipped,
        Delivered,
        Cancelled
    }

    export class RoleChecker {
        static isAdmin(role: UserRole): boolean {
            return role === UserRole.Admin;
        }

        static canEditContent(role: UserRole): boolean {
            return role === UserRole.Admin || role === UserRole.User;
        }
    }
}

export { Utilities, DataAccess, Validation, Configuration, Constants, Types };
