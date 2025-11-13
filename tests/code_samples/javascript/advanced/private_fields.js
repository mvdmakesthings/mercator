/**
 * JavaScript Private Fields Sample
 * Tests private fields and methods using # syntax (ES2022+)
 */

// Class with private fields
class Counter {
    #count = 0;
    #maxCount;

    constructor(maxCount = 100) {
        this.#maxCount = maxCount;
    }

    increment() {
        if (this.#count < this.#maxCount) {
            this.#count++;
            return true;
        }
        return false;
    }

    decrement() {
        if (this.#count > 0) {
            this.#count--;
            return true;
        }
        return false;
    }

    getCount() {
        return this.#count;
    }

    reset() {
        this.#count = 0;
    }
}

// Class with private methods
class BankAccount {
    #balance = 0;
    #accountNumber;
    #transactionHistory = [];

    constructor(accountNumber, initialBalance = 0) {
        this.#accountNumber = accountNumber;
        this.#balance = initialBalance;
    }

    deposit(amount) {
        if (this.#validateAmount(amount)) {
            this.#balance += amount;
            this.#recordTransaction('deposit', amount);
            return true;
        }
        return false;
    }

    withdraw(amount) {
        if (this.#validateAmount(amount) && this.#hasSufficientFunds(amount)) {
            this.#balance -= amount;
            this.#recordTransaction('withdrawal', amount);
            return true;
        }
        return false;
    }

    getBalance() {
        return this.#balance;
    }

    getTransactionHistory() {
        return [...this.#transactionHistory];
    }

    #validateAmount(amount) {
        return typeof amount === 'number' && amount > 0 && !isNaN(amount);
    }

    #hasSufficientFunds(amount) {
        return this.#balance >= amount;
    }

    #recordTransaction(type, amount) {
        this.#transactionHistory.push({
            type,
            amount,
            timestamp: new Date(),
            balanceAfter: this.#balance
        });
    }
}

// Mix of public and private fields/methods
class User {
    #password;
    #loginAttempts = 0;
    #locked = false;
    name;
    email;
    createdAt;

    static #maxLoginAttempts = 5;
    static #lockoutDuration = 300000; // 5 minutes

    constructor(name, email, password) {
        this.name = name;
        this.email = email;
        this.#password = this.#hashPassword(password);
        this.createdAt = new Date();
    }

    login(password) {
        if (this.#locked) {
            return { success: false, reason: 'Account locked' };
        }

        if (this.#verifyPassword(password)) {
            this.#loginAttempts = 0;
            return { success: true };
        }

        this.#loginAttempts++;
        if (this.#loginAttempts >= User.#maxLoginAttempts) {
            this.#lockAccount();
            return { success: false, reason: 'Account locked due to too many failed attempts' };
        }

        return { success: false, reason: 'Invalid password' };
    }

    changePassword(oldPassword, newPassword) {
        if (this.#verifyPassword(oldPassword)) {
            this.#password = this.#hashPassword(newPassword);
            return true;
        }
        return false;
    }

    isLocked() {
        return this.#locked;
    }

    #hashPassword(password) {
        // Simulate password hashing
        return `hashed_${password}`;
    }

    #verifyPassword(password) {
        return this.#password === this.#hashPassword(password);
    }

    #lockAccount() {
        this.#locked = true;
        setTimeout(() => {
            this.#unlockAccount();
        }, User.#lockoutDuration);
    }

    #unlockAccount() {
        this.#locked = false;
        this.#loginAttempts = 0;
    }
}

// Private static fields and methods
class IdGenerator {
    static #currentId = 0;
    static #prefix = 'ID';

    static generateId() {
        return this.#formatId(this.#getNextId());
    }

    static #getNextId() {
        return ++this.#currentId;
    }

    static #formatId(id) {
        return `${this.#prefix}_${id.toString().padStart(6, '0')}`;
    }

    static reset() {
        this.#currentId = 0;
    }

    static setPrefix(prefix) {
        this.#prefix = prefix;
    }
}

// Private fields with inheritance
class Vehicle {
    #engineStatus = 'off';
    brand;
    model;

    constructor(brand, model) {
        this.brand = brand;
        this.model = model;
    }

    start() {
        if (this.#engineStatus === 'off') {
            this.#engineStatus = 'on';
            console.log(`${this.brand} ${this.model} started`);
            return true;
        }
        return false;
    }

    stop() {
        if (this.#engineStatus === 'on') {
            this.#engineStatus = 'off';
            console.log(`${this.brand} ${this.model} stopped`);
            return true;
        }
        return false;
    }

    isRunning() {
        return this.#engineStatus === 'on';
    }
}

class Car extends Vehicle {
    #mileage = 0;
    #fuelLevel = 100;

    constructor(brand, model) {
        super(brand, model);
    }

    drive(distance) {
        if (!this.isRunning()) {
            return false;
        }

        const fuelNeeded = distance * 0.1;
        if (this.#fuelLevel >= fuelNeeded) {
            this.#mileage += distance;
            this.#fuelLevel -= fuelNeeded;
            return true;
        }
        return false;
    }

    refuel(amount) {
        this.#fuelLevel = Math.min(this.#fuelLevel + amount, 100);
    }

    getMileage() {
        return this.#mileage;
    }

    getFuelLevel() {
        return this.#fuelLevel;
    }
}

// Private accessors (getters/setters)
class Temperature {
    #celsius = 0;

    get celsius() {
        return this.#celsius;
    }

    set celsius(value) {
        if (this.#isValidTemperature(value)) {
            this.#celsius = value;
        }
    }

    get fahrenheit() {
        return this.#celsiusToFahrenheit(this.#celsius);
    }

    set fahrenheit(value) {
        if (this.#isValidTemperature(value)) {
            this.#celsius = this.#fahrenheitToCelsius(value);
        }
    }

    #isValidTemperature(value) {
        return typeof value === 'number' && !isNaN(value);
    }

    #celsiusToFahrenheit(celsius) {
        return (celsius * 9/5) + 32;
    }

    #fahrenheitToCelsius(fahrenheit) {
        return (fahrenheit - 32) * 5/9;
    }
}

module.exports = {
    Counter,
    BankAccount,
    User,
    IdGenerator,
    Vehicle,
    Car,
    Temperature
};
