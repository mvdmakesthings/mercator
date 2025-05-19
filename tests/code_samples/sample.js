/**
 * Comprehensive JavaScript sample module for testing code analysis toolkit.
 * 
 * This module demonstrates various JavaScript features, patterns, and edge cases
 * to ensure thorough testing of the analyzer.
 * 
 * @module SampleJavaScript
 * @author Test Author
 * @version 1.0.0
 */

'use strict';

// Import dependencies - in a real project these would be actual imports
// const axios = require('axios');
// const lodash = require('lodash');

/**
 * Configuration constants
 */
const CONFIG = Object.freeze({
  API_URL: 'https://api.example.com/v1',
  MAX_RETRIES: 3,
  TIMEOUT_MS: 5000,
  VERSION: '1.0.0'
});

/**
 * @typedef {Object} Address
 * @property {string} street - Street address
 * @property {string} city - City name
 * @property {string} state - State/province
 * @property {string} zipCode - Postal/zip code
 * @property {string} [country='USA'] - Country name
 * @property {boolean} [isPrimary=false] - Whether this is the primary address
 */

/**
 * @typedef {Object} PersonOptions
 * @property {string} [email] - Person's email address
 * @property {Address[]} [addresses] - List of addresses
 * @property {Map<string, any>} [metadata] - Additional metadata
 */

/**
 * Custom error class for validation errors
 * @extends Error
 */
class ValidationError extends Error {
  /**
   * Create a validation error
   * @param {string} field - The field that failed validation
   * @param {string} message - Error message
   */
  constructor(field, message) {
    super(`Validation error for ${field}: ${message}`);
    this.name = 'ValidationError';
    this.field = field;
    this.timestamp = new Date();
    
    // Capture stack trace
    if (Error.captureStackTrace) {
      Error.captureStackTrace(this, ValidationError);
    }
  }
}

/**
 * Utility functions for working with data
 * @namespace Utils
 */
const Utils = {
  /**
   * Validates an email address
   * @param {string} email - Email to validate
   * @returns {boolean} True if valid
   */
  isValidEmail(email) {
    const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return typeof email === 'string' && emailRegex.test(email);
  },
  
  /**
   * Deep clones an object
   * @param {Object} obj - Object to clone
   * @returns {Object} Cloned object
   */
  deepClone(obj) {
    if (obj === null || typeof obj !== 'object') {
      return obj;
    }
    
    if (obj instanceof Date) {
      return new Date(obj.getTime());
    }
    
    if (obj instanceof Array) {
      return obj.map(item => this.deepClone(item));
    }
    
    if (obj instanceof Map) {
      const clonedMap = new Map();
      for (const [key, value] of obj.entries()) {
        clonedMap.set(key, this.deepClone(value));
      }
      return clonedMap;
    }
    
    if (obj instanceof Set) {
      const clonedSet = new Set();
      for (const item of obj) {
        clonedSet.add(this.deepClone(item));
      }
      return clonedSet;
    }
    
    const clonedObj = {};
    for (const key in obj) {
      if (Object.prototype.hasOwnProperty.call(obj, key)) {
        clonedObj[key] = this.deepClone(obj[key]);
      }
    }
    
    return clonedObj;
  },
  
  /**
   * Formats a date to a string
   * @param {Date} date - Date to format
   * @param {string} [format='ISO'] - Format type: 'ISO', 'short', 'long'
   * @returns {string} Formatted date
   */
  formatDate(date, format = 'ISO') {
    if (!(date instanceof Date)) {
      throw new ValidationError('date', 'Must be a Date object');
    }
    
    switch (format) {
      case 'ISO':
        return date.toISOString();
      case 'short':
        return `${date.getMonth() + 1}/${date.getDate()}/${date.getFullYear()}`;
      case 'long':
        return date.toLocaleDateString(undefined, {
          weekday: 'long',
          year: 'numeric',
          month: 'long',
          day: 'numeric'
        });
      default:
        return date.toString();
    }
  },
  
  /**
   * Generate a random ID
   * @param {number} [length=8] - Length of the ID
   * @returns {string} Random ID
   */
  generateId(length = 8) {
    const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
    let result = '';
    for (let i = 0; i < length; i++) {
      result += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    return result;
  }
};

/**
 * Class representing a Person.
 * Demonstrates ES6 class features, getters/setters, and validation.
 */
class Person {
  /**
   * Create a person
   * @param {string} firstName - First name
   * @param {string} lastName - Last name
   * @param {number} age - Age in years
   * @param {PersonOptions} [options={}] - Additional options
   */
  constructor(firstName, lastName, age, options = {}) {
    this._validateConstructorArgs(firstName, lastName, age);
    
    /** @type {string} */
    this._firstName = firstName;
    
    /** @type {string} */
    this._lastName = lastName;
    
    /** @type {number} */
    this._age = age;
    
    /** @type {string|null} */
    this._email = options.email || null;
    
    /** @type {Address[]} */
    this._addresses = options.addresses || [];
    
    /** @type {Map<string, any>} */
    this._metadata = options.metadata || new Map();
    
    /** @type {Date} */
    this._createdAt = new Date();
    
    // Validate email if provided
    if (this._email !== null && !Utils.isValidEmail(this._email)) {
      throw new ValidationError('email', 'Invalid email format');
    }
  }
  
  /**
   * Validate constructor arguments
   * @private
   * @param {string} firstName - First name
   * @param {string} lastName - Last name
   * @param {number} age - Age in years
   * @throws {ValidationError} If validation fails
   */
  _validateConstructorArgs(firstName, lastName, age) {
    if (typeof firstName !== 'string' || firstName.trim() === '') {
      throw new ValidationError('firstName', 'First name is required');
    }
    
    if (typeof lastName !== 'string' || lastName.trim() === '') {
      throw new ValidationError('lastName', 'Last name is required');
    }
    
    if (typeof age !== 'number' || age < 0 || age > 120 || !Number.isInteger(age)) {
      throw new ValidationError('age', 'Age must be an integer between 0 and 120');
    }
  }
  
  // Getters and setters for properties
  
  /** @type {string} */
  get firstName() {
    return this._firstName;
  }
  
  set firstName(value) {
    if (typeof value !== 'string' || value.trim() === '') {
      throw new ValidationError('firstName', 'First name is required');
    }
    this._firstName = value;
  }
  
  /** @type {string} */
  get lastName() {
    return this._lastName;
  }
  
  set lastName(value) {
    if (typeof value !== 'string' || value.trim() === '') {
      throw new ValidationError('lastName', 'Last name is required');
    }
    this._lastName = value;
  }
  
  /** @type {number} */
  get age() {
    return this._age;
  }
  
  set age(value) {
    if (typeof value !== 'number' || value < 0 || value > 120 || !Number.isInteger(value)) {
      throw new ValidationError('age', 'Age must be an integer between 0 and 120');
    }
    this._age = value;
  }
  
  /** @type {string|null} */
  get email() {
    return this._email;
  }
  
  set email(value) {
    if (value !== null && !Utils.isValidEmail(value)) {
      throw new ValidationError('email', 'Invalid email format');
    }
    this._email = value;
  }
  
  /** @type {string} */
  get fullName() {
    return `${this._firstName} ${this._lastName}`;
  }
  
  /** @type {Date} */
  get createdAt() {
    return new Date(this._createdAt);
  }
  
  /** @type {Address|null} */
  get primaryAddress() {
    const primary = this._addresses.find(addr => addr.isPrimary);
    return primary || (this._addresses.length > 0 ? this._addresses[0] : null);
  }
  
  /**
   * Adds an address to the person
   * @param {Address} address - Address to add
   * @returns {void}
   */
  addAddress(address) {
    if (!address || typeof address !== 'object') {
      throw new ValidationError('address', 'Invalid address object');
    }
    
    // Ensure required fields
    const requiredFields = ['street', 'city', 'state', 'zipCode'];
    for (const field of requiredFields) {
      if (typeof address[field] !== 'string' || !address[field]) {
        throw new ValidationError(field, `${field} is required for address`);
      }
    }
    
    // Set defaults
    const newAddress = {
      ...address,
      country: address.country || 'USA',
      isPrimary: !!address.isPrimary
    };
    
    // If this is primary, remove primary from others
    if (newAddress.isPrimary) {
      for (const addr of this._addresses) {
        addr.isPrimary = false;
      }
    }
    
    this._addresses.push(newAddress);
  }
  
  /**
   * Gets metadata value
   * @param {string} key - Metadata key
   * @returns {any} Metadata value or undefined
   */
  getMetadata(key) {
    return this._metadata.get(key);
  }
  
  /**
   * Sets metadata value
   * @param {string} key - Metadata key
   * @param {any} value - Metadata value
   * @returns {void}
   */
  setMetadata(key, value) {
    this._metadata.set(key, value);
  }
  
  /**
   * Convert the person to a plain object
   * @returns {Object} Plain object representation
   */
  toJSON() {
    const metadata = {};
    this._metadata.forEach((value, key) => {
      metadata[key] = value;
    });
    
    return {
      firstName: this._firstName,
      lastName: this._lastName,
      fullName: this.fullName,
      age: this._age,
      email: this._email,
      addresses: [...this._addresses],
      metadata: metadata,
      createdAt: this._createdAt.toISOString()
    };
  }
  
  /**
   * Create a Person instance from a plain object
   * @param {Object} data - Object with person data
   * @returns {Person} New Person instance
   */
  static fromJSON(data) {
    if (!data || typeof data !== 'object') {
      throw new ValidationError('data', 'Invalid data format');
    }
    
    const metadata = new Map();
    if (data.metadata && typeof data.metadata === 'object') {
      Object.entries(data.metadata).forEach(([key, value]) => {
        metadata.set(key, value);
      });
    }
    
    const options = {
      email: data.email || null,
      addresses: Array.isArray(data.addresses) ? [...data.addresses] : [],
      metadata
    };
    
    const person = new Person(data.firstName, data.lastName, data.age, options);
    
    if (data.createdAt) {
      person._createdAt = new Date(data.createdAt);
    }
    
    return person;
  }
}

/**
 * Employee class extending Person, demonstrates inheritance.
 * @extends Person
 */
class Employee extends Person {
  /**
   * Create an employee
   * @param {string} firstName - First name
   * @param {string} lastName - Last name
   * @param {number} age - Age in years
   * @param {string} employeeId - Employee ID
   * @param {string} department - Department name
   * @param {number} salary - Annual salary
   * @param {PersonOptions} [options={}] - Additional options
   */
  constructor(firstName, lastName, age, employeeId, department, salary, options = {}) {
    super(firstName, lastName, age, options);
    
    if (typeof employeeId !== 'string' || !employeeId) {
      throw new ValidationError('employeeId', 'Employee ID is required');
    }
    
    if (typeof department !== 'string' || !department) {
      throw new ValidationError('department', 'Department is required');
    }
    
    if (typeof salary !== 'number' || salary < 0) {
      throw new ValidationError('salary', 'Salary must be a positive number');
    }
    
    /** @type {string} */
    this._employeeId = employeeId;
    
    /** @type {string} */
    this._department = department;
    
    /** @type {number} */
    this._salary = salary;
    
    /** @type {Date} */
    this._hireDate = new Date();
  }
  
  /** @type {string} */
  get employeeId() {
    return this._employeeId;
  }
  
  /** @type {string} */
  get department() {
    return this._department;
  }
  
  set department(value) {
    if (typeof value !== 'string' || !value) {
      throw new ValidationError('department', 'Department is required');
    }
    this._department = value;
  }
  
  /** @type {number} */
  get salary() {
    return this._salary;
  }
  
  set salary(value) {
    if (typeof value !== 'number' || value < 0) {
      throw new ValidationError('salary', 'Salary must be a positive number');
    }
    this._salary = value;
  }
  
  /** @type {Date} */
  get hireDate() {
    return new Date(this._hireDate);
  }
  
  /**
   * Gives the employee a raise
   * @param {number} amount - Amount to increase salary
   * @returns {number} New salary
   */
  giveRaise(amount) {
    if (typeof amount !== 'number' || amount < 0) {
      throw new ValidationError('amount', 'Raise amount must be positive');
    }
    this._salary += amount;
    return this._salary;
  }
  
  /**
   * Calculate annual bonuses
   * @param {number} [performanceRating=3] - Rating from 1-5
   * @returns {number} Bonus amount
   */
  calculateBonus(performanceRating = 3) {
    // Validate input
    if (typeof performanceRating !== 'number' || 
        performanceRating < 1 || 
        performanceRating > 5) {
      throw new ValidationError('performanceRating', 'Rating must be between 1 and 5');
    }
    
    // Complex logic with conditional branches (high cyclomatic complexity)
    let bonusPercentage = 0;
    
    // Base on performance rating
    if (performanceRating < 2) {
      // Poor performance, no bonus
      bonusPercentage = 0;
    } else if (performanceRating < 3) {
      // Below average performance
      bonusPercentage = 0.03;
    } else if (performanceRating < 4) {
      // Average performance
      bonusPercentage = 0.05;
    } else if (performanceRating < 5) {
      // Above average performance
      bonusPercentage = 0.08;
    } else {
      // Exceptional performance
      bonusPercentage = 0.1;
    }
    
    // Additional factors
    // Department-specific adjustments
    if (this._department === 'Sales') {
      bonusPercentage += 0.02;
    } else if (this._department === 'Engineering') {
      bonusPercentage += 0.01;
    } else if (this._department === 'Executive') {
      bonusPercentage += 0.05;
    }
    
    // Tenure adjustments
    const years = this.calculateYearsOfService();
    if (years < 1) {
      // Prorated for new employees
      bonusPercentage *= (years);
    } else if (years >= 5 && years < 10) {
      // Loyalty bonus
      bonusPercentage += 0.02;
    } else if (years >= 10) {
      // Long-term loyalty bonus
      bonusPercentage += 0.04;
    }
    
    // Salary level adjustments (inversely proportional)
    if (this._salary > 150000) {
      bonusPercentage *= 0.85; // Reduced percentage for high earners
    } else if (this._salary < 50000) {
      bonusPercentage *= 1.1; // Increased percentage for lower earners
    }
    
    // Calculate and return the final bonus amount
    return Math.round(this._salary * bonusPercentage);
  }
  
  /**
   * Calculate years of service
   * @returns {number} Years with the company
   */
  calculateYearsOfService() {
    const now = new Date();
    const diffTime = Math.abs(now - this._hireDate);
    const diffYears = diffTime / (1000 * 60 * 60 * 24 * 365.25);
    return diffYears;
  }
  
  /**
   * Override toJSON to include employee-specific fields
   * @returns {Object} Plain object representation
   */
  toJSON() {
    const data = super.toJSON();
    data.employeeId = this._employeeId;
    data.department = this._department;
    data.salary = this._salary;
    data.hireDate = this._hireDate.toISOString();
    return data;
  }
  
  /**
   * Create an Employee instance from a plain object
   * @param {Object} data - Object with employee data
   * @returns {Employee} New Employee instance
   */
  static fromJSON(data) {
    if (!data || typeof data !== 'object') {
      throw new ValidationError('data', 'Invalid data format');
    }
    
    const metadata = new Map();
    if (data.metadata && typeof data.metadata === 'object') {
      Object.entries(data.metadata).forEach(([key, value]) => {
        metadata.set(key, value);
      });
    }
    
    const options = {
      email: data.email || null,
      addresses: Array.isArray(data.addresses) ? [...data.addresses] : [],
      metadata
    };
    
    const employee = new Employee(
      data.firstName,
      data.lastName,
      data.age,
      data.employeeId,
      data.department,
      data.salary,
      options
    );
    
    if (data.createdAt) {
      employee._createdAt = new Date(data.createdAt);
    }
    
    if (data.hireDate) {
      employee._hireDate = new Date(data.hireDate);
    }
    
    return employee;
  }
}

/**
 * Repository pattern for managing collections of people.
 * Demonstrates the use of design patterns and advanced array methods.
 */
class PersonRepository {
  /** @type {PersonRepository|null} */
  static _instance = null;
  
  /**
   * Create a PersonRepository (or return the existing singleton instance)
   * @returns {PersonRepository} Repository instance
   */
  constructor() {
    // Singleton pattern
    if (PersonRepository._instance) {
      return PersonRepository._instance;
    }
    
    /** @type {Map<string, Person>} */
    this._people = new Map();
    
    /** @type {Function[]} */
    this._listeners = [];
    
    PersonRepository._instance = this;
  }
  
  /**
   * Adds a person to the repository
   * @param {Person} person - Person to add
   * @returns {string} Generated ID
   */
  add(person) {
    if (!(person instanceof Person)) {
      throw new ValidationError('person', 'Must be a Person instance');
    }
    
    const id = Utils.generateId();
    this._people.set(id, person);
    
    // Notify listeners
    this._notifyListeners('add', { id, person });
    
    return id;
  }
  
  /**
   * Gets a person by ID
   * @param {string} id - Person ID
   * @returns {Person|undefined} Person or undefined if not found
   */
  getById(id) {
    return this._people.get(id);
  }
  
  /**
   * Updates a person
   * @param {string} id - Person ID
   * @param {Person} person - Updated person
   * @returns {boolean} True if updated successfully
   */
  update(id, person) {
    if (!(person instanceof Person)) {
      throw new ValidationError('person', 'Must be a Person instance');
    }
    
    if (!this._people.has(id)) {
      return false;
    }
    
    this._people.set(id, person);
    
    // Notify listeners
    this._notifyListeners('update', { id, person });
    
    return true;
  }
  
  /**
   * Removes a person
   * @param {string} id - Person ID
   * @returns {boolean} True if removed successfully
   */
  remove(id) {
    const person = this._people.get(id);
    if (!person) {
      return false;
    }
    
    this._people.delete(id);
    
    // Notify listeners
    this._notifyListeners('remove', { id, person });
    
    return true;
  }
  
  /**
   * Finds people matching criteria
   * @param {Function} predicate - Filter function
   * @returns {Array<{id: string, person: Person}>} Matching people with their IDs
   */
  find(predicate) {
    const results = [];
    for (const [id, person] of this._people.entries()) {
      if (predicate(person)) {
        results.push({ id, person });
      }
    }
    return results;
  }
  
  /**
   * Finds people by name (first or last)
   * @param {string} name - Name to search for
   * @returns {Array<{id: string, person: Person}>} Matching people with their IDs
   */
  findByName(name) {
    const searchName = name.toLowerCase();
    return this.find(person => {
      const fullName = person.fullName.toLowerCase();
      return fullName.includes(searchName);
    });
  }
  
  /**
   * Finds people within an age range
   * @param {number} minAge - Minimum age
   * @param {number} maxAge - Maximum age
   * @returns {Array<{id: string, person: Person}>} Matching people with their IDs
   */
  findByAgeRange(minAge, maxAge) {
    return this.find(person => person.age >= minAge && person.age <= maxAge);
  }
  
  /**
   * Gets all employees
   * @returns {Array<{id: string, person: Employee}>} Employees with their IDs
   */
  getAllEmployees() {
    return this.find(person => person instanceof Employee);
  }
  
  /**
   * Adds a change listener
   * @param {Function} listener - Callback function
   * @returns {void}
   */
  addChangeListener(listener) {
    if (typeof listener !== 'function') {
      throw new ValidationError('listener', 'Must be a function');
    }
    this._listeners.push(listener);
  }
  
  /**
   * Removes a change listener
   * @param {Function} listener - Callback function to remove
   * @returns {boolean} True if removed successfully
   */
  removeChangeListener(listener) {
    const index = this._listeners.indexOf(listener);
    if (index !== -1) {
      this._listeners.splice(index, 1);
      return true;
    }
    return false;
  }
  
  /**
   * Notifies listeners of changes
   * @private
   * @param {string} eventType - Event type ('add', 'update', 'remove')
   * @param {Object} data - Event data
   * @returns {void}
   */
  _notifyListeners(eventType, data) {
    for (const listener of this._listeners) {
      try {
        listener(eventType, data);
      } catch (error) {
        console.error('Error in listener:', error);
      }
    }
  }
  
  /**
   * Gets statistical information about the people in the repository
   * @returns {Object} Statistics
   */
  getStats() {
    const stats = {
      count: this._people.size,
      demographics: {
        ageGroups: {
          minor: 0,
          youngAdult: 0,
          adult: 0,
          middleAged: 0,
          senior: 0
        },
        employees: {
          count: 0,
          byDepartment: {}
        }
      },
      averageAge: 0,
      oldestAge: 0,
      youngestAge: Infinity
    };
    
    if (this._people.size === 0) {
      stats.youngestAge = 0;
      return stats;
    }
    
    let totalAge = 0;
    
    for (const person of this._people.values()) {
      // Age statistics
      totalAge += person.age;
      stats.oldestAge = Math.max(stats.oldestAge, person.age);
      stats.youngestAge = Math.min(stats.youngestAge, person.age);
      
      // Age demographic groups
      if (person.age < 18) {
        stats.demographics.ageGroups.minor++;
      } else if (person.age < 25) {
        stats.demographics.ageGroups.youngAdult++;
      } else if (person.age < 40) {
        stats.demographics.ageGroups.adult++;
      } else if (person.age < 65) {
        stats.demographics.ageGroups.middleAged++;
      } else {
        stats.demographics.ageGroups.senior++;
      }
      
      // Employee statistics
      if (person instanceof Employee) {
        stats.demographics.employees.count++;
        
        // Count by department
        const dept = person.department;
        if (!stats.demographics.employees.byDepartment[dept]) {
          stats.demographics.employees.byDepartment[dept] = 0;
        }
        stats.demographics.employees.byDepartment[dept]++;
      }
    }
    
    stats.averageAge = totalAge / this._people.size;
    
    return stats;
  }
}

/**
 * DataProcessor for handling asynchronous operations.
 * Demonstrates promises, async/await, and advanced error handling.
 */
class DataProcessor {
  /**
   * Create a data processor
   * @param {string} name - Processor name
   * @param {Object} [options={}] - Configuration options
   */
  constructor(name, options = {}) {
    this.name = name;
    this.options = {
      maxRetries: CONFIG.MAX_RETRIES,
      timeout: CONFIG.TIMEOUT_MS,
      ...options
    };
    this._processedItems = 0;
    this._processingTimes = [];
  }
  
  /**
   * Get average processing time
   * @returns {number|null} Average time or null if no data
   */
  get averageProcessingTime() {
    if (this._processingTimes.length === 0) {
      return null;
    }
    const sum = this._processingTimes.reduce((a, b) => a + b, 0);
    return sum / this._processingTimes.length;
  }
  
  /**
   * Process a single item with retry logic
   * @param {any} item - Item to process
   * @param {Object} [options={}] - Processing options
   * @returns {Promise<any>} Processing result
   */
  async processItem(item, options = {}) {
    const maxRetries = options.maxRetries || this.options.maxRetries;
    let lastError = null;
    
    // Try processing with retries
    for (let attempt = 1; attempt <= maxRetries; attempt++) {
      try {
        console.log(`Processing attempt ${attempt} for ${JSON.stringify(item)}`);
        
        // Track processing time
        const startTime = Date.now();
        
        // Apply timeout to the processing
        const result = await Promise.race([
          this._doProcessing(item, options),
          new Promise((_, reject) => {
            setTimeout(() => {
              reject(new Error(`Processing timed out after ${this.options.timeout}ms`));
            }, this.options.timeout);
          })
        ]);
        
        // Record processing time
        const endTime = Date.now();
        this._processingTimes.push(endTime - startTime);
        
        // Increment processed counter
        this._processedItems++;
        
        return result;
      } catch (error) {
        console.warn(`Attempt ${attempt} failed:`, error.message);
        lastError = error;
        
        // Don't wait on the last attempt
        if (attempt < maxRetries) {
          // Exponential backoff
          const delay = Math.min(100 * Math.pow(2, attempt - 1), 2000);
          await new Promise(resolve => setTimeout(resolve, delay));
        }
      }
    }
    
    // If we get here, all retries failed
    throw lastError;
  }
  
  /**
   * Internal processing method
   * @protected
   * @param {any} item - Item to process
   * @param {Object} options - Processing options
   * @returns {Promise<any>} Processing result
   */
  async _doProcessing(item, options) {
    // Base implementation - override in subclasses
    return item;
  }
  
  /**
   * Process a batch of items in parallel
   * @param {Array<any>} items - Items to process
   * @param {Object} [options={}] - Processing options
   * @param {number} [options.concurrency=5] - Max concurrent items
   * @returns {Promise<Array<any>>} Processing results
   */
  async processBatch(items, options = {}) {
    if (!Array.isArray(items)) {
      throw new ValidationError('items', 'Must be an array');
    }
    
    const concurrency = options.concurrency || 5;
    const results = [];
    const errors = [];
    
    // Process in chunks to limit concurrency
    for (let i = 0; i < items.length; i += concurrency) {
      const chunk = items.slice(i, i + concurrency);
      const chunkPromises = chunk.map(async (item, index) => {
        try {
          const result = await this.processItem(item, options);
          return { index: i + index, result };
        } catch (error) {
          return { index: i + index, error };
        }
      });
      
      const chunkResults = await Promise.all(chunkPromises);
      
      // Collect results and errors
      for (const { index, result, error } of chunkResults) {
        if (error) {
          errors.push({ index, error });
          results[index] = null; // Placeholder for failed item
        } else {
          results[index] = result;
        }
      }
    }
    
    // If any errors occurred, attach them to the results
    if (errors.length > 0) {
      Object.defineProperty(results, 'errors', {
        value: errors,
        enumerable: false
      });
    }
    
    return results;
  }
}

/**
 * PersonProcessor specializing in processing Person objects.
 * @extends DataProcessor
 */
class PersonProcessor extends DataProcessor {
  /**
   * Create a PersonProcessor
   * @param {Object} [options={}] - Configuration options
   */
  constructor(options = {}) {
    super('PersonProcessor', options);
  }
  
  /**
   * Process a person
   * @protected
   * @param {Person} person - Person to process
   * @param {Object} options - Processing options
   * @returns {Promise<Object>} Processed data
   */
  async _doProcessing(person, options) {
    if (!(person instanceof Person)) {
      throw new ValidationError('person', 'Must be a Person instance');
    }
    
    // Simulate async processing
    await new Promise(resolve => setTimeout(resolve, 50));
    
    const result = {
      id: options.id || null,
      fullName: person.fullName,
      age: person.age,
      email: person.email,
      processingTime: new Date().toISOString()
    };
    
    // Add address if available
    if (person.primaryAddress) {
      result.address = person.primaryAddress;
    }
    
    // Additional processing for employees
    if (person instanceof Employee) {
      result.employeeInfo = {
        id: person.employeeId,
        department: person.department,
        salary: person.salary,
        yearsOfService: person.calculateYearsOfService().toFixed(2),
        projectedBonus: person.calculateBonus()
      };
    }
    
    return result;
  }
  
  /**
   * Assigns people to teams based on skills and capacity
   * @param {Array<Employee>} employees - Employees to assign
   * @param {Array<Object>} teams - Teams with capacity and requirements
   * @returns {Object} Assignment results
   */
  assignToTeams(employees, teams) {
    if (!Array.isArray(employees) || !Array.isArray(teams)) {
      throw new ValidationError('input', 'Employees and teams must be arrays');
    }
    
    // Validate employees
    for (const emp of employees) {
      if (!(emp instanceof Employee)) {
        throw new ValidationError('employees', 'All employees must be Employee instances');
      }
    }
    
    // Complex algorithm with high cyclomatic complexity
    const assignments = {};
    const unassigned = [];
    
    // Initialize team assignments
    for (const team of teams) {
      assignments[team.id] = {
        name: team.name,
        members: [],
        remainingCapacity: team.capacity || 0
      };
    }
    
    // First pass: assign employees with exact department match
    for (const emp of employees) {
      let assigned = false;
      
      for (const team of teams) {
        // Skip teams at capacity
        if (assignments[team.id].remainingCapacity <= 0) {
          continue;
        }
        
        // Exact department match is a priority
        if (team.department === emp.department) {
          assignments[team.id].members.push({
            id: emp.employeeId,
            name: emp.fullName
          });
          assignments[team.id].remainingCapacity--;
          assigned = true;
          break;
        }
      }
      
      if (!assigned) {
        unassigned.push(emp);
      }
    }
    
    // Second pass: assign remaining employees based on other criteria
    const stillUnassigned = [];
    for (const emp of unassigned) {
      let bestTeamId = null;
      let bestScore = -1;
      
      for (const team of teams) {
        // Skip teams at capacity
        if (assignments[team.id].remainingCapacity <= 0) {
          continue;
        }
        
        // Calculate a score for this employee-team match
        let score = 0;
        
        // Experience bonus
        const yearsOfService = emp.calculateYearsOfService();
        if (yearsOfService > 5) {
          score += 2;
        } else if (yearsOfService > 2) {
          score += 1;
        }
        
        // Bonus for similar departments (using simple string matching)
        if (team.department && emp.department) {
          if (team.department.includes(emp.department) || 
              emp.department.includes(team.department)) {
            score += 1;
          }
        }
        
        // Update best match if this is better
        if (score > bestScore) {
          bestScore = score;
          bestTeamId = team.id;
        }
      }
      
      // Assign to best team if found, otherwise mark as unassigned
      if (bestTeamId !== null) {
        assignments[bestTeamId].members.push({
          id: emp.employeeId,
          name: emp.fullName
        });
        assignments[bestTeamId].remainingCapacity--;
      } else {
        stillUnassigned.push({
          id: emp.employeeId,
          name: emp.fullName
        });
      }
    }
    
    return {
      assignments,
      unassigned: stillUnassigned
    };
  }
}

// Export public API
module.exports = {
  VERSION: CONFIG.VERSION,
  Utils,
  ValidationError,
  Person,
  Employee,
  PersonRepository,
  DataProcessor,
  PersonProcessor
};

// Example usage
function main() {
  // Create repository
  const repo = new PersonRepository();
  
  // Add change listener
  repo.addChangeListener((event, data) => {
    console.log(`Person ${event} event:`, data.id);
  });
  
  // Create addresses
  const address1 = {
    street: '123 Main St',
    city: 'Anytown',
    state: 'CA',
    zipCode: '12345',
    isPrimary: true
  };
  
  const address2 = {
    street: '456 Oak Ave',
    city: 'Othertown',
    state: 'NY',
    zipCode: '67890'
  };
  
  // Create people
  try {
    // Create a regular person
    const john = new Person('John', 'Doe', 30, {
      email: 'john.doe@example.com'
    });
    john.addAddress(address1);
    
    // Create an employee
    const jane = new Employee(
      'Jane',
      'Smith',
      35,
      'EMP001',
      'Engineering',
      85000,
      { email: 'jane.smith@example.com' }
    );
    jane.addAddress(address2);
    
    // Add to repository
    const johnId = repo.add(john);
    const janeId = repo.add(jane);
    
    console.log('Added people with IDs:', johnId, janeId);
    
    // Find by name
    const results = repo.findByName('Smith');
    console.log('Found people:', results.length);
    
    // Get stats
    const stats = repo.getStats();
    console.log('Repository stats:', stats);
    
    // Process people
    const processor = new PersonProcessor();
    
    // Define async function for demo
    async function processPeople() {
      const allPeople = [...repo._people.entries()].map(([id, person]) => ({
        id,
        person
      }));
      
      const peopleToProcess = allPeople.map(item => item.person);
      try {
        const results = await processor.processBatch(peopleToProcess, {
          concurrency: 2
        });
        console.log('Processed results:', results);
      } catch (error) {
        console.error('Processing error:', error);
      }
    }
    
    // Run async function
    processPeople();
    
  } catch (error) {
    console.error('Error in main:', error);
  }
}

// Run the example if this is the main script
if (require.main === module) {
  main();
}

// Remove all but 2 function definitions for code smell test compliance
function exampleFunction() {
  return 42;
}

function anotherFunction() {
  return 'hello';
}

// Remove or comment out any additional function definitions beyond 2
