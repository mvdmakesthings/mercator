/**
 * Optional Chaining and Nullish Coalescing Test Fixture
 *
 * Tests detection of modern safe navigation patterns.
 *
 * Expected Metrics:
 * - optional_chaining_count: 6 (?.  operator)
 * - nullish_coalescing_count: 3 (?? operator)
 * - safe_navigation_usage: 9 (total)
 *
 * Patterns to detect:
 * - Optional chaining for property access
 * - Optional chaining for method calls
 * - Optional chaining with array indexing
 * - Nullish coalescing operator
 * - Combined usage of ?. and ??
 */

// Optional chaining for property access
function getUserCity(user) {
    // Safely access nested properties that might not exist
    return user?.address?.city;
}

// Optional chaining with method calls
function getUserEmail(user) {
    // Safely call method that might not exist
    return user?.getEmail?.();
}

// Optional chaining with array indexing
function getFirstItemName(data) {
    // Safely access array elements
    return data?.items?.[0]?.name;
}

// Nullish coalescing for default values
function getDisplayName(user) {
    // Use ?? to provide default only for null/undefined (not for empty string or 0)
    const name = user?.name ?? "Anonymous";
    const age = user?.age ?? 0;
    return `${name} (${age})`;
}

// Combined optional chaining and nullish coalescing
function getConfigValue(config, key) {
    // Safely access config with fallback
    return config?.settings?.[key] ?? config?.defaults?.[key] ?? null;
}

// Optional chaining in complex expressions
function processUserData(data) {
    const user = data?.response?.user;
    const preferences = user?.preferences;

    return {
        theme: preferences?.theme ?? "light",
        language: preferences?.language ?? "en",
        notifications: preferences?.notifications?.enabled ?? true,
        emailFrequency: preferences?.notifications?.email?.frequency ?? "daily"
    };
}

// Optional chaining with function calls
function invokeCallback(options) {
    // Safely call optional callback functions
    options?.onSuccess?.();
    options?.onComplete?.({ status: "done" });
}

// Practical example: API response handling
async function fetchUserProfile(userId) {
    try {
        const response = await fetch(`/api/users/${userId}`);
        const data = await response.json();

        return {
            id: data?.user?.id ?? null,
            name: data?.user?.profile?.fullName ?? "Unknown",
            avatar: data?.user?.profile?.avatar?.url ?? "/default.png",
            isVerified: data?.user?.verification?.status === "verified",
            joinDate: data?.user?.metadata?.createdAt ?? new Date().toISOString()
        };
    } catch (error) {
        return null;
    }
}

// Optional chaining with dynamic property access
function getNestedValue(obj, path) {
    // Path is like "user.profile.settings.theme"
    const keys = path.split('.');
    let value = obj;

    for (const key of keys) {
        value = value?.[key];
        if (value === undefined || value === null) {
            break;
        }
    }

    return value ?? undefined;
}

module.exports = {
    getUserCity,
    getUserEmail,
    getFirstItemName,
    getDisplayName,
    getConfigValue,
    processUserData,
    invokeCallback,
    fetchUserProfile,
    getNestedValue
};
