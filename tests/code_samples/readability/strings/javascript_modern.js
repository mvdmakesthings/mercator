/**
 * Test fixture: JavaScript code using modern template literals (100% modern).
 *
 * All string formatting uses ES6+ template literals, which is the preferred approach.
 */

const name = "Alice";
const age = 30;
const price = 19.99;

// Simple template literal interpolation
const message = `Hello ${name}, you are ${age} years old`;

// Template literal with expression
const result = `The total is $${(price * 1.1).toFixed(2)}`;

// Template literal with function call
function calculate(x) {
    return x * 2;
}

const output = `Result: ${calculate(5)}`;

// Multi-line template literal
const description = `
User: ${name}
Age: ${age}
Status: ${age >= 18 ? 'Active' : 'Minor'}
`;

// Template literal with method
const formatted = `Price: $${price.toFixed(2)}`;

// Template literal in conditional
const status = age >= 18 ? `Adult` : `Minor`;
