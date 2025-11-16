/**
 * Test fixture: JavaScript code using legacy string concatenation (0% modern).
 *
 * All string formatting uses + operator concatenation, which should be avoided
 * in favor of template literals.
 */

const name = "Alice";
const age = 30;
const price = 19.99;

// Simple concatenation
const message = "Hello " + name + ", you are " + age + " years old";

// Concatenation with expression
const result = "The total is $" + (price * 1.1).toFixed(2);

// Concatenation with function call
function calculate(x) {
    return x * 2;
}

const output = "Result: " + calculate(5);

// Multi-line concatenation
const description = "User: " + name + "\n" +
    "Age: " + age + "\n" +
    "Status: " + (age >= 18 ? 'Active' : 'Minor');

// Concatenation with method
const formatted = "Price: $" + price.toFixed(2);

// Concatenation in conditional
const status = age >= 18 ? "Adult: " + age : "Minor: " + age;
