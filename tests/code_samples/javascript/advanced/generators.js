/**
 * JavaScript Generators Sample
 * Tests generator functions, async generators, and yield expressions
 */

// Basic generator method in class
class Range {
    constructor(start, end, step = 1) {
        this.start = start;
        this.end = end;
        this.step = step;
    }

    *values() {
        for (let i = this.start; i <= this.end; i += this.step) {
            yield i;
        }
    }

    *reverse() {
        for (let i = this.end; i >= this.start; i -= this.step) {
            yield i;
        }
    }

    *[Symbol.iterator]() {
        yield* this.values();
    }
}

// Class with multiple generator methods
class DataStream {
    constructor(data) {
        this.data = data;
    }

    *chunks(size) {
        for (let i = 0; i < this.data.length; i += size) {
            yield this.data.slice(i, i + size);
        }
    }

    *filter(predicate) {
        for (const item of this.data) {
            if (predicate(item)) {
                yield item;
            }
        }
    }

    *map(mapper) {
        for (const item of this.data) {
            yield mapper(item);
        }
    }

    *take(count) {
        let taken = 0;
        for (const item of this.data) {
            if (taken >= count) break;
            yield item;
            taken++;
        }
    }

    *skip(count) {
        let skipped = 0;
        for (const item of this.data) {
            if (skipped < count) {
                skipped++;
                continue;
            }
            yield item;
        }
    }
}

// Async generator methods
class AsyncDataFetcher {
    constructor(urls) {
        this.urls = urls;
    }

    async *fetch() {
        for (const url of this.urls) {
            const data = await this.fetchData(url);
            yield data;
        }
    }

    async *fetchWithRetry(maxRetries = 3) {
        for (const url of this.urls) {
            let retries = 0;
            while (retries < maxRetries) {
                try {
                    const data = await this.fetchData(url);
                    yield data;
                    break;
                } catch (error) {
                    retries++;
                    if (retries === maxRetries) {
                        yield { error: error.message, url };
                    }
                }
            }
        }
    }

    async fetchData(url) {
        // Simulate async data fetching
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ url, data: `Data from ${url}` });
            }, 100);
        });
    }
}

// Generator with yield*
class Tree {
    constructor(value, children = []) {
        this.value = value;
        this.children = children;
    }

    *preOrder() {
        yield this.value;
        for (const child of this.children) {
            yield* child.preOrder();
        }
    }

    *postOrder() {
        for (const child of this.children) {
            yield* child.postOrder();
        }
        yield this.value;
    }

    *breadthFirst() {
        const queue = [this];
        while (queue.length > 0) {
            const node = queue.shift();
            yield node.value;
            queue.push(...node.children);
        }
    }
}

// Generator with two-way communication
class InteractiveSequence {
    *fibonacci() {
        let a = 0, b = 1;
        while (true) {
            const reset = yield a;
            if (reset) {
                a = 0;
                b = 1;
            } else {
                [a, b] = [b, a + b];
            }
        }
    }

    *accumulator(initial = 0) {
        let sum = initial;
        while (true) {
            const value = yield sum;
            if (value !== undefined) {
                sum += value;
            }
        }
    }
}

// Async generator with cleanup
class ResourceManager {
    constructor() {
        this.resources = [];
    }

    async *manageResources() {
        try {
            for (let i = 0; i < 5; i++) {
                const resource = await this.acquireResource(i);
                this.resources.push(resource);
                yield resource;
            }
        } finally {
            await this.cleanup();
        }
    }

    async acquireResource(id) {
        return new Promise((resolve) => {
            setTimeout(() => {
                resolve({ id, status: 'acquired' });
            }, 50);
        });
    }

    async cleanup() {
        console.log('Cleaning up resources...');
        for (const resource of this.resources) {
            await this.releaseResource(resource);
        }
        this.resources = [];
    }

    async releaseResource(resource) {
        return new Promise((resolve) => {
            setTimeout(() => {
                resource.status = 'released';
                resolve();
            }, 10);
        });
    }
}

// Generator for pagination
class Paginator {
    constructor(items, pageSize = 10) {
        this.items = items;
        this.pageSize = pageSize;
    }

    *pages() {
        for (let i = 0; i < this.items.length; i += this.pageSize) {
            yield {
                items: this.items.slice(i, i + this.pageSize),
                pageNumber: Math.floor(i / this.pageSize) + 1,
                hasNext: i + this.pageSize < this.items.length,
                hasPrev: i > 0
            };
        }
    }

    *itemsWithIndex() {
        for (let i = 0; i < this.items.length; i++) {
            yield { index: i, item: this.items[i] };
        }
    }
}

// Infinite generator with early termination
class InfiniteSequence {
    *naturals(start = 0) {
        let n = start;
        while (true) {
            yield n++;
        }
    }

    *primes() {
        yield 2;
        const primes = [2];
        let candidate = 3;
        while (true) {
            let isPrime = true;
            for (const prime of primes) {
                if (prime * prime > candidate) break;
                if (candidate % prime === 0) {
                    isPrime = false;
                    break;
                }
            }
            if (isPrime) {
                primes.push(candidate);
                yield candidate;
            }
            candidate += 2;
        }
    }

    *takeWhile(generator, predicate) {
        for (const value of generator) {
            if (!predicate(value)) break;
            yield value;
        }
    }
}

// Generator composition
class Pipeline {
    constructor(source) {
        this.source = source;
    }

    *filter(predicate) {
        for (const item of this.source) {
            if (predicate(item)) {
                yield item;
            }
        }
    }

    *map(mapper) {
        for (const item of this.source) {
            yield mapper(item);
        }
    }

    *flatMap(mapper) {
        for (const item of this.source) {
            yield* mapper(item);
        }
    }

    toArray() {
        return Array.from(this.source);
    }
}

module.exports = {
    Range,
    DataStream,
    AsyncDataFetcher,
    Tree,
    InteractiveSequence,
    ResourceManager,
    Paginator,
    InfiniteSequence,
    Pipeline
};
