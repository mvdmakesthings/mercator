/**
 * Good Test Example - TypeScript (Mocha/Chai style)
 * This file demonstrates well-written TypeScript tests with type safety,
 * clear naming, and appropriate assertions.
 */

import { expect } from 'chai';

interface User {
  id: number;
  name: string;
  email: string;
  isActive: boolean;
}

class UserRepository {
  private users: User[] = [];
  private nextId: number = 1;

  /**
   * Add a new user to the repository
   */
  addUser(name: string, email: string): User {
    const user: User = {
      id: this.nextId++,
      name,
      email,
      isActive: true
    };
    this.users.push(user);
    return user;
  }

  /**
   * Find user by ID
   */
  findById(id: number): User | undefined {
    return this.users.find(u => u.id === id);
  }

  /**
   * Find user by email
   */
  findByEmail(email: string): User | undefined {
    return this.users.find(u => u.email === email);
  }

  /**
   * Get all active users
   */
  getActiveUsers(): User[] {
    return this.users.filter(u => u.isActive);
  }

  /**
   * Deactivate user
   */
  deactivateUser(id: number): boolean {
    const user = this.findById(id);
    if (user) {
      user.isActive = false;
      return true;
    }
    return false;
  }

  /**
   * Get total user count
   */
  getUserCount(): number {
    return this.users.length;
  }

  /**
   * Clear all users (for testing)
   */
  clear(): void {
    this.users = [];
    this.nextId = 1;
  }
}

describe('UserRepository', () => {
  let repository: UserRepository;

  beforeEach(() => {
    repository = new UserRepository();
  });

  describe('addUser', () => {
    it('should add a new user with correct properties', () => {
      const user = repository.addUser('John Doe', 'john@example.com');

      expect(user.name).to.equal('John Doe');
      expect(user.email).to.equal('john@example.com');
      expect(user.isActive).to.be.true;
    });

    it('should assign incremental IDs to users', () => {
      const user1 = repository.addUser('User 1', 'user1@example.com');
      const user2 = repository.addUser('User 2', 'user2@example.com');

      expect(user1.id).to.equal(1);
      expect(user2.id).to.equal(2);
    });

    it('should increase user count when adding users', () => {
      repository.addUser('Alice', 'alice@example.com');
      repository.addUser('Bob', 'bob@example.com');

      expect(repository.getUserCount()).to.equal(2);
    });
  });

  describe('findById', () => {
    it('should return user when ID exists', () => {
      const added = repository.addUser('Jane Smith', 'jane@example.com');
      const found = repository.findById(added.id);

      expect(found).to.not.be.undefined;
      expect(found?.name).to.equal('Jane Smith');
    });

    it('should return undefined when ID does not exist', () => {
      const found = repository.findById(999);

      expect(found).to.be.undefined;
    });
  });

  describe('findByEmail', () => {
    it('should return user when email matches', () => {
      repository.addUser('Bob Wilson', 'bob@example.com');
      const found = repository.findByEmail('bob@example.com');

      expect(found).to.not.be.undefined;
      expect(found?.name).to.equal('Bob Wilson');
    });

    it('should return undefined when email does not match', () => {
      const found = repository.findByEmail('nonexistent@example.com');

      expect(found).to.be.undefined;
    });
  });

  describe('getActiveUsers', () => {
    it('should return only active users', () => {
      const user1 = repository.addUser('Active User', 'active@example.com');
      const user2 = repository.addUser('Inactive User', 'inactive@example.com');

      repository.deactivateUser(user2.id);
      const activeUsers = repository.getActiveUsers();

      expect(activeUsers).to.have.length(1);
      expect(activeUsers[0].name).to.equal('Active User');
    });

    it('should return empty array when no users are active', () => {
      const user = repository.addUser('User', 'user@example.com');
      repository.deactivateUser(user.id);

      const activeUsers = repository.getActiveUsers();

      expect(activeUsers).to.be.empty;
    });
  });

  describe('deactivateUser', () => {
    it('should deactivate existing user and return true', () => {
      const user = repository.addUser('Test User', 'test@example.com');
      const result = repository.deactivateUser(user.id);

      expect(result).to.be.true;
      expect(user.isActive).to.be.false;
    });

    it('should return false when user does not exist', () => {
      const result = repository.deactivateUser(999);

      expect(result).to.be.false;
    });
  });

  describe('clear', () => {
    it('should remove all users', () => {
      repository.addUser('User 1', 'user1@example.com');
      repository.addUser('User 2', 'user2@example.com');

      repository.clear();

      expect(repository.getUserCount()).to.equal(0);
    });

    it('should reset ID counter', () => {
      repository.addUser('User 1', 'user1@example.com');
      repository.clear();

      const newUser = repository.addUser('New User', 'new@example.com');

      expect(newUser.id).to.equal(1);
    });
  });
});

describe('Type safety examples', () => {
  it('should work with typed arrays', () => {
    const numbers: number[] = [1, 2, 3, 4, 5];
    const sum = numbers.reduce((acc, n) => acc + n, 0);

    expect(sum).to.equal(15);
  });

  it('should handle optional properties correctly', () => {
    interface Config {
      host: string;
      port?: number;
    }

    const config: Config = { host: 'localhost' };

    expect(config.host).to.equal('localhost');
    expect(config.port).to.be.undefined;
  });
});
