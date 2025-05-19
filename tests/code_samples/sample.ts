// filepath: /Users/michael.vandyke/Dev/mercator/tests/code_samples/sample.ts
/**
 * Comprehensive TypeScript sample module for testing code analysis toolkit.
 * 
 * This module demonstrates various TypeScript features, patterns, and edge cases
 * to ensure thorough testing of the analyzer.
 * 
 * @module SampleTypeScript
 * @author Test Author
 * @version 1.0.0
 */

// External module imports (commented for test - no actual dependencies needed)
// import * as fs from 'fs';
// import * as path from 'path';
// import { EventEmitter } from 'events';
// import { isEmpty, isEqual } from 'lodash';
// import axios from 'axios';

// Types, Interfaces, and Type Aliases
// ===================================

/**
 * Defines configuration options for the application
 */
export interface AppConfig {
  /** Base API URL for backend requests */
  apiUrl: string;
  /** Maximum number of retry attempts */
  maxRetries: number;
  /** Request timeout in milliseconds */
  timeoutMs: number;
  /** Feature flags for conditional functionality */
  features: {
    enableLogging: boolean;
    darkMode: boolean;
    experimentalFeatures: boolean;
  };
  /** Optional debug mode setting */
  debugMode?: boolean;
}

/**
 * Represents an address with postal information
 */
export interface Address {
  street: string;
  city: string;
  state: string;
  zipCode: string;
  country: string;
  isPrimary: boolean;
}

/**
 * Represents serialized person data
 */
export interface PersonData {
  id: string;
  firstName: string;
  lastName: string;
  email?: string;
  birthDate?: Date;
  addresses?: Address[];
  metadata?: Record<string, unknown>;
}

/**
 * Status codes for operation results
 */
export enum Status {
  Pending = 'PENDING',
  Processing = 'PROCESSING',
  Completed = 'COMPLETED',
  Failed = 'FAILED'
}

/**
 * Log levels for application logging
 */
export enum LogLevel {
  DEBUG = 'DEBUG',
  INFO = 'INFO',
  WARNING = 'WARNING',
  ERROR = 'ERROR',
  CRITICAL = 'CRITICAL'
}

/**
 * Type alias for a function that validates an entity
 */
export type Validator<T> = (entity: T) => boolean;

/**
 * Type alias for a callback function that processes results
 */
export type ResultCallback<T> = (error: Error | null, result: T | null) => void;

// Generic type variable
export type Id<T> = T extends { id: infer U } ? U : never;

// Union type
export type StringOrNumber = string | number;

// Intersection type
export type ConfigWithDefaults = AppConfig & { initialized: boolean };

// Constants
// =========

/**
 * Default application configuration values
 */
export const DEFAULT_CONFIG: AppConfig = Object.freeze({
  apiUrl: 'https://api.example.com/v1',
  maxRetries: 3,
  timeoutMs: 5000,
  features: {
    enableLogging: true,
    darkMode: false,
    experimentalFeatures: false
  }
});

// Classes and Decorators
// ======================

/**
 * Simple logger class
 */
export class Logger {
  private prefix: string;
  
  constructor(prefix: string) {
    this.prefix = prefix;
  }
  
  /**
   * Log a message with the specified level
   */
  public log(level: LogLevel, message: string, data?: any): void {
    const timestamp = new Date().toISOString();
    const logMessage = `[${timestamp}] [${level}] ${this.prefix}: ${message}`;
    
    switch (level) {
      case LogLevel.DEBUG:
        console.debug(logMessage);
        break;
      case LogLevel.INFO:
        console.log(logMessage);
        break;
      case LogLevel.WARNING:
        console.warn(logMessage);
        break;
      case LogLevel.ERROR:
        console.error(logMessage);
        if (data) console.error(data);
        break;
      case LogLevel.CRITICAL:
        console.error(`!!! CRITICAL !!! ${logMessage}`);
        if (data) console.error(data);
        break;
    }
  }
  
  public debug(message: string, data?: any): void {
    this.log(LogLevel.DEBUG, message, data);
  }
  
  public info(message: string, data?: any): void {
    this.log(LogLevel.INFO, message, data);
  }
  
  public warn(message: string, data?: any): void {
    this.log(LogLevel.WARNING, message, data);
  }
  
  public error(message: string, data?: any): void {
    this.log(LogLevel.ERROR, message, data);
  }
  
  public critical(message: string, data?: any): void {
    this.log(LogLevel.CRITICAL, message, data);
  }
}

/**
 * Base serializable entity interface
 */
export interface ISerializable<T> {
  /** Convert entity to plain object */
  toJSON(): T;
  /** Validate entity state */
  validate(): boolean;
}

/**
 * Generic service interface for CRUD operations
 */
export interface IEntityService<T, TId> {
  /** Find entity by id */
  findById(id: TId): Promise<T | null>;
  /** Create a new entity */
  create(entity: Omit<T, 'id'>): Promise<T>;
  /** Update an existing entity */
  update(id: TId, entity: Partial<T>): Promise<T>;
  /** Delete an entity */
  delete(id: TId): Promise<boolean>;
}

/**
 * Base error class for application-specific errors
 */
export abstract class ApplicationError extends Error {
  public readonly timestamp: Date;
  
  constructor(message: string) {
    super(message);
    this.name = this.constructor.name;
    this.timestamp = new Date();
    
    // Properly maintain prototype chain for ES5
    Object.setPrototypeOf(this, ApplicationError.prototype);
  }
  
  /**
   * Get a formatted error message with timestamp
   */
  public getFormattedMessage(): string {
    return `[${this.timestamp.toISOString()}] ${this.name}: ${this.message}`;
  }
}

/**
 * Validation error for invalid entity states
 */
export class ValidationError extends ApplicationError {
  constructor(public readonly field: string, message: string) {
    super(`Validation error for ${field}: ${message}`);
    
    // Properly maintain prototype chain for ES5
    Object.setPrototypeOf(this, ValidationError.prototype);
  }
}

/**
 * Base entity class that implements serialization
 */
export abstract class Entity<T> implements ISerializable<T> {
  /** Unique identifier */
  public id: string;
  private _createdAt: Date = new Date();
  
  constructor(id: string) {
    this.id = id;
  }
  
  /** Get creation date */
  get createdAt(): Date {
    return new Date(this._createdAt.getTime());
  }
  
  /**
   * Convert to plain object for serialization
   */
  public abstract toJSON(): T;
  
  /**
   * Validate entity state
   */
  public abstract validate(): boolean;
  
  /**
   * Create a deep clone of this entity
   */
  public abstract clone(): Entity<T>;
}

/**
 * Person class implementing Entity
 */
export class Person extends Entity<PersonData> {
  private _firstName: string;
  private _lastName: string;
  private _email?: string;
  private _birthDate?: Date;
  private _addresses: Address[] = [];
  private _metadata: Map<string, unknown> = new Map();
  
  /**
   * Create a new Person instance
   * 
   * @param id - Unique identifier
   * @param firstName - Person's first name
   * @param lastName - Person's last name
   * @param options - Additional person data
   */
  constructor(
    id: string,
    firstName: string,
    lastName: string,
    options?: {
      email?: string;
      birthDate?: Date;
      addresses?: Address[];
    }
  ) {
    super(id);
    
    if (!firstName || firstName.trim() === '') {
      throw new ValidationError('firstName', 'First name cannot be empty');
    }
    
    if (!lastName || lastName.trim() === '') {
      throw new ValidationError('lastName', 'Last name cannot be empty');
    }
    
    this._firstName = firstName;
    this._lastName = lastName;
    
    if (options) {
      if (options.email) {
        if (!this.isValidEmail(options.email)) {
          throw new ValidationError('email', 'Invalid email format');
        }
        this._email = options.email;
      }
      
      if (options.birthDate) {
        if (options.birthDate > new Date()) {
          throw new ValidationError('birthDate', 'Birth date cannot be in the future');
        }
        this._birthDate = options.birthDate;
      }
      
      if (options.addresses) {
        options.addresses.forEach(address => this.addAddress(address));
      }
    }
  }
  
  /** Get person's first name */
  get firstName(): string {
    return this._firstName;
  }
  
  /** Set person's first name */
  set firstName(value: string) {
    if (!value || value.trim() === '') {
      throw new ValidationError('firstName', 'First name cannot be empty');
    }
    this._firstName = value;
  }
  
  /** Get person's last name */
  get lastName(): string {
    return this._lastName;
  }
  
  /** Set person's last name */
  set lastName(value: string) {
    if (!value || value.trim() === '') {
      throw new ValidationError('lastName', 'Last name cannot be empty');
    }
    this._lastName = value;
  }
  
  /** Get person's full name */
  get fullName(): string {
    return `${this._firstName} ${this._lastName}`;
  }
  
  /** Get person's email */
  get email(): string | undefined {
    return this._email;
  }
  
  /** Set person's email */
  set email(value: string | undefined) {
    if (value && !this.isValidEmail(value)) {
      throw new ValidationError('email', 'Invalid email format');
    }
    this._email = value;
  }
  
  /** Get person's birth date */
  get birthDate(): Date | undefined {
    return this._birthDate ? new Date(this._birthDate.getTime()) : undefined;
  }
  
  /** Set person's birth date */
  set birthDate(value: Date | undefined) {
    if (value && value > new Date()) {
      throw new ValidationError('birthDate', 'Birth date cannot be in the future');
    }
    this._birthDate = value ? new Date(value.getTime()) : undefined;
  }
  
  /** Get person's age based on birth date */
  get age(): number | undefined {
    if (!this._birthDate) return undefined;
    
    const today = new Date();
    let age = today.getFullYear() - this._birthDate.getFullYear();
    const m = today.getMonth() - this._birthDate.getMonth();
    
    if (m < 0 || (m === 0 && today.getDate() < this._birthDate.getDate())) {
      age--;
    }
    
    return age;
  }
  
  /** Get person's addresses */
  get addresses(): ReadonlyArray<Address> {
    return [...this._addresses];
  }
  
  /**
   * Get the primary address if one exists
   */
  get primaryAddress(): Address | undefined {
    return this._addresses.find(address => address.isPrimary);
  }
  
  /**
   * Add a new address
   * 
   * @param address - Address to add
   * @returns The number of addresses after addition
   */
  public addAddress(address: Address): number {
    // If this is marked as primary, clear other primary flags
    if (address.isPrimary) {
      this._addresses.forEach(a => a.isPrimary = false);
    }
    
    this._addresses.push({ ...address });
    return this._addresses.length;
  }
  
  /**
   * Remove an address by index
   * 
   * @param index - Index of address to remove
   * @returns true if address was removed, false otherwise
   */
  public removeAddress(index: number): boolean {
    if (index < 0 || index >= this._addresses.length) {
      return false;
    }
    
    this._addresses.splice(index, 1);
    return true;
  }
  
  /**
   * Set metadata value
   * 
   * @param key - Metadata key
   * @param value - Metadata value
   */
  public setMetadata(key: string, value: unknown): void {
    this._metadata.set(key, value);
  }
  
  /**
   * Get metadata value
   * 
   * @param key - Metadata key
   * @returns The metadata value or undefined if not found
   */
  public getMetadata<T>(key: string): T | undefined {
    return this._metadata.get(key) as T | undefined;
  }
  
  /**
   * Remove metadata value
   * 
   * @param key - Metadata key
   * @returns true if metadata was removed, false otherwise
   */
  public removeMetadata(key: string): boolean {
    return this._metadata.delete(key);
  }
  
  /**
   * Validate email format
   * 
   * @param email - Email to validate
   * @returns true if email is valid, false otherwise
   */
  private isValidEmail(email: string): boolean {
    // Simple email validation regex
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  }
  
  /**
   * Calculate complexity score based on person data completeness
   * This method has intentionally high cyclomatic complexity
   * 
   * @returns The complexity score from 0-100
   */
  public calculateComplexityScore(): number {
    let score = 0;
    
    // Basic info - 50 points
    if (this._firstName && this._firstName.length > 0) score += 25;
    if (this._lastName && this._lastName.length > 0) score += 25;
    
    // Email - 20 points
    if (this._email) {
      if (this._email.includes('@gmail.com')) {
        score += 15;
      } else if (this._email.includes('@outlook.com')) {
        score += 17;
      } else if (this._email.includes('@company.com')) {
        score += 20;
      } else {
        score += 10;
      }
    }
    
    // Birth date - 10 points
    if (this._birthDate) {
      const age = this.age;
      if (age !== undefined) {
        if (age < 18) {
          score += 5;
        } else if (age < 30) {
          score += 7;
        } else if (age < 50) {
          score += 8;
        } else if (age < 70) {
          score += 9;
        } else {
          score += 10;
        }
      }
    }
    
    // Addresses - 20 points max
    if (this._addresses.length > 0) {
      const primaryAddresses = this._addresses.filter(a => a.isPrimary);
      
      // Has primary address
      if (primaryAddresses.length > 0) {
        score += 5;
        
        // Check primary address country
        const primaryAddress = primaryAddresses[0];
        if (primaryAddress.country === 'USA') {
          score += 5;
          
          // Check state for USA addresses
          if (['CA', 'NY', 'TX'].includes(primaryAddress.state)) {
            score += 2;
          } else if (['FL', 'WA', 'MA'].includes(primaryAddress.state)) {
            score += 3;
          } else {
            score += 1;
          }
        } else if (['Canada', 'UK', 'Australia'].includes(primaryAddress.country)) {
          score += 4;
        } else {
          score += 3;
        }
      }
      
      // Additional points for number of addresses
      if (this._addresses.length === 1) {
        score += 5;
      } else if (this._addresses.length === 2) {
        score += 7;
      } else {
        score += 10;
      }
    }
    
    return Math.min(100, score);
  }
  
  /**
   * Convert to plain object for serialization
   */
  public toJSON(): PersonData {
    return {
      id: this.id,
      firstName: this._firstName,
      lastName: this._lastName,
      email: this._email,
      birthDate: this._birthDate,
      addresses: [...this._addresses],
      metadata: Object.fromEntries(this._metadata)
    };
  }
  
  /**
   * Create a Person from plain data
   * 
   * @param data - Person data
   * @returns New Person instance
   */
  public static fromJSON(data: PersonData): Person {
    const person = new Person(
      data.id,
      data.firstName,
      data.lastName,
      {
        email: data.email,
        birthDate: data.birthDate
      }
    );
    
    // Add addresses if available
    if (data.addresses) {
      data.addresses.forEach(address => person.addAddress(address));
    }
    
    // Add metadata if available
    if (data.metadata) {
      for (const [key, value] of Object.entries(data.metadata)) {
        person.setMetadata(key, value);
      }
    }
    
    return person;
  }
  
  /**
   * Validate person state
   */
  public validate(): boolean {
    // First name and last name are required
    if (!this._firstName || this._firstName.trim() === '') {
      return false;
    }
    
    if (!this._lastName || this._lastName.trim() === '') {
      return false;
    }
    
    // Email must be valid if provided
    if (this._email && !this.isValidEmail(this._email)) {
      return false;
    }
    
    // Birth date must not be in the future
    if (this._birthDate && this._birthDate > new Date()) {
      return false;
    }
    
    return true;
  }
  
  /**
   * Create a deep clone of this person
   */
  public clone(): Person {
    const person = new Person(
      this.id,
      this._firstName,
      this._lastName,
      {
        email: this._email,
        birthDate: this._birthDate ? new Date(this._birthDate.getTime()) : undefined
      }
    );
    
    // Clone addresses
    this._addresses.forEach(address => person.addAddress({ ...address }));
    
    // Clone metadata
    for (const [key, value] of this._metadata.entries()) {
      person.setMetadata(key, value);
    }
    
    return person;
  }
}

/**
 * Employee class extending Person with additional work-related properties
 */
export class Employee extends Person {
  private _employeeId: string;
  private _department: string;
  private _position: string;
  private _salary: number;
  private _hireDate: Date;
  private _isActive: boolean = true;
  
  /**
   * Create a new Employee instance
   * 
   * @param id - Unique identifier
   * @param firstName - Employee's first name
   * @param lastName - Employee's last name
   * @param employeeId - Employee ID number
   * @param options - Additional employee data
   */
  constructor(
    id: string,
    firstName: string,
    lastName: string,
    employeeId: string,
    options: {
      department: string;
      position: string;
      salary: number;
      hireDate: Date;
      email?: string;
      birthDate?: Date;
      addresses?: Address[];
    }
  ) {
    super(id, firstName, lastName, options);
    
    if (!employeeId || employeeId.trim() === '') {
      throw new ValidationError('employeeId', 'Employee ID cannot be empty');
    }
    
    if (!options.department || options.department.trim() === '') {
      throw new ValidationError('department', 'Department cannot be empty');
    }
    
    if (!options.position || options.position.trim() === '') {
      throw new ValidationError('position', 'Position cannot be empty');
    }
    
    if (options.salary < 0) {
      throw new ValidationError('salary', 'Salary cannot be negative');
    }
    
    if (options.hireDate > new Date()) {
      throw new ValidationError('hireDate', 'Hire date cannot be in the future');
    }
    
    this._employeeId = employeeId;
    this._department = options.department;
    this._position = options.position;
    this._salary = options.salary;
    this._hireDate = new Date(options.hireDate.getTime());
  }
  
  /** Get employee ID */
  get employeeId(): string {
    return this._employeeId;
  }
  
  /** Get department */
  get department(): string {
    return this._department;
  }
  
  /** Set department */
  set department(value: string) {
    if (!value || value.trim() === '') {
      throw new ValidationError('department', 'Department cannot be empty');
    }
    this._department = value;
  }
  
  /** Get position */
  get position(): string {
    return this._position;
  }
  
  /** Set position */
  set position(value: string) {
    if (!value || value.trim() === '') {
      throw new ValidationError('position', 'Position cannot be empty');
    }
    this._position = value;
  }
  
  /** Get salary */
  get salary(): number {
    return this._salary;
  }
  
  /** Set salary */
  set salary(value: number) {
    if (value < 0) {
      throw new ValidationError('salary', 'Salary cannot be negative');
    }
    this._salary = value;
  }
  
  /** Get hire date */
  get hireDate(): Date {
    return new Date(this._hireDate.getTime());
  }
  
  /** Get years of service */
  get yearsOfService(): number {
    const today = new Date();
    let years = today.getFullYear() - this._hireDate.getFullYear();
    const m = today.getMonth() - this._hireDate.getMonth();
    
    if (m < 0 || (m === 0 && today.getDate() < this._hireDate.getDate())) {
      years--;
    }
    
    return years;
  }
  
  /** Get active status */
  get isActive(): boolean {
    return this._isActive;
  }
  
  /** Set active status */
  set isActive(value: boolean) {
    this._isActive = value;
  }
  
  /**
   * Calculate years of service with decimal precision
   * 
   * @returns Years of service with decimal precision
   */
  public calculateYearsOfService(): number {
    const today = new Date();
    const hireDate = this._hireDate;
    
    // Calculate the time difference in milliseconds
    const diffTime = Math.abs(today.getTime() - hireDate.getTime());
    
    // Convert milliseconds to years (approximate)
    const diffYears = diffTime / (1000 * 60 * 60 * 24 * 365.25);
    
    return diffYears;
  }
  
  /**
   * Calculate salary adjustment based on performance and market rate
   * 
   * @param performanceRating - Performance rating (1-10)
   * @param marketAdjustment - Market adjustment percentage
   * @returns New salary
   */
  public calculateSalaryAdjustment(performanceRating: number, marketAdjustment: number): number {
    if (performanceRating < 1 || performanceRating > 10) {
      throw new ValidationError('performanceRating', 'Must be between 1 and 10');
    }
    
    // Start with market adjustment
    let adjustmentPercentage = marketAdjustment / 100;
    
    // Add performance-based adjustment
    if (performanceRating < 3) {
      // Below expectations - minimal or no increase
      adjustmentPercentage += 0.00;
    } else if (performanceRating < 5) {
      // Meeting some expectations
      adjustmentPercentage += 0.02;
    } else if (performanceRating < 7) {
      // Meeting expectations
      adjustmentPercentage += 0.03;
    } else if (performanceRating < 9) {
      // Exceeding expectations
      adjustmentPercentage += 0.05;
    } else {
      // Outstanding performance
      adjustmentPercentage += 0.08;
    }
    
    // Tenure adjustments
    const years = this.calculateYearsOfService();
    if (years < 1) {
      // New employees get standard adjustment
      adjustmentPercentage += 0.00;
    } else if (years < 3) {
      // Early career growth
      adjustmentPercentage += 0.01;
    } else if (years < 5) {
      // Mid-term employees
      adjustmentPercentage += 0.02;
    } else if (years < 10) {
      // Experienced employees
      adjustmentPercentage += 0.03;
    } else {
      // Long-term employees
      adjustmentPercentage += 0.04;
    }
    
    // Position-based adjustments
    if (this._position.includes('Senior')) {
      adjustmentPercentage += 0.01;
    } else if (this._position.includes('Lead')) {
      adjustmentPercentage += 0.02;
    } else if (this._position.includes('Manager')) {
      adjustmentPercentage += 0.03;
    } else if (this._position.includes('Director')) {
      adjustmentPercentage += 0.04;
    } else if (this._position.includes('VP') || this._position.includes('Chief')) {
      adjustmentPercentage += 0.05;
    }
    
    // Calculate new salary
    const newSalary = this._salary * (1 + adjustmentPercentage);
    
    return Math.round(newSalary * 100) / 100; // Round to two decimal places
  }
  
  /**
   * Calculate bonus based on salary and years of service
   * 
   * @param performanceMultiplier - Optional performance multiplier (0-2, default: 1)
   * @returns The calculated bonus amount
   */
  public calculateBonus(performanceMultiplier: number = 1): number {
    // Input validation
    if (performanceMultiplier < 0 || performanceMultiplier > 2) {
      throw new ValidationError('performanceMultiplier', 'Must be between 0 and 2');
    }
    
    // Base bonus is 5% of salary per year of service, max 25%
    const basePercentage = Math.min(0.05 * this.yearsOfService, 0.25);
    const baseBonus = this._salary * basePercentage;
    
    // Apply performance multiplier
    const finalBonus = baseBonus * performanceMultiplier;
    
    // Cap bonus at 50% of salary
    return Math.min(finalBonus, this._salary * 0.5);
  }
  
  /**
   * Convert to plain object for serialization
   */
  public toJSON(): PersonData & {
    employeeId: string;
    department: string;
    position: string;
    salary: number;
    hireDate: Date;
    isActive: boolean;
    yearsOfService: number;
  } {
    const baseData = super.toJSON();
    
    return {
      ...baseData,
      employeeId: this._employeeId,
      department: this._department,
      position: this._position,
      salary: this._salary,
      hireDate: this._hireDate,
      isActive: this._isActive,
      yearsOfService: this.yearsOfService
    };
  }
  
  /**
   * Create an Employee from plain data
   * 
   * @param data - Employee data
   * @returns New Employee instance
   */
  public static fromJSON(data: ReturnType<Employee['toJSON']>): Employee {
    const employee = new Employee(
      data.id,
      data.firstName,
      data.lastName,
      data.employeeId,
      {
        department: data.department,
        position: data.position,
        salary: data.salary,
        hireDate: data.hireDate,
        email: data.email,
        birthDate: data.birthDate
      }
    );
    
    employee.isActive = data.isActive;
    
    // Add addresses if available
    if (data.addresses) {
      data.addresses.forEach(address => employee.addAddress(address));
    }
    
    // Add metadata if available
    if (data.metadata) {
      for (const [key, value] of Object.entries(data.metadata)) {
        employee.setMetadata(key, value);
      }
    }
    
    return employee;
  }
  
  /**
   * Validate employee state
   */
  public validate(): boolean {
    // First validate base Person properties
    if (!super.validate()) {
      return false;
    }
    
    // Employee ID is required
    if (!this._employeeId || this._employeeId.trim() === '') {
      return false;
    }
    
    // Department is required
    if (!this._department || this._department.trim() === '') {
      return false;
    }
    
    // Position is required
    if (!this._position || this._position.trim() === '') {
      return false;
    }
    
    // Salary must be positive
    if (this._salary < 0) {
      return false;
    }
    
    // Hire date must be in the past
    if (this._hireDate > new Date()) {
      return false;
    }
    
    return true;
  }
  
  /**
   * Create a deep clone of this employee
   */
  public clone(): Employee {
    const employee = new Employee(
      this.id,
      this.firstName,
      this.lastName,
      this._employeeId,
      {
        department: this._department,
        position: this._position,
        salary: this._salary,
        hireDate: new Date(this._hireDate.getTime()),
        email: this.email,
        birthDate: this.birthDate ? new Date(this.birthDate.getTime()) : undefined
      }
    );
    
    employee.isActive = this._isActive;
    
    // Clone addresses
    this.addresses.forEach(address => employee.addAddress({ ...address }));
    
    // Clone metadata
    for (const [key, value] of Object.entries(this.toJSON().metadata || {})) {
      employee.setMetadata(key, value);
    }
    
    return employee;
  }
}

/**
 * Service implementation for Person entities
 */
export class PersonService implements IEntityService<Person, string> {
  private _persons: Map<string, Person> = new Map();
  
  /**
   * Find a person by ID
   * 
   * @param id - Person ID
   * @returns Promise resolving to Person or null if not found
   */
  public async findById(id: string): Promise<Person | null> {
    const person = this._persons.get(id);
    return person ? Promise.resolve(person.clone()) : Promise.resolve(null);
  }
  
  /**
   * Create a new person
   * 
   * @param entity - Person data without ID
   * @returns Promise resolving to created Person
   */
  public async create(entity: Omit<PersonData, 'id'>): Promise<Person> {
    // Generate a new ID
    const id = this.generateId();
    
    // Create person with the data
    const person = new Person(
      id,
      entity.firstName,
      entity.lastName,
      {
        email: entity.email,
        birthDate: entity.birthDate
      }
    );
    
    // Add addresses if available
    if (entity.addresses) {
      entity.addresses.forEach(address => person.addAddress(address));
    }
    
    // Add metadata if available
    if (entity.metadata) {
      for (const [key, value] of Object.entries(entity.metadata)) {
        person.setMetadata(key, value);
      }
    }
    
    // Validate before saving
    if (!person.validate()) {
      throw new ValidationError('person', 'Invalid person data');
    }
    
    // Save to internal storage
    this._persons.set(id, person);
    
    return Promise.resolve(person.clone());
  }
  
  /**
   * Update an existing person
   * 
   * @param id - Person ID
   * @param entity - Partial Person data to update
   * @returns Promise resolving to updated Person
   */
  public async update(id: string, entity: Partial<PersonData>): Promise<Person> {
    const existingPerson = this._persons.get(id);
    
    if (!existingPerson) {
      throw new Error(`Person with ID ${id} not found`);
    }
    
    // Clone the person to avoid direct modifications
    const person = existingPerson.clone();
    
    // Update fields if provided
    if (entity.firstName !== undefined) {
      person.firstName = entity.firstName;
    }
    
    if (entity.lastName !== undefined) {
      person.lastName = entity.lastName;
    }
    
    if (entity.email !== undefined) {
      person.email = entity.email;
    }
    
    if (entity.birthDate !== undefined) {
      person.birthDate = entity.birthDate;
    }
    
    // Update addresses if provided
    if (entity.addresses) {
      // Remove all existing addresses
      while (person.addresses.length > 0) {
        person.removeAddress(0);
      }
      
      // Add new addresses
      entity.addresses.forEach(address => person.addAddress(address));
    }
    
    // Update metadata if provided
    if (entity.metadata) {
      for (const [key, value] of Object.entries(entity.metadata)) {
        person.setMetadata(key, value);
      }
    }
    
    // Validate after update
    if (!person.validate()) {
      throw new ValidationError('person', 'Invalid person data after update');
    }
    
    // Save the updated person
    this._persons.set(id, person);
    
    return Promise.resolve(person.clone());
  }
  
  /**
   * Delete a person
   * 
   * @param id - Person ID
   * @returns Promise resolving to true if deleted, false if not found
   */
  public async delete(id: string): Promise<boolean> {
    return Promise.resolve(this._persons.delete(id));
  }
  
  /**
   * Find persons by criteria
   * 
   * @param criteria - Search criteria
   * @returns Promise resolving to array of matching Persons
   */
  public async find(criteria: {
    firstName?: string;
    lastName?: string;
    email?: string;
    minAge?: number;
    maxAge?: number;
  }): Promise<Person[]> {
    const results: Person[] = [];
    
    for (const person of this._persons.values()) {
      let match = true;
      
      if (criteria.firstName && !person.firstName.toLowerCase().includes(criteria.firstName.toLowerCase())) {
        match = false;
      }
      
      if (criteria.lastName && !person.lastName.toLowerCase().includes(criteria.lastName.toLowerCase())) {
        match = false;
      }
      
      if (criteria.email && (!person.email || person.email !== criteria.email)) {
        match = false;
      }
      
      if (criteria.minAge !== undefined && (person.age === undefined || person.age < criteria.minAge)) {
        match = false;
      }
      
      if (criteria.maxAge !== undefined && (person.age === undefined || person.age > criteria.maxAge)) {
        match = false;
      }
      
      if (match) {
        results.push(person.clone());
      }
    }
    
    return Promise.resolve(results);
  }
  
  /**
   * Calculate age statistics for all persons
   * 
   * @returns Statistics object with age information
   */
  public async calculateAgeStatistics(): Promise<{
    count: number;
    avgAge: number;
    oldestAge: number;
    youngestAge: number;
    ageGroups: Record<string, number>;
  }> {
    const stats = {
      count: 0,
      avgAge: 0,
      oldestAge: 0,
      youngestAge: Infinity,
      ageGroups: {
        under18: 0,
        age18to24: 0,
        age25to39: 0,
        age40to64: 0,
        age65plus: 0,
        unknown: 0
      }
    };
    
    let totalAge = 0;
    let personsWithAge = 0;
    
    for (const person of this._persons.values()) {
      stats.count++;
      
      if (person.age !== undefined) {
        personsWithAge++;
        totalAge += person.age;
        
        // Track oldest and youngest
        stats.oldestAge = Math.max(stats.oldestAge, person.age);
        stats.youngestAge = Math.min(stats.youngestAge, person.age);
        
        // Group by age range
        if (person.age < 18) {
          stats.ageGroups.under18++;
        } else if (person.age < 25) {
          stats.ageGroups.age18to24++;
        } else if (person.age < 40) {
          stats.ageGroups.age25to39++;
        } else if (person.age < 65) {
          stats.ageGroups.age40to64++;
        } else {
          stats.ageGroups.age65plus++;
        }
      } else {
        stats.ageGroups.unknown++;
      }
    }
    
    // Calculate average age
    stats.avgAge = personsWithAge > 0 ? totalAge / personsWithAge : 0;
    stats.youngestAge = stats.youngestAge === Infinity ? 0 : stats.youngestAge;
    
    return Promise.resolve(stats);
  }
  
  /**
   * Generate a unique ID
   * 
   * @returns A unique ID string
   */
  private generateId(): string {
    return `person-${Date.now().toString(36)}-${Math.random().toString(36).substr(2, 5)}`;
  }
}

// Utility Functions
// ================

/**
 * Format a date as a string
 * 
 * @param date - Date to format
 * @param format - Format string (default: 'yyyy-MM-dd')
 * @returns Formatted date string
 */
export function formatDate(date: Date, format: string = 'yyyy-MM-dd'): string {
  if (!date) return '';
  
  // Simple date formatter with basic format codes
  const formatMap: Record<string, () => string | number> = {
    yyyy: () => date.getFullYear(),
    MM: () => (date.getMonth() + 1).toString().padStart(2, '0'),
    dd: () => date.getDate().toString().padStart(2, '0'),
    HH: () => date.getHours().toString().padStart(2, '0'),
    mm: () => date.getMinutes().toString().padStart(2, '0'),
    ss: () => date.getSeconds().toString().padStart(2, '0'),
  };
  
  let result = format;
  
  // Replace each format code with its value
  for (const [code, fn] of Object.entries(formatMap)) {
    result = result.replace(code, fn().toString());
  }
  
  return result;
}

/**
 * Deep clone an object
 * 
 * @param obj - Object to clone
 * @returns Deep clone of the object
 */
export function deepClone<T>(obj: T): T {
  if (obj === null || typeof obj !== 'object') {
    return obj;
  }
  
  if (obj instanceof Date) {
    return new Date(obj.getTime()) as unknown as T;
  }
  
  if (Array.isArray(obj)) {
    return obj.map(item => deepClone(item)) as unknown as T;
  }
  
  if (obj instanceof Map) {
    const clone = new Map();
    for (const [key, value] of (obj as Map<any, any>).entries()) {
      clone.set(deepClone(key), deepClone(value));
    }
    return clone as unknown as T;
  }
  
  if (obj instanceof Set) {
    const clone = new Set();
    for (const value of (obj as Set<any>).values()) {
      clone.add(deepClone(value));
    }
    return clone as unknown as T;
  }
  
  const clone: Record<string, any> = {};
  for (const [key, value] of Object.entries(obj as Record<string, any>)) {
    clone[key] = deepClone(value);
  }
  
  return clone as T;
}

/**
 * Asynchronously wait for a specified time
 * 
 * @param ms - Time to wait in milliseconds
 * @returns Promise that resolves after the specified time
 */
export function delay(ms: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms));
}

/**
 * Retry a function multiple times until it succeeds
 * 
 * @param fn - Function to retry
 * @param retries - Maximum number of retries
 * @param delayMs - Delay between retries in milliseconds
 * @returns Promise resolving to the function's result
 */
export async function retry<T>(
  fn: () => Promise<T>,
  retries: number = 3,
  delayMs: number = 1000
): Promise<T> {
  let lastError: any;
  
  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      return await fn();
    } catch (err) {
      lastError = err;
      
      if (attempt < retries) {
        await delay(delayMs);
      }
    }
  }
  
  throw lastError;
}

/**
 * Simple repository pattern implementation
 */
export class Repository<T extends { id: string }> {
  private items: Map<string, T> = new Map();
  
  /**
   * Add an item to the repository
   * 
   * @param item - Item to add
   * @returns The item's ID
   */
  public add(item: T): string {
    this.items.set(item.id, item);
    return item.id;
  }
  
  /**
   * Get an item by ID
   * 
   * @param id - Item ID
   * @returns The item or undefined if not found
   */
  public get(id: string): T | undefined {
    return this.items.get(id);
  }
  
  /**
   * Update an item
   * 
   * @param id - Item ID
   * @param item - Updated item
   * @returns true if updated, false if not found
   */
  public update(id: string, item: T): boolean {
    if (!this.items.has(id)) {
      return false;
    }
    
    this.items.set(id, item);
    return true;
  }
  
  /**
   * Remove an item
   * 
   * @param id - Item ID
   * @returns true if removed, false if not found
   */
  public remove(id: string): boolean {
    return this.items.delete(id);
  }
  
  /**
   * Get all items
   * 
   * @returns Array of all items
   */
  public getAll(): T[] {
    return Array.from(this.items.values());
  }
  
  /**
   * Find items matching a predicate
   * 
   * @param predicate - Function to test each item
   * @returns Array of matching items
   */
  public find(predicate: (item: T) => boolean): T[] {
    return this.getAll().filter(predicate);
  }
}

// Main Function
// ============

/**
 * Main entry point to demonstrate all features
 */
export async function main(): Promise<void> {
  // Create a logger
  const logger = new Logger('Main');
  logger.info('Starting TypeScript demo');
  
  try {
    // Create a person service
    const personService = new PersonService();
    
    // Create a person
    const person = await personService.create({
      firstName: 'John',
      lastName: 'Doe',
      email: 'john.doe@example.com',
      birthDate: new Date(1980, 0, 1),
      addresses: [
        {
          street: '123 Main St',
          city: 'Seattle',
          state: 'WA',
          zipCode: '98101',
          country: 'USA',
          isPrimary: true
        }
      ],
      metadata: {
        tags: ['customer', 'vip'],
        notes: 'Preferred customer'
      }
    });
    
    logger.info('Created person', person.toJSON());
    
    // Update the person
    await personService.update(person.id, {
      email: 'john.updated@example.com',
      addresses: [
        {
          street: '456 Market St',
          city: 'San Francisco',
          state: 'CA',
          zipCode: '94103',
          country: 'USA',
          isPrimary: true
        },
        {
          street: '789 Broadway',
          city: 'New York',
          state: 'NY',
          zipCode: '10012',
          country: 'USA',
          isPrimary: false
        }
      ]
    });
    
    // Find the updated person
    const updated = await personService.findById(person.id);
    if (updated) {
      logger.info('Updated person', updated.toJSON());
      logger.info(`Complexity score: ${updated.calculateComplexityScore()}`);
    }
    
    // Create employees
    const employee1 = new Employee(
      'emp-001',
      'Jane',
      'Smith',
      'E12345',
      {
        department: 'Engineering',
        position: 'Senior Developer',
        salary: 120000,
        hireDate: new Date(2018, 3, 15),
        email: 'jane.smith@example.com',
        birthDate: new Date(1985, 6, 20)
      }
    );
    
    employee1.addAddress({
      street: '555 Technology Dr',
      city: 'Mountain View',
      state: 'CA',
      zipCode: '94043',
      country: 'USA',
      isPrimary: true
    });
    
    const employee2 = new Employee(
      'emp-002',
      'Bob',
      'Johnson',
      'E67890',
      {
        department: 'Sales',
        position: 'Account Manager',
        salary: 110000,
        hireDate: new Date(2016, 8, 1),
        email: 'bob.johnson@example.com',
        birthDate: new Date(1979, 3, 10)
      }
    );
    
    // Add employees to service
    await personService.create({
      ...employee1.toJSON(),
      id: employee1.id
    } as any);
    
    await personService.create({
      ...employee2.toJSON(),
      id: employee2.id
    } as any);
    
    // Calculate some metrics
    logger.info('Employee 1 years of service', employee1.yearsOfService);
    logger.info('Employee 1 bonus', employee1.calculateBonus(1.5));
    logger.info('Employee 1 salary adjustment', 
      employee1.calculateSalaryAdjustment(8, 3.5));
    
    // Find by criteria
    const adults = await personService.find({ minAge: 18 });
    logger.info(`Found ${adults.length} adults`);
    
    // Calculate age statistics
    const ageStats = await personService.calculateAgeStatistics();
    logger.info('Age statistics', ageStats);
    
    // Demonstrate utilities
    logger.info('Formatted date', formatDate(new Date(), 'yyyy-MM-dd HH:mm:ss'));
    
    // Demonstrate async functionality with retry
    try {
      const result = await retry(async () => {
        // Simulate an API call that might fail
        logger.debug('Attempting operation...');
        if (Math.random() < 0.7) {
          throw new Error('Random failure');
        }
        return 'Success!';
      }, 5, 500);
      
      logger.info('Retry result', result);
    } catch (error) {
      logger.error('Retry failed', error);
    }
    
    // Demonstrate repository pattern
    const repo = new Repository<Person>();
    const john = new Person('person-1', 'John', 'Smith', {
      email: 'john.smith@example.com',
      birthDate: new Date(1990, 5, 15)
    });
    
    const jane = new Employee('person-2', 'Jane', 'Doe', 'E12345', {
      department: 'HR',
      position: 'Manager',
      salary: 95000,
      hireDate: new Date(2015, 2, 10)
    });
    
    repo.add(john);
    repo.add(jane);
    
    logger.info(`Repository has ${repo.getAll().length} items`);
    
  } catch (error) {
    logger.error('An error occurred', error);
  }
  
  logger.info('TypeScript demo completed');
}

// Export default for module systems
export default {
  Person,
  Employee,
  PersonService,
  ValidationError,
  formatDate,
  deepClone,
  retry,
  Repository,
  main
};

// Run main function if this is the entry point
if (typeof process !== 'undefined' && process.env.NODE_ENV === 'development') {
  main().catch(console.error);
}
