/**
 * Destructuring Test Fixture
 *
 * Tests detection of object and array destructuring patterns.
 *
 * Expected Metrics:
 * - object_destructuring_count: 5
 * - array_destructuring_count: 4
 * - destructuring_usage: 9 (total)
 *
 * Patterns to detect:
 * - Object destructuring in variable declarations
 * - Object destructuring in function parameters
 * - Array destructuring
 * - Nested destructuring
 * - Destructuring with default values
 * - Rest parameters in destructuring
 */

// Object destructuring in variable declarations
const user = {
    id: 1,
    name: "John Doe",
    email: "john@example.com",
    role: "admin",
    settings: {
        theme: "dark",
        notifications: true
    }
};

const { id, name, email } = user;

// Object destructuring with renaming and defaults
const { role: userRole = "guest", permissions = [] } = user;

// Nested object destructuring
const { settings: { theme, notifications } } = user;

// Array destructuring
const colors = ["red", "green", "blue", "yellow"];
const [primary, secondary] = colors;

// Array destructuring with rest operator
const [first, ...rest] = colors;

// Array destructuring with skipping
const [, , third] = colors;

// Destructuring in function parameters
function createUserProfile({ name, email, avatar = "/default-avatar.png" }) {
    return {
        displayName: name,
        contactEmail: email,
        profileImage: avatar
    };
}

// Complex destructuring in function parameters
function processResponse({ data: { items = [], total = 0 }, status = 200 }) {
    return {
        itemCount: items.length,
        totalRecords: total,
        httpStatus: status
    };
}

// Array destructuring in function parameters
function calculateDistance([x1, y1], [x2, y2]) {
    const dx = x2 - x1;
    const dy = y2 - y1;
    return Math.sqrt(dx * dx + dy * dy);
}

// Destructuring in loops
const users = [
    { id: 1, name: "Alice", score: 95 },
    { id: 2, name: "Bob", score: 87 },
    { id: 3, name: "Charlie", score: 92 }
];

function getTopScorers(userList) {
    const topScorers = [];

    for (const { name, score } of userList) {
        if (score >= 90) {
            topScorers.push({ name, score });
        }
    }

    return topScorers;
}

// Destructuring with computed property names
function extractFields(obj, ...keys) {
    return keys.reduce((result, key) => {
        const { [key]: value } = obj;
        return { ...result, [key]: value };
    }, {});
}

module.exports = {
    createUserProfile,
    processResponse,
    calculateDistance,
    getTopScorers,
    extractFields
};
