/**
 * No Assertions Test Example - JavaScript
 * This file demonstrates test smell: tests without any assertions.
 * These tests will execute but don't actually verify anything.
 */

class UserService {
  constructor() {
    this.users = [];
  }

  addUser(name, email) {
    this.users.push({ name, email, createdAt: new Date() });
  }

  getUser(email) {
    return this.users.find(user => user.email === email);
  }

  getAllUsers() {
    return this.users;
  }

  clearUsers() {
    this.users = [];
  }
}

describe('UserService - Tests without assertions', () => {
  let service;

  beforeEach(() => {
    service = new UserService();
  });

  // SMELL: No expectations - just creates an instance
  test('should create user service', () => {
    const userService = new UserService();
  });

  // SMELL: No expectations - just calls a method
  test('should add user', () => {
    service.addUser('John Doe', 'john@example.com');
  });

  // SMELL: No expectations - doesn't verify return value
  test('should get all users', () => {
    service.addUser('Jane Smith', 'jane@example.com');
    const users = service.getAllUsers();
  });

  // SMELL: No expectations - doesn't check if user was found
  test('should find user by email', () => {
    service.addUser('Bob Wilson', 'bob@example.com');
    const user = service.getUser('bob@example.com');
  });

  // SMELL: No expectations - just calls clear
  test('should clear users', () => {
    service.addUser('Alice Brown', 'alice@example.com');
    service.clearUsers();
  });

  // SMELL: No expectations - just creates objects
  test('should handle multiple users', () => {
    const users = [
      { name: 'User 1', email: 'user1@example.com' },
      { name: 'User 2', email: 'user2@example.com' },
      { name: 'User 3', email: 'user3@example.com' }
    ];

    users.forEach(user => {
      service.addUser(user.name, user.email);
    });
  });
});

describe('Data processing - No assertions', () => {
  // SMELL: No expectations - just transforms data
  test('should process array', () => {
    const numbers = [1, 2, 3, 4, 5];
    const doubled = numbers.map(n => n * 2);
    const filtered = doubled.filter(n => n > 5);
  });

  // SMELL: No expectations - just manipulates object
  test('should update object properties', () => {
    const config = {
      host: 'localhost',
      port: 8080
    };

    config.port = 9000;
    config.protocol = 'https';
  });

  // SMELL: No expectations - just creates string
  test('should concatenate strings', () => {
    const firstName = 'John';
    const lastName = 'Doe';
    const fullName = `${firstName} ${lastName}`;
  });

  // SMELL: No expectations - just parses JSON
  test('should parse JSON', () => {
    const jsonString = '{"name": "test", "value": 123}';
    const parsed = JSON.parse(jsonString);
  });
});
