/**
 * Complex Modern Patterns Example
 *
 * Comprehensive example combining all modern JavaScript patterns.
 * Demonstrates realistic modern JavaScript code with high modernization score.
 *
 * Expected Metrics:
 * - arrow_function_usage: 8+
 * - const_let_ratio: 95%+ (minimal/no var usage)
 * - async_await_usage: 6+ (async functions + await expressions)
 * - destructuring_usage: 6+
 * - optional_chaining: 4+
 * - spread_operator: 5+
 * - modernization_score: 75-85 (high)
 *
 * Patterns included:
 * - All modern syntax features
 * - Realistic API client implementation
 * - Modern state management patterns
 * - Error handling with async/await
 * - Immutable data transformations
 */

// Modern API client with all patterns combined
class UserApiClient {
    constructor(baseUrl, { timeout = 5000, headers = {} } = {}) {
        this.baseUrl = baseUrl;
        this.config = {
            timeout,
            headers: {
                "Content-Type": "application/json",
                ...headers
            }
        };
    }

    // Async method with destructuring, optional chaining, and spread
    async fetchUser(userId) {
        const url = `${this.baseUrl}/users/${userId}`;

        try {
            const response = await fetch(url, {
                ...this.config,
                method: "GET"
            });

            if (!response?.ok) {
                throw new Error(`HTTP error! status: ${response?.status ?? 'unknown'}`);
            }

            const data = await response.json();

            return {
                id: data?.id,
                name: data?.name ?? "Unknown",
                email: data?.email,
                profile: {
                    ...data?.profile,
                    avatar: data?.profile?.avatar ?? "/default-avatar.png"
                }
            };
        } catch (error) {
            console.error(`Failed to fetch user ${userId}:`, error?.message ?? 'Unknown error');
            return null;
        }
    }

    // Arrow function with async, destructuring, and spread operator
    updateUser = async (userId, updates) => {
        const url = `${this.baseUrl}/users/${userId}`;
        const { name, email, profile = {} } = updates;

        const response = await fetch(url, {
            ...this.config,
            method: "PATCH",
            body: JSON.stringify({
                name,
                email,
                profile: {
                    ...profile,
                    updatedAt: new Date().toISOString()
                }
            })
        });

        return await response?.json();
    };

    // Async method with array destructuring and Promise.all
    async fetchMultipleUsers(userIds) {
        const [firstId, secondId, ...restIds] = userIds;

        const promises = userIds.map(id => this.fetchUser(id));
        const users = await Promise.all(promises);

        return users.filter(user => user !== null);
    }
}

// Modern state management with immutability
const createStore = (initialState = {}) => {
    let state = { ...initialState };
    const listeners = [];

    // Arrow functions for state management
    const getState = () => ({ ...state });

    const setState = (updates) => {
        const previousState = { ...state };
        state = {
            ...state,
            ...updates,
            lastUpdated: new Date().toISOString()
        };

        listeners.forEach(listener => listener(state, previousState));
    };

    const subscribe = (listener) => {
        listeners.push(listener);
        return () => {
            const index = listeners.indexOf(listener);
            if (index > -1) {
                listeners.splice(index, 1);
            }
        };
    };

    return { getState, setState, subscribe };
};

// Modern data transformation pipeline
const processUserData = (rawUsers) => {
    // Const, arrow functions, destructuring, spread, optional chaining
    const transformUser = ({ id, firstName, lastName, email, ...metadata }) => ({
        id,
        fullName: `${firstName ?? ''} ${lastName ?? ''}`.trim(),
        email: email?.toLowerCase(),
        metadata: {
            ...metadata,
            processed: true,
            processedAt: new Date().toISOString()
        }
    });

    const activeUsers = rawUsers
        .filter(user => user?.status === "active")
        .map(transformUser)
        .sort((a, b) => a?.fullName?.localeCompare(b?.fullName ?? '') ?? 0);

    return activeUsers;
};

// Async utility with retry logic - demonstrates multiple modern patterns
const withRetry = async (operation, { maxRetries = 3, delay = 1000, backoff = 2 } = {}) => {
    let lastError;

    for (let attempt = 0; attempt < maxRetries; attempt++) {
        try {
            const result = await operation();
            return result;
        } catch (error) {
            lastError = error;

            if (attempt < maxRetries - 1) {
                const waitTime = delay * Math.pow(backoff, attempt);
                await new Promise(resolve => setTimeout(resolve, waitTime));
            }
        }
    }

    throw lastError;
};

// Modern event handling with optional callbacks
const createEventEmitter = () => {
    const events = new Map();

    const on = (eventName, callback) => {
        const handlers = events.get(eventName) ?? [];
        events.set(eventName, [...handlers, callback]);
    };

    const emit = async (eventName, ...args) => {
        const handlers = events.get(eventName) ?? [];

        for (const handler of handlers) {
            await handler?.(...args);
        }
    };

    const off = (eventName, callback) => {
        const handlers = events.get(eventName) ?? [];
        const filtered = handlers.filter(h => h !== callback);

        if (filtered.length > 0) {
            events.set(eventName, filtered);
        } else {
            events.delete(eventName);
        }
    };

    return { on, emit, off };
};

// Practical usage example
const initializeApp = async () => {
    const apiClient = new UserApiClient("https://api.example.com", {
        timeout: 10000,
        headers: { "Authorization": "Bearer token123" }
    });

    const store = createStore({
        users: [],
        loading: false,
        error: null
    });

    const emitter = createEventEmitter();

    // Subscribe to state changes
    const unsubscribe = store.subscribe((newState, prevState) => {
        if (newState?.users?.length !== prevState?.users?.length) {
            emitter.emit("usersChanged", newState.users);
        }
    });

    // Fetch and process users with error handling
    try {
        store.setState({ loading: true });

        const userIds = [1, 2, 3, 4, 5];
        const users = await withRetry(
            () => apiClient.fetchMultipleUsers(userIds),
            { maxRetries: 3, delay: 1000 }
        );

        const processedUsers = processUserData(users);

        store.setState({
            users: processedUsers,
            loading: false,
            error: null
        });
    } catch (error) {
        store.setState({
            loading: false,
            error: error?.message ?? "Unknown error occurred"
        });
    }

    return { apiClient, store, emitter, unsubscribe };
};

module.exports = {
    UserApiClient,
    createStore,
    processUserData,
    withRetry,
    createEventEmitter,
    initializeApp
};
