/**
 * Test Smells Example - TypeScript
 * This file demonstrates various test smells including conditional logic,
 * too many assertions, no assertions, and other anti-patterns.
 */

import { expect } from 'chai';

interface Product {
  id: number;
  name: string;
  price: number;
  inStock: boolean;
}

class ProductService {
  private products: Product[] = [];

  addProduct(name: string, price: number): Product {
    const product: Product = {
      id: this.products.length + 1,
      name,
      price,
      inStock: true
    };
    this.products.push(product);
    return product;
  }

  getProduct(id: number): Product | undefined {
    return this.products.find(p => p.id === id);
  }

  updatePrice(id: number, newPrice: number): boolean {
    const product = this.getProduct(id);
    if (product) {
      product.price = newPrice;
      return true;
    }
    return false;
  }

  getExpensiveProducts(threshold: number): Product[] {
    return this.products.filter(p => p.price > threshold);
  }

  getTotalValue(): number {
    return this.products.reduce((sum, p) => sum + p.price, 0);
  }
}

describe('ProductService - Test Smells', () => {
  let service: ProductService;

  beforeEach(() => {
    service = new ProductService();
  });

  // SMELL: No assertions - just creates an instance
  it('should create product service', () => {
    const productService = new ProductService();
  });

  // SMELL: No assertions - just calls method
  it('should add product', () => {
    service.addProduct('Widget', 29.99);
  });

  // SMELL: Too many assertions (12+)
  it('should validate product properties exhaustively', () => {
    const product = service.addProduct('Super Widget', 49.99);

    // SMELL: Testing everything about the product
    expect(product).to.not.be.undefined;
    expect(product).to.not.be.null;
    expect(product.id).to.be.a('number');
    expect(product.id).to.be.greaterThan(0);
    expect(product.name).to.be.a('string');
    expect(product.name).to.equal('Super Widget');
    expect(product.name.length).to.be.greaterThan(0);
    expect(product.price).to.be.a('number');
    expect(product.price).to.equal(49.99);
    expect(product.price).to.be.greaterThan(0);
    expect(product.inStock).to.be.a('boolean');
    expect(product.inStock).to.be.true;
    expect(Object.keys(product).length).to.equal(4);
  });

  // SMELL: Conditional logic in test
  it('should update price conditionally', () => {
    const product = service.addProduct('Gadget', 19.99);

    // SMELL: if/else in test
    if (product.id > 0) {
      const updated = service.updatePrice(product.id, 24.99);
      expect(updated).to.be.true;
    } else {
      throw new Error('Product should have valid ID');
    }
  });

  // SMELL: Loop in test for assertions
  it('should add multiple products with loop', () => {
    const productNames = ['Product A', 'Product B', 'Product C'];

    // SMELL: Loop makes unclear which assertion failed
    for (const name of productNames) {
      const product = service.addProduct(name, 10.00);
      expect(product.name).to.equal(name);
      expect(product.price).to.equal(10.00);
    }
  });

  // SMELL: Complex filtering logic in test
  it('should filter expensive products with custom logic', () => {
    service.addProduct('Cheap', 5.00);
    service.addProduct('Medium', 50.00);
    service.addProduct('Expensive', 150.00);

    // SMELL: Complex logic that should be tested separately
    const expensive = service.getExpensiveProducts(100);
    const validExpensive = expensive.filter(p => {
      return p.price > 100 && p.inStock === true;
    });

    expect(validExpensive.length).to.be.greaterThan(0);
  });

  // SMELL: Try/catch in test
  it('should handle errors with try/catch', () => {
    // SMELL: Exception handling in test
    try {
      const product = service.getProduct(999);
      expect(product).to.be.undefined;
    } catch (error) {
      // This might hide real bugs
      expect.fail('Should not throw error');
    }
  });

  // SMELL: Nested conditionals
  it('should validate product with nested conditions', () => {
    const product = service.addProduct('Test Product', 25.00);

    // SMELL: Nested if statements
    if (product) {
      if (product.id > 0) {
        if (product.price > 0) {
          expect(product.name).to.equal('Test Product');
        } else {
          throw new Error('Price should be positive');
        }
      } else {
        throw new Error('ID should be positive');
      }
    } else {
      throw new Error('Product should exist');
    }
  });
});

describe('Conditional and loop test smells', () => {
  let service: ProductService;

  beforeEach(() => {
    service = new ProductService();
  });

  // SMELL: While loop in test
  it('should process products with while loop', () => {
    let counter = 0;
    const products: Product[] = [];

    // SMELL: While loop makes test unpredictable
    while (counter < 5) {
      const product = service.addProduct(`Product ${counter}`, 10.00);
      products.push(product);
      counter++;
    }

    expect(products.length).to.equal(5);
  });

  // SMELL: Switch statement in test
  it('should categorize products with switch', () => {
    const product = service.addProduct('Widget', 75.00);
    let category: string;

    // SMELL: Switch statement adds complexity
    switch (true) {
      case product.price < 50:
        category = 'cheap';
        break;
      case product.price < 100:
        category = 'medium';
        break;
      default:
        category = 'expensive';
    }

    expect(category).to.be.a('string');
  });

  // SMELL: Array comprehension with complex logic
  it('should process products with complex comprehension', () => {
    service.addProduct('A', 10);
    service.addProduct('B', 50);
    service.addProduct('C', 100);

    // SMELL: Complex logic in test
    const processed = service.getExpensiveProducts(0)
      .filter(p => p.price > 20)
      .map(p => ({ ...p, discounted: p.price * 0.9 }))
      .filter(p => p.discounted > 40);

    expect(processed.length).to.be.greaterThan(0);
  });

  // SMELL: Ternary operator in assertion
  it('should check value with ternary', () => {
    const product = service.addProduct('Test', 30.00);

    // SMELL: Ternary in test logic
    const expectedValue = product.price > 25 ? 'expensive' : 'cheap';
    const actualValue = product.price > 25 ? 'expensive' : 'cheap';

    expect(actualValue).to.equal(expectedValue);
  });

  // SMELL: Multiple assertion types with conditionals
  it('should validate based on environment', () => {
    const product = service.addProduct('Env Product', 15.00);

    // SMELL: Environment-dependent test behavior
    const isTestEnv = process.env.NODE_ENV === 'test';

    if (isTestEnv) {
      expect(product.price).to.equal(15.00);
    } else {
      expect(product.price).to.be.greaterThan(0);
    }
  });

  // SMELL: For...of loop with complex logic
  it('should validate all products with complex loop', () => {
    const products = [
      service.addProduct('P1', 10),
      service.addProduct('P2', 20),
      service.addProduct('P3', 30)
    ];

    // SMELL: Complex iteration logic
    for (const product of products) {
      if (product.price > 15) {
        expect(product.inStock).to.be.true;
        expect(product.name).to.match(/P[1-3]/);
      }
    }
  });

  // SMELL: Too many assertions with loops (10+)
  it('should check every property of every product', () => {
    const products = [
      service.addProduct('A', 10),
      service.addProduct('B', 20),
      service.addProduct('C', 30)
    ];

    // SMELL: Excessive validation
    for (let i = 0; i < products.length; i++) {
      expect(products[i]).to.not.be.undefined;
      expect(products[i].id).to.equal(i + 1);
      expect(products[i].name).to.be.a('string');
      expect(products[i].price).to.be.a('number');
      expect(products[i].inStock).to.be.true;
    }
  });
});
