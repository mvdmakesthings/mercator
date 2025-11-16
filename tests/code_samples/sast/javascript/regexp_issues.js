/**
 * Regular Expression Vulnerability Test Fixture (JavaScript).
 *
 * This file contains intentionally vulnerable code to test SAST detection.
 * DO NOT use these patterns in production code.
 *
 * OWASP: A03:2021-Injection
 * CWE-185: Incorrect Regular Expression
 */


function vulnerableRegExpFromInput(userPattern) {
    // VULNERABLE: RegExp with user-controlled pattern
    const regex = new RegExp(userPattern);
    return regex;
}


function vulnerableRegExpWithFlags(userPattern, flags) {
    // VULNERABLE: RegExp with user input
    const regex = new RegExp(userPattern, flags);
    return regex;
}


function vulnerableUnsafeRegExp() {
    // VULNERABLE: ReDoS (Regular Expression Denial of Service)
    // This regex has exponential time complexity
    const regex = /^(a+)+$/;
    const input = 'a'.repeat(50) + 'b';  // Will cause catastrophic backtracking

    return regex.test(input);
}


function vulnerableNonLiteralRequire(moduleName) {
    // VULNERABLE: require() with non-literal argument
    const module = require(moduleName);
    return module;
}


function safeRegExpLiteral() {
    // SAFE: Hardcoded regex literal
    const regex = /^[a-zA-Z0-9]+$/;
    return regex;
}


function safeRegExpWithValidation(userInput) {
    // SAFE: Validate and escape user input before using in regex
    // Only allow alphanumeric characters
    const escaped = userInput.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const regex = new RegExp(escaped);
    return regex;
}


module.exports = {
    vulnerableRegExpFromInput,
    vulnerableRegExpWithFlags,
    vulnerableUnsafeRegExp,
    vulnerableNonLiteralRequire,
    safeRegExpLiteral,
    safeRegExpWithValidation
};
