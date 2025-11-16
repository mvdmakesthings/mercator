/**
 * Spread Operator Test Fixture
 *
 * Tests detection of spread syntax in various contexts.
 *
 * Expected Metrics:
 * - array_spread_count: 4
 * - object_spread_count: 3
 * - function_spread_count: 2 (rest parameters)
 * - spread_operator_usage: 9 (total)
 *
 * Patterns to detect:
 * - Array spread syntax
 * - Object spread syntax
 * - Spread in function calls
 * - Rest parameters in function declarations
 * - Spread for cloning and merging
 */

// Array spread - merging arrays
const primaryColors = ["red", "blue", "yellow"];
const secondaryColors = ["green", "orange", "purple"];
const allColors = [...primaryColors, ...secondaryColors];

// Array spread - cloning
const numbers = [1, 2, 3, 4, 5];
const numbersCopy = [...numbers];

// Array spread - adding elements
const fruits = ["apple", "banana"];
const moreFruits = ["orange", ...fruits, "grape"];

// Array spread - converting iterables
const uniqueNumbers = [...new Set([1, 2, 2, 3, 3, 4])];

// Object spread - merging objects
const defaultConfig = {
    timeout: 5000,
    retries: 3,
    debug: false
};

const userConfig = {
    timeout: 10000,
    debug: true
};

const finalConfig = { ...defaultConfig, ...userConfig };

// Object spread - cloning with modifications
function updateUser(user, updates) {
    return {
        ...user,
        ...updates,
        updatedAt: new Date().toISOString()
    };
}

// Object spread - conditional properties
function createRequestOptions(url, { method = "GET", headers = {}, body = null } = {}) {
    return {
        url,
        method,
        headers: {
            "Content-Type": "application/json",
            ...headers
        },
        ...(body && { body: JSON.stringify(body) })
    };
}

// Rest parameters in function - collecting arguments
function sum(...numbers) {
    return numbers.reduce((total, num) => total + num, 0);
}

// Rest parameters with other parameters
function createLogger(prefix, ...messages) {
    return messages.map(msg => `[${prefix}] ${msg}`);
}

// Spread in function calls
const coordinates = [10, 20, 30];
Math.max(...coordinates);

// Complex example: immutable state updates
const initialState = {
    users: [
        { id: 1, name: "Alice", active: true },
        { id: 2, name: "Bob", active: false }
    ],
    settings: {
        theme: "light",
        language: "en"
    }
};

function addUser(state, newUser) {
    return {
        ...state,
        users: [...state.users, newUser]
    };
}

function updateUserStatus(state, userId, active) {
    return {
        ...state,
        users: state.users.map(user =>
            user.id === userId
                ? { ...user, active }
                : user
        )
    };
}

function updateSettings(state, settingUpdates) {
    return {
        ...state,
        settings: {
            ...state.settings,
            ...settingUpdates
        }
    };
}

// Practical example: Redux-style reducer
function reducer(state = initialState, action) {
    switch (action.type) {
        case 'ADD_USER':
            return addUser(state, action.payload);

        case 'UPDATE_USER_STATUS':
            return updateUserStatus(state, action.payload.id, action.payload.active);

        case 'UPDATE_SETTINGS':
            return updateSettings(state, action.payload);

        default:
            return state;
    }
}

module.exports = {
    allColors,
    finalConfig,
    updateUser,
    createRequestOptions,
    sum,
    createLogger,
    addUser,
    updateUserStatus,
    updateSettings,
    reducer
};
