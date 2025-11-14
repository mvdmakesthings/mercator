/**
 * Async/Await Test Fixture
 *
 * Tests detection of modern async/await patterns vs legacy Promise.then() chains.
 *
 * Expected Metrics:
 * - async_function_count: 5
 * - await_expression_count: 6
 * - async_await_usage: 11 (5 async + 6 await)
 * - promise_then_usage: 1 (legacy pattern)
 *
 * Patterns to detect:
 * - Async function declarations
 * - Async arrow functions
 * - Await expressions
 * - Legacy Promise.then() chains (for comparison)
 */

// Async function declaration with single await
async function fetchUser(userId) {
    const response = await fetch(`/api/users/${userId}`);
    return response.json();
}

// Async function with multiple await expressions
async function getUserWithPosts(userId) {
    const user = await fetchUser(userId);
    const posts = await fetch(`/api/users/${userId}/posts`);
    const postsData = await posts.json();

    return {
        ...user,
        posts: postsData
    };
}

// Async arrow function
const saveUserProfile = async (userId, profileData) => {
    const response = await fetch(`/api/users/${userId}/profile`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(profileData)
    });

    return await response.json();
};

// Async function with error handling
async function retryOperation(operation, maxRetries = 3) {
    let lastError;

    for (let i = 0; i < maxRetries; i++) {
        try {
            const result = await operation();
            return result;
        } catch (error) {
            lastError = error;
            await new Promise(resolve => setTimeout(resolve, 1000 * Math.pow(2, i)));
        }
    }

    throw lastError;
}

// Async IIFE (Immediately Invoked Function Expression)
(async () => {
    // This is an async arrow function
    const data = await fetchUser(1);
    console.log('User loaded:', data);
})();

// Legacy Promise.then() pattern (for comparison - should be flagged)
function fetchUserLegacy(userId) {
    return fetch(`/api/users/${userId}`)
        .then(response => response.json())
        .then(data => {
            console.log('Legacy pattern:', data);
            return data;
        });
}

// Modern parallel execution with Promise.all
async function fetchMultipleUsers(userIds) {
    const promises = userIds.map(id => fetchUser(id));
    const users = await Promise.all(promises);
    return users;
}

module.exports = {
    fetchUser,
    getUserWithPosts,
    saveUserProfile,
    retryOperation,
    fetchUserLegacy,
    fetchMultipleUsers
};
