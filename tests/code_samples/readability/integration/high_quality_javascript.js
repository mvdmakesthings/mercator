/**
 * High-quality JavaScript code example for readability testing.
 *
 * This module demonstrates excellent code readability:
 * - Descriptive, well-named identifiers
 * - No TODO comments
 * - 100% template literal usage for string formatting
 * - Clean, professional documentation
 */

class UserAccountManager {
  /**
   * Manages user account operations with comprehensive validation.
   *
   * @param {Object} databaseConnection - Active database connection instance
   */
  constructor(databaseConnection) {
    this.databaseConnection = databaseConnection;
    this.activeUsers = [];
  }

  /**
   * Create a new user account with validation.
   *
   * @param {string} username - Unique username for the account
   * @param {string} emailAddress - Valid email address for notifications
   * @param {string} passwordHash - Hashed password for authentication
   * @returns {Object} Newly created user account object
   * @throws {Error} If validation fails
   */
  createUserAccount(username, emailAddress, passwordHash) {
    if (!this.validateUsername(username)) {
      throw new Error(`Invalid username: ${username}`);
    }

    if (!this.validateEmailAddress(emailAddress)) {
      throw new Error(`Invalid email: ${emailAddress}`);
    }

    const userAccount = {
      username: username,
      email: emailAddress,
      passwordHash: passwordHash,
    };

    this.activeUsers.push(userAccount);
    return userAccount;
  }

  /**
   * Validate username meets requirements.
   *
   * @param {string} username - Username to validate
   * @returns {boolean} True if valid, false otherwise
   */
  validateUsername(username) {
    return username.length >= 3 && /^[a-zA-Z0-9]+$/.test(username);
  }

  /**
   * Validate email address format.
   *
   * @param {string} emailAddress - Email to validate
   * @returns {boolean} True if valid, false otherwise
   */
  validateEmailAddress(emailAddress) {
    return emailAddress.includes("@") && emailAddress.includes(".");
  }
}

/**
 * Calculate total price with optional discount.
 *
 * @param {number[]} itemPrices - List of individual item prices
 * @param {number} discountRate - Discount percentage (0.0 to 1.0)
 * @returns {number} Final calculated price after discount
 */
function calculateUserTotalPrice(itemPrices, discountRate = 0.0) {
  const subtotal = itemPrices.reduce((sum, price) => sum + price, 0);
  const discountAmount = subtotal * discountRate;
  const finalPrice = subtotal - discountAmount;
  return finalPrice;
}

/**
 * Generate comprehensive user activity report.
 *
 * @param {Object} userData - Dictionary containing user information
 * @param {boolean} includeHistory - Whether to include activity history
 * @returns {string} Formatted report string
 */
function generateUserReport(userData, includeHistory = true) {
  const username = userData.username;
  const email = userData.email;
  const accountCreated = userData.createdAt || "Unknown";

  let report = `User Report for ${username}\n`;
  report += `Email: ${email}\n`;
  report += `Account Created: ${accountCreated}\n`;

  if (includeHistory) {
    const activityCount = (userData.activities || []).length;
    report += `Total Activities: ${activityCount}\n`;
  }

  return report;
}

module.exports = {
  UserAccountManager,
  calculateUserTotalPrice,
  generateUserReport,
};
