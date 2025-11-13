/**
 * TypeScript Modifiers Sample
 * Tests abstract classes, readonly, override, and various access modifiers
 */

// Abstract class with abstract methods
abstract class Shape {
    abstract getArea(): number;
    abstract getPerimeter(): number;

    describe(): string {
        return `This shape has an area of ${this.getArea()}`;
    }
}

// Concrete implementation with override
class Circle extends Shape {
    constructor(private readonly radius: number) {
        super();
    }

    override getArea(): number {
        return Math.PI * this.radius * this.radius;
    }

    override getPerimeter(): number {
        return 2 * Math.PI * this.radius;
    }

    getRadius(): number {
        return this.radius;
    }
}

class Rectangle extends Shape {
    constructor(
        private readonly width: number,
        private readonly height: number
    ) {
        super();
    }

    override getArea(): number {
        return this.width * this.height;
    }

    override getPerimeter(): number {
        return 2 * (this.width + this.height);
    }

    getDimensions(): { width: number; height: number } {
        return { width: this.width, height: this.height };
    }
}

// Abstract class with concrete and abstract members
abstract class Vehicle {
    protected speed: number = 0;
    protected readonly maxSpeed: number;

    constructor(maxSpeed: number) {
        this.maxSpeed = maxSpeed;
    }

    abstract start(): void;
    abstract stop(): void;

    accelerate(amount: number): void {
        this.speed = Math.min(this.speed + amount, this.maxSpeed);
    }

    decelerate(amount: number): void {
        this.speed = Math.max(this.speed - amount, 0);
    }

    getSpeed(): number {
        return this.speed;
    }
}

class Car extends Vehicle {
    private readonly brand: string;
    private engine: string;

    constructor(brand: string, engine: string, maxSpeed: number) {
        super(maxSpeed);
        this.brand = brand;
        this.engine = engine;
    }

    override start(): void {
        console.log(`${this.brand} car starting...`);
        this.speed = 0;
    }

    override stop(): void {
        console.log(`${this.brand} car stopping...`);
        this.speed = 0;
    }

    getBrand(): string {
        return this.brand;
    }

    getEngine(): string {
        return this.engine;
    }

    setEngine(engine: string): void {
        this.engine = engine;
    }
}

// Class with readonly properties
class User {
    readonly id: number;
    readonly createdAt: Date;
    private readonly hashedPassword: string;
    public username: string;

    constructor(id: number, username: string, password: string) {
        this.id = id;
        this.username = username;
        this.hashedPassword = this.hashPassword(password);
        this.createdAt = new Date();
    }

    private hashPassword(password: string): string {
        // Simulate password hashing
        return `hashed_${password}`;
    }

    verifyPassword(password: string): boolean {
        return this.hashedPassword === this.hashPassword(password);
    }
}

// Class with various access modifiers
class BankAccount {
    private balance: number;
    protected accountNumber: string;
    public readonly accountType: string;
    private readonly interestRate: number;

    constructor(
        accountNumber: string,
        accountType: string,
        initialBalance: number = 0,
        interestRate: number = 0.01
    ) {
        this.accountNumber = accountNumber;
        this.accountType = accountType;
        this.balance = initialBalance;
        this.interestRate = interestRate;
    }

    public deposit(amount: number): void {
        if (amount > 0) {
            this.balance += amount;
        }
    }

    public withdraw(amount: number): boolean {
        if (amount > 0 && this.balance >= amount) {
            this.balance -= amount;
            return true;
        }
        return false;
    }

    public getBalance(): number {
        return this.balance;
    }

    protected applyInterest(): void {
        this.balance += this.balance * this.interestRate;
    }

    private validateTransaction(amount: number): boolean {
        return amount > 0 && !isNaN(amount);
    }
}

class SavingsAccount extends BankAccount {
    private withdrawalCount: number = 0;
    private readonly maxWithdrawals: number = 6;

    constructor(accountNumber: string, initialBalance: number = 0) {
        super(accountNumber, 'SAVINGS', initialBalance, 0.02);
    }

    override withdraw(amount: number): boolean {
        if (this.withdrawalCount >= this.maxWithdrawals) {
            console.log('Monthly withdrawal limit reached');
            return false;
        }
        const success = super.withdraw(amount);
        if (success) {
            this.withdrawalCount++;
        }
        return success;
    }

    monthlyUpdate(): void {
        this.applyInterest();
        this.withdrawalCount = 0;
    }

    getWithdrawalCount(): number {
        return this.withdrawalCount;
    }
}

// Abstract class with static members
abstract class MathHelper {
    static readonly PI = Math.PI;
    static readonly E = Math.E;

    abstract calculate(x: number): number;

    static square(x: number): number {
        return x * x;
    }

    static cube(x: number): number {
        return x * x * x;
    }
}

class PowerCalculator extends MathHelper {
    constructor(private readonly exponent: number) {
        super();
    }

    override calculate(x: number): number {
        return Math.pow(x, this.exponent);
    }

    getExponent(): number {
        return this.exponent;
    }
}

// Class with protected constructor (singleton pattern)
class DatabaseConnection {
    private static instance: DatabaseConnection;
    private connected: boolean = false;
    private readonly connectionString: string;

    protected constructor(connectionString: string) {
        this.connectionString = connectionString;
    }

    static getInstance(connectionString: string): DatabaseConnection {
        if (!DatabaseConnection.instance) {
            DatabaseConnection.instance = new DatabaseConnection(connectionString);
        }
        return DatabaseConnection.instance;
    }

    connect(): void {
        this.connected = true;
        console.log(`Connected to ${this.connectionString}`);
    }

    disconnect(): void {
        this.connected = false;
    }

    isConnected(): boolean {
        return this.connected;
    }
}

export {
    Shape,
    Circle,
    Rectangle,
    Vehicle,
    Car,
    User,
    BankAccount,
    SavingsAccount,
    MathHelper,
    PowerCalculator,
    DatabaseConnection
};
