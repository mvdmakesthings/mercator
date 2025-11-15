/**
 * Async Test with Sleep/Delay Example - JavaScript
 * This file demonstrates test smell: using setTimeout/delays in tests.
 * These make tests slow and potentially flaky.
 */

class AsyncDataService {
  constructor() {
    this.data = [];
    this.processing = false;
  }

  startProcessing() {
    this.processing = true;
  }

  stopProcessing() {
    this.processing = false;
  }

  async fetchData(url) {
    // Simulates API call
    return new Promise((resolve) => {
      setTimeout(() => {
        resolve({ url, data: 'mock data' });
      }, 100);
    });
  }

  getStatus() {
    return this.processing ? 'processing' : 'idle';
  }
}

describe('AsyncDataService', () => {
  let service;

  beforeEach(() => {
    service = new AsyncDataService();
  });

  // GOOD: Properly handles async with async/await
  test('should fetch data asynchronously', async () => {
    const result = await service.fetchData('https://api.example.com');

    expect(result).toBeDefined();
    expect(result.url).toBe('https://api.example.com');
  });

  // SMELL: Uses setTimeout to delay test execution
  test('should update status after delay', (done) => {
    service.startProcessing();

    // SMELL: Arbitrary delay makes test slow
    setTimeout(() => {
      const status = service.getStatus();
      expect(status).toBe('processing');
      done();
    }, 1000);
  });

  // SMELL: Multiple setTimeout calls in sequence
  test('should process data in stages with delays', (done) => {
    service.startProcessing();

    // SMELL: First delay
    setTimeout(() => {
      expect(service.processing).toBe(true);

      // SMELL: Nested delay
      setTimeout(() => {
        service.stopProcessing();

        // SMELL: Another nested delay
        setTimeout(() => {
          expect(service.processing).toBe(false);
          done();
        }, 500);
      }, 500);
    }, 500);
  });

  // SMELL: Polling with setTimeout
  test('should poll for status change', (done) => {
    service.startProcessing();
    let attempts = 0;

    // SMELL: Polling pattern with setTimeout
    const checkStatus = () => {
      attempts++;
      if (service.getStatus() === 'idle' || attempts >= 5) {
        expect(attempts).toBeLessThanOrEqual(5);
        done();
      } else {
        setTimeout(checkStatus, 200);
      }
    };

    setTimeout(checkStatus, 200);
  });

  // SMELL: Arbitrary delay before assertion
  test('should be ready after initialization delay', (done) => {
    // SMELL: Unnecessary delay
    setTimeout(() => {
      expect(service.data).toEqual([]);
      expect(service.processing).toBe(false);
      done();
    }, 300);
  });

  // SMELL: Using Promise with setTimeout instead of proper async
  test('should handle delayed operation', () => {
    return new Promise((resolve) => {
      service.startProcessing();

      // SMELL: setTimeout in Promise
      setTimeout(() => {
        expect(service.getStatus()).toBe('processing');
        resolve();
      }, 800);
    });
  });
});

describe('Timing-based tests', () => {
  // SMELL: Testing timing behavior with setTimeout
  test('should measure elapsed time', (done) => {
    const startTime = Date.now();

    // SMELL: Using delay to test timing
    setTimeout(() => {
      const elapsed = Date.now() - startTime;
      expect(elapsed).toBeGreaterThanOrEqual(500);
      done();
    }, 500);
  });

  // SMELL: Conditional logic with setTimeout
  test('should handle conditional async flow', (done) => {
    const condition = true;

    // SMELL: Conditional logic AND setTimeout
    if (condition) {
      setTimeout(() => {
        expect(true).toBe(true);
        done();
      }, 200);
    } else {
      done();
    }
  });

  // SMELL: Loop with delays
  test('should process items with delay between each', (done) => {
    const items = [1, 2, 3];
    let processed = 0;

    // SMELL: Loop with setTimeout
    items.forEach((item, index) => {
      setTimeout(() => {
        processed++;
        if (processed === items.length) {
          expect(processed).toBe(3);
          done();
        }
      }, 100 * (index + 1));
    });
  });
});
