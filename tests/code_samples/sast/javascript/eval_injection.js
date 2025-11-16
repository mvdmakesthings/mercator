/**
 * Code Injection Vulnerability Test Fixture (JavaScript).
 *
 * This file contains intentionally vulnerable code to test SAST detection.
 * DO NOT use these patterns in production code.
 *
 * OWASP: A03:2021-Injection
 * CWE-95: Improper Neutralization of Directives in Dynamically Evaluated Code
 */


function vulnerableEval(userCode) {
    // VULNERABLE: eval() executes arbitrary code
    const result = eval(userCode);
    return result;
}


function vulnerableFunction(userCode) {
    // VULNERABLE: Function constructor executes code
    const fn = new Function(userCode);
    return fn();
}


function vulnerableSetTimeout(userCode) {
    // VULNERABLE: setTimeout with string executes code
    setTimeout(userCode, 1000);
}


function vulnerableSetInterval(userCode) {
    // VULNERABLE: setInterval with string executes code
    setInterval(userCode, 1000);
}


function safeJsonParse(jsonString) {
    // SAFE: JSON.parse doesn't execute code
    const data = JSON.parse(jsonString);
    return data;
}


function safeFunction(callback) {
    // SAFE: Passing function reference, not string
    setTimeout(callback, 1000);
}


module.exports = {
    vulnerableEval,
    vulnerableFunction,
    vulnerableSetTimeout,
    vulnerableSetInterval,
    safeJsonParse,
    safeFunction
};
