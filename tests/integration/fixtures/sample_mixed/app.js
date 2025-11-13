/**
 * Sample JavaScript application for testing.
 */

class Calculator {
    constructor() {
        this.memory = 0;
    }

    add(a, b) {
        return a + b;
    }

    subtract(a, b) {
        return a - b;
    }

    multiply(a, b) {
        return a * b;
    }

    divide(a, b) {
        if (b === 0) {
            throw new Error('Cannot divide by zero');
        }
        return a / b;
    }

    store(value) {
        this.memory = value;
    }

    recall() {
        return this.memory;
    }
}

function calculateAverage(numbers) {
    if (!numbers || numbers.length === 0) {
        return 0;
    }
    const sum = numbers.reduce((acc, num) => acc + num, 0);
    return sum / numbers.length;
}

module.exports = { Calculator, calculateAverage };
