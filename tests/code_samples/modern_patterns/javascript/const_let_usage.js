/**
 * Const/Let Usage Test Fixture
 *
 * Tests detection of modern variable declarations (const, let) vs legacy (var).
 *
 * Expected Metrics:
 * - const_declarations: 8
 * - let_declarations: 4
 * - var_declarations: 3 (legacy)
 * - Total declarations: 15
 * - const_let_ratio: 80% (12/15)
 *
 * Patterns to detect:
 * - const for immutable bindings
 * - let for mutable variables
 * - var for legacy code (should be avoided)
 */

// Const declarations - immutable bindings (8 total)
const API_URL = "https://api.example.com";
const MAX_RETRIES = 3;
const DEFAULT_TIMEOUT = 5000;

const processData = (data) => {
    const transformedData = data.map(item => item.value);
    const filteredData = transformedData.filter(value => value > 0);

    const result = {
        total: filteredData.length,
        sum: filteredData.reduce((acc, val) => acc + val, 0)
    };

    return result;
};

// Let declarations - mutable variables (4 total)
function calculateScore(attempts) {
    let score = 0;
    let multiplier = 1;

    for (let i = 0; i < attempts.length; i++) {
        score += attempts[i] * multiplier;
        multiplier *= 1.1;
    }

    return Math.floor(score);
}

// Var declarations - legacy (3 total, should trigger warnings)
var globalCounter = 0; // Legacy global
var legacyFlag = true;  // Legacy variable

function oldStyleFunction() {
    var localVar = "This should use let or const";
    return localVar;
}

// Modern code should use const/let exclusively
const modernExample = () => {
    const config = { timeout: 1000 };
    let retryCount = 0;

    while (retryCount < MAX_RETRIES) {
        // Modern code pattern
        retryCount++;
    }

    return retryCount;
};

module.exports = {
    API_URL,
    MAX_RETRIES,
    processData,
    calculateScore,
    modernExample
};
