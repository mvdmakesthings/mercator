/**
 * Command Injection Vulnerability Test Fixture (JavaScript).
 *
 * This file contains intentionally vulnerable code to test SAST detection.
 * DO NOT use these patterns in production code.
 *
 * OWASP: A03:2021-Injection
 * CWE-78: OS Command Injection
 */

const { exec, spawn } = require('child_process');


function vulnerableExec(userInput) {
    // VULNERABLE: exec() with user input allows command injection
    exec(`ls -la ${userInput}`, (error, stdout, stderr) => {
        if (error) {
            console.error(`Error: ${error.message}`);
            return;
        }
        console.log(stdout);
    });
}


function vulnerableSpawnShell(command) {
    // VULNERABLE: spawn with shell: true
    const child = spawn(command, { shell: true });

    child.stdout.on('data', (data) => {
        console.log(`Output: ${data}`);
    });
}


function vulnerableExecWithCallback(filename, callback) {
    // VULNERABLE: exec() with dynamic command
    exec(`cat ${filename}`, callback);
}


function safeSpawn(filename) {
    // SAFE: spawn with array of arguments, shell: false
    const child = spawn('cat', [filename], { shell: false });

    child.stdout.on('data', (data) => {
        console.log(`Output: ${data}`);
    });
}


function safeExecFile(filename) {
    // SAFE: Use execFile with array of arguments
    const { execFile } = require('child_process');

    execFile('cat', [filename], (error, stdout, stderr) => {
        if (error) {
            console.error(`Error: ${error.message}`);
            return;
        }
        console.log(stdout);
    });
}


module.exports = {
    vulnerableExec,
    vulnerableSpawnShell,
    vulnerableExecWithCallback,
    safeSpawn,
    safeExecFile
};
