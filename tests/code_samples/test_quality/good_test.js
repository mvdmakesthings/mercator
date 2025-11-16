/**
 * Good Test Example - JavaScript (Jest)
 * This file demonstrates well-written Jest tests with clear naming,
 * appropriate number of assertions, and good test structure.
 */

class Calculator {
  /**
   * Add two numbers
   * @param {number} a - First number
   * @param {number} b - Second number
   * @returns {number} Sum of a and b
   */
  add(a, b) {
    return a + b;
  }

  /**
   * Divide two numbers
   * @param {number} a - Dividend
   * @param {number} b - Divisor
   * @returns {number} Result of division
   * @throws {Error} If divisor is zero
   */
  divide(a, b) {
    if (b === 0) {
      throw new Error('Cannot divide by zero');
    }
    return a / b;
  }

  /**
   * Multiply array of numbers
   * @param {number[]} numbers - Array of numbers
   * @returns {number} Product of all numbers
   */
  multiply(numbers) {
    return numbers.reduce((acc, num) => acc * num, 1);
  }
}

describe('Calculator', () => {
  let calculator;

  beforeEach(() => {
    calculator = new Calculator();
  });

  describe('add', () => {
    test('should add two positive numbers correctly', () => {
      const result = calculator.add(5, 3);
      expect(result).toBe(8);
    });

    test('should add negative numbers correctly', () => {
      const result = calculator.add(-5, -3);
      expect(result).toBe(-8);
    });

    test('should handle zero correctly', () => {
      const result = calculator.add(5, 0);
      expect(result).toBe(5);
    });
  });

  describe('divide', () => {
    test('should divide two numbers correctly', () => {
      const result = calculator.divide(10, 2);
      expect(result).toBe(5);
    });

    test('should throw error when dividing by zero', () => {
      expect(() => {
        calculator.divide(10, 0);
      }).toThrow('Cannot divide by zero');
    });

    test('should handle negative divisor', () => {
      const result = calculator.divide(10, -2);
      expect(result).toBe(-5);
    });
  });

  describe('multiply', () => {
    test('should multiply array of positive numbers', () => {
      const result = calculator.multiply([2, 3, 4]);
      expect(result).toBe(24);
    });

    test('should return 1 for empty array', () => {
      const result = calculator.multiply([]);
      expect(result).toBe(1);
    });

    test('should handle array with zero', () => {
      const result = calculator.multiply([5, 0, 10]);
      expect(result).toBe(0);
    });
  });
});

describe('Array operations', () => {
  test('should filter array correctly', () => {
    const numbers = [1, 2, 3, 4, 5];
    const evens = numbers.filter(n => n % 2 === 0);

    expect(evens).toEqual([2, 4]);
    expect(evens.length).toBe(2);
  });

  test('should map array values', () => {
    const numbers = [1, 2, 3];
    const doubled = numbers.map(n => n * 2);

    expect(doubled).toEqual([2, 4, 6]);
  });
});
