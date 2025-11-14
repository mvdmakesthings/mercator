/**
 * Arrow Functions Test Fixture
 *
 * Tests detection of arrow function expressions vs traditional function declarations.
 *
 * Expected Metrics:
 * - arrow_function_usage: 4
 * - traditional_function_count: 2
 * - Total functions: 6
 *
 * Patterns to detect:
 * - Basic arrow functions
 * - Arrow functions with parameters
 * - Multi-line arrow functions with block bodies
 * - Async arrow functions
 * - Traditional function declarations (for comparison)
 */

// Basic arrow function - single expression
const greet = () => "Hello, World!";

// Arrow function with parameters
const add = (a, b) => a + b;

// Multi-line arrow function with block body
const calculateTotal = (items) => {
    const subtotal = items.reduce((sum, item) => sum + item.price, 0);
    const tax = subtotal * 0.08;
    return subtotal + tax;
};

// Async arrow function
const fetchUserData = async (userId) => {
    const response = await fetch(`/api/users/${userId}`);
    return response.json();
};

// Traditional function declaration (for comparison)
function processOrder(order) {
    console.log(`Processing order ${order.id}`);
    return order;
}

// Traditional function expression (for comparison)
const legacyHandler = function(event) {
    event.preventDefault();
    return false;
};

// Export for testing
module.exports = {
    greet,
    add,
    calculateTotal,
    fetchUserData,
    processOrder,
    legacyHandler
};
