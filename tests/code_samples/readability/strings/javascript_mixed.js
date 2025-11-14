/**
 * Test fixture: JavaScript code using mixed string formatting (~50-60% modern).
 *
 * Mix of template literals and + concatenation to test percentage calculation.
 */

const name = "Alice";
const age = 30;
const price = 19.99;

// Modern template literal (1/10)
const message1 = `Hello ${name}`;

// Legacy concatenation (2/10)
const message2 = "You are " + age + " years old";

// Modern template literal (3/10)
const message3 = `Price: $${price}`;

// Legacy concatenation (4/10)
const message4 = "User: " + name + ", Age: " + age;

// Modern template literal (5/10)
const message5 = `Total: $${(price * 1.1).toFixed(2)}`;

// Legacy concatenation (6/10)
const message6 = "Name: " + name;

// Modern template literal (7/10)
const message7 = `The total is $${price.toFixed(2)}`;

// Legacy concatenation (8/10)
const message8 = "Status: " + (age >= 18 ? 'Active' : 'Minor');

// Modern template literal (9/10)
const message9 = `Result: ${calculate(5)}`;

// Legacy concatenation (10/10)
const message10 = "Final: " + name + " - " + age;

function calculate(x) {
    return x * 2;
}

// Expected: 5 template literals out of 10 total = 50%
