/**
 * Switch statement examples demonstrating cognitive complexity in JavaScript.
 *
 * SonarSource Rule: switch statements add +1 complexity at depth 0.
 * Each nested structure inside a case adds complexity with nesting penalty.
 */


/**
 * Simple switch statement with no nesting.
 *
 * Cognitive Complexity: 1
 * - switch: +1 (depth 0)
 * Total: 1
 */
function simpleSwitch(action) {
    switch (action) {              // +1 (depth 0)
        case 'START':
            start();
            break;
        case 'STOP':
            stop();
            break;
        case 'PAUSE':
            pause();
            break;
        default:
            console.log('Unknown action');
    }
}


/**
 * Switch with nested conditions.
 *
 * Cognitive Complexity: 5
 * - switch:        +1 (depth 0)
 * - if (isReady): +2 (1 + 1 nesting inside switch)
 * - if (isRunning): +2 (1 + 1 nesting inside switch)
 * Total: 1 + 2 + 2 = 5
 */
function handleAction(action) {
    switch (action) {              // +1 (depth 0)
        case 'START':
            if (isReady()) {       // +2 (1 + 1 nesting)
                start();
            }
            break;
        case 'STOP':
            stop();
            break;
        case 'PAUSE':
            if (isRunning()) {     // +2 (1 + 1 nesting)
                pause();
            }
            break;
        default:
            console.log('Unknown action');
    }
}


/**
 * Deeply nested switch with loops.
 *
 * Cognitive Complexity: 10
 * - switch:            +1 (depth 0)
 * - for (loop):        +2 (1 + 1 nesting inside switch)
 * - if (item.valid):   +3 (1 + 2 nesting)
 * - if (item.process): +4 (1 + 3 nesting)
 * Total: 1 + 2 + 3 + 4 = 10
 */
function processItems(action, items) {
    switch (action) {                  // +1 (depth 0)
        case 'PROCESS':
            for (let item of items) {  // +2 (1 + 1 nesting)
                if (item.valid) {      // +3 (1 + 2 nesting)
                    if (item.process()) {  // +4 (1 + 3 nesting)
                        console.log('Processed:', item);
                    }
                }
            }
            break;
        case 'VALIDATE':
            return validateAll(items);
        default:
            throw new Error('Unknown action');
    }
}


/**
 * Switch with complex conditions and multiple operators.
 *
 * Cognitive Complexity: 7
 * - switch:                +1 (depth 0)
 * - if (x && y):          +2 (1 + 1 nesting) + 1 (and) = 3
 * - if (a || b):          +2 (1 + 1 nesting) + 1 (or) = 3
 * Total: 1 + 3 + 3 = 7
 */
function handleEvent(eventType, x, y, a, b) {
    switch (eventType) {               // +1 (depth 0)
        case 'CLICK':
            if (x && y) {              // +2 (if) +1 (and)
                handleClick(x, y);
            }
            break;
        case 'HOVER':
            if (a || b) {              // +2 (if) +1 (or)
                handleHover(a, b);
            }
            break;
        default:
            break;
    }
}


/**
 * Nested switch statements.
 *
 * Cognitive Complexity: 4
 * - switch (action):       +1 (depth 0)
 * - switch (status):       +2 (1 + 1 nesting)
 * - if (hasError):         +3 (1 + 2 nesting)
 * Total: 1 + 2 + 3 = 6
 *
 * Wait, let me recalculate based on actual structure...
 */
function handleActionWithStatus(action, status) {
    switch (action) {                  // +1 (depth 0)
        case 'EXECUTE':
            switch (status) {          // +2 (1 + 1 nesting)
                case 'READY':
                    execute();
                    break;
                case 'ERROR':
                    if (hasError()) {  // +3 (1 + 2 nesting)
                        handleError();
                    }
                    break;
            }
            break;
        default:
            break;
    }
    // Total: 1 + 2 + 3 = 6
}


/**
 * Switch with try-catch inside cases.
 *
 * Cognitive Complexity: 5
 * - switch:                +1 (depth 0)
 * - try:                   +0 (try doesn't count)
 * - catch:                 +2 (1 + 1 nesting inside switch)
 * - if (retryable):        +3 (1 + 2 nesting)
 * Total: 1 + 2 + 3 = 6
 */
function handleWithErrorHandling(operation) {
    switch (operation) {               // +1 (depth 0)
        case 'RISKY_OP':
            try {                      // +0
                performRiskyOperation();
            } catch (error) {          // +2 (1 + 1 nesting)
                if (isRetryable(error)) {  // +3 (1 + 2 nesting)
                    retry();
                }
            }
            break;
        case 'SAFE_OP':
            performSafeOperation();
            break;
    }
}


/**
 * Switch with fall-through and shared logic.
 *
 * Cognitive Complexity: 3
 * - switch:            +1 (depth 0)
 * - if (verbose):      +2 (1 + 1 nesting)
 * Total: 1 + 2 = 3
 *
 * Note: Fall-through cases don't add additional complexity.
 */
function handleMultipleCases(mode) {
    switch (mode) {                    // +1 (depth 0)
        case 'DEBUG':
        case 'VERBOSE':
        case 'TRACE':
            if (verbose) {             // +2 (1 + 1 nesting)
                enableLogging();
            }
            break;
        case 'QUIET':
            disableLogging();
            break;
        default:
            useDefaultLogging();
    }
}


/**
 * Real-world example: state machine with complex logic.
 *
 * Cognitive Complexity: High (calculated based on actual structure)
 */
function stateMachine(state, event, data) {
    switch (state) {                           // +1 (depth 0)
        case 'IDLE':
            if (event === 'START') {           // +2 (1 + 1 nesting)
                if (data && data.valid) {      // +3 (1 + 2 nesting) +1 (and)
                    transition('RUNNING');
                    return 'RUNNING';
                } else {                       // +1 (else)
                    return 'ERROR';
                }
            }
            break;

        case 'RUNNING':
            switch (event) {                   // +2 (1 + 1 nesting)
                case 'PAUSE':
                    if (canPause()) {          // +3 (1 + 2 nesting)
                        transition('PAUSED');
                        return 'PAUSED';
                    }
                    break;
                case 'STOP':
                    cleanup();
                    transition('IDLE');
                    return 'IDLE';
                case 'ERROR':
                    handleError();
                    return 'ERROR';
            }
            break;

        case 'PAUSED':
            if (event === 'RESUME') {          // +2 (1 + 1 nesting)
                transition('RUNNING');
                return 'RUNNING';
            } else if (event === 'STOP') {     // +1 (elif)
                cleanup();
                transition('IDLE');
                return 'IDLE';
            }
            break;

        default:
            throw new Error('Invalid state: ' + state);
    }

    return state;
}
// Total: 1 + 2 + 3 + 1 + 1 + 2 + 3 + 2 + 1 = 16


// Helper functions
function isReady() { return true; }
function isRunning() { return true; }
function start() {}
function stop() {}
function pause() {}
function validateAll(items) { return true; }
function handleClick(x, y) {}
function handleHover(a, b) {}
function execute() {}
function hasError() { return false; }
function handleError() {}
function performRiskyOperation() {}
function isRetryable(error) { return false; }
function retry() {}
function performSafeOperation() {}
function enableLogging() {}
function disableLogging() {}
function useDefaultLogging() {}
function transition(state) {}
function canPause() { return true; }
function cleanup() {}
