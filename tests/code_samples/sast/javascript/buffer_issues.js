/**
 * Buffer Vulnerability Test Fixture (JavaScript).
 *
 * This file contains intentionally vulnerable code to test SAST detection.
 * DO NOT use these patterns in production code.
 *
 * OWASP: A05:2021-Security-Misconfiguration
 * CWE-119: Improper Restriction of Operations within Memory Buffer
 */


function vulnerableNewBuffer(size) {
    // VULNERABLE: new Buffer() is deprecated and unsafe
    const buf = new Buffer(size);
    return buf;
}


function vulnerableBufferAllocUnsafe(size) {
    // VULNERABLE: allocUnsafe() may contain sensitive data
    const buf = Buffer.allocUnsafe(size);
    return buf;
}


function vulnerableBufferNoAssert(value) {
    // VULNERABLE: noAssert parameter bypasses validation
    const buf = Buffer.alloc(4);
    buf.writeUInt32BE(value, 0, true);  // noAssert = true
    return buf;
}


function safeBufferAlloc(size) {
    // SAFE: Buffer.alloc() initializes memory to zero
    const buf = Buffer.alloc(size);
    return buf;
}


function safeBufferFrom(data) {
    // SAFE: Buffer.from() for creating buffers from data
    const buf = Buffer.from(data, 'utf8');
    return buf;
}


module.exports = {
    vulnerableNewBuffer,
    vulnerableBufferAllocUnsafe,
    vulnerableBufferNoAssert,
    safeBufferAlloc,
    safeBufferFrom
};
