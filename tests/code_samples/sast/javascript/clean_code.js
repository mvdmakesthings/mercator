/**
 * Clean JavaScript Code (No Security Vulnerabilities).
 *
 * This file contains secure code patterns for testing SAST tools.
 * SAST scanners should find zero vulnerabilities in this file.
 */

const crypto = require('crypto');
const fs = require('fs').promises;
const { execFile } = require('child_process');
const { promisify } = require('util');

const execFileAsync = promisify(execFile);


/**
 * Secure JSON parsing.
 */
function safeJsonParse(jsonString) {
    try {
        const data = JSON.parse(jsonString);
        return data;
    } catch (error) {
        throw new Error(`Invalid JSON: ${error.message}`);
    }
}


/**
 * Secure file reading.
 */
async function safeFileRead(filename) {
    // Validate filename to prevent path traversal
    const path = require('path');
    const normalized = path.normalize(filename);

    if (normalized.includes('..')) {
        throw new Error('Invalid file path');
    }

    const data = await fs.readFile(normalized, 'utf8');
    return data;
}


/**
 * Secure command execution.
 */
async function safeCommandExecution(filename) {
    // Use execFile with array of arguments
    const { stdout, stderr } = await execFileAsync('cat', [filename]);
    return stdout;
}


/**
 * Secure random token generation.
 */
function safeRandomToken() {
    // Use crypto.randomBytes for cryptographic randomness
    const token = crypto.randomBytes(32).toString('hex');
    return token;
}


/**
 * Secure password hashing.
 */
async function safePasswordHash(password) {
    const bcrypt = require('bcrypt');
    const saltRounds = 12;

    const hash = await bcrypt.hash(password, saltRounds);
    return hash;
}


/**
 * Secure data hashing.
 */
function safeDataHash(data) {
    // Use SHA-256 for non-password hashing
    const hash = crypto.createHash('sha256')
        .update(data)
        .digest('hex');

    return hash;
}


/**
 * Secure buffer allocation.
 */
function safeBufferCreation(size) {
    // Use Buffer.alloc to initialize memory
    const buffer = Buffer.alloc(size);
    return buffer;
}


/**
 * Secure regex usage.
 */
function safeRegexMatch(input) {
    // Use literal regex
    const regex = /^[a-zA-Z0-9_]+$/;
    return regex.test(input);
}


/**
 * Secure input validation.
 */
function safeInputValidation(userInput) {
    // Validate all user input
    if (typeof userInput !== 'string') {
        return false;
    }

    if (userInput.length > 100) {
        return false;
    }

    // Allow only alphanumeric and underscore
    const regex = /^[a-zA-Z0-9_]+$/;
    return regex.test(userInput);
}


/**
 * Secure configuration loading.
 */
function safeConfig() {
    // Load from environment variables
    const config = {
        databaseUrl: process.env.DATABASE_URL,
        apiKey: process.env.API_KEY,
        secretKey: process.env.SECRET_KEY
    };

    return config;
}


module.exports = {
    safeJsonParse,
    safeFileRead,
    safeCommandExecution,
    safeRandomToken,
    safePasswordHash,
    safeDataHash,
    safeBufferCreation,
    safeRegexMatch,
    safeInputValidation,
    safeConfig
};
