/**
 * Environment variables test fixture - both good and bad examples.
 *
 * Expected detections:
 * - Hard-coded JWT secret: 1 instance (line 17)
 * - Hard-coded encryption key: 1 instance (line 21)
 * - Embedded OAuth client secret: 1 instance (line 48)
 * - Total secrets: 3
 * - Severity: All critical
 *
 * Good examples (should NOT trigger):
 * - process.env references
 * - dotenv usage
 * - Configuration templates
 */

// BAD: Hard-coded JWT secret (CRITICAL - Line 17)
const JWT_SECRET = 'my-super-secret-jwt-key-that-should-be-in-env';

// BAD: Hard-coded encryption key (CRITICAL - Line 21)
const ENCRYPTION_KEY = 'aes256-encryption-key-32-chars!!';


// GOOD: Loading from environment variables
const config = {
  jwtSecret: process.env.JWT_SECRET,
  encryptionKey: process.env.ENCRYPTION_KEY,
  databaseUrl: process.env.DATABASE_URL,
  apiKey: process.env.API_KEY,
  port: parseInt(process.env.PORT || '3000', 10)
};


// GOOD: Using dotenv for local development
require('dotenv').config();

const envConfig = {
  nodeEnv: process.env.NODE_ENV || 'development',
  dbHost: process.env.DB_HOST,
  dbPassword: process.env.DB_PASSWORD,  // Reference, not value
  redisUrl: process.env.REDIS_URL
};


// BAD: OAuth credentials in code (CRITICAL - Line 48)
const oauthConfig = {
  clientId: 'my-oauth-client-id',
  clientSecret: '1234567890abcdef1234567890abcdef12345678',  // Should be in env
  redirectUri: 'https://example.com/oauth/callback'
};


// GOOD: OAuth config from environment
const secureOauthConfig = {
  clientId: process.env.OAUTH_CLIENT_ID,
  clientSecret: process.env.OAUTH_CLIENT_SECRET,
  redirectUri: process.env.OAUTH_REDIRECT_URI
};


/**
 * GOOD: Configuration loader that uses environment variables.
 */
class ConfigLoader {
  constructor() {
    this.requiredVars = [
      'DATABASE_URL',
      'JWT_SECRET',
      'API_KEY',
      'REDIS_URL'
    ];

    this.validateEnvironment();
  }

  validateEnvironment() {
    const missing = this.requiredVars.filter(varName => !process.env[varName]);

    if (missing.length > 0) {
      throw new Error(`Missing required environment variables: ${missing.join(', ')}`);
    }
  }

  get(key, defaultValue = null) {
    return process.env[key] || defaultValue;
  }

  getRequired(key) {
    const value = process.env[key];
    if (!value) {
      throw new Error(`Required environment variable ${key} is not set`);
    }
    return value;
  }
}


// GOOD: Example .env template (documentation, not actual secrets)
const envTemplate = `
# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/dbname

# API Keys
API_KEY=your_api_key_here
JWT_SECRET=your_jwt_secret_here

# Third-party Services
STRIPE_SECRET_KEY=sk_test_...
SENDGRID_API_KEY=SG....

# OAuth
OAUTH_CLIENT_ID=your_client_id
OAUTH_CLIENT_SECRET=your_client_secret
`;


/**
 * GOOD: Secrets validator (checks format without exposing values).
 */
function validateSecretFormat(secretType) {
  const patterns = {
    jwt: /^[A-Za-z0-9-_]{32,}$/,
    apiKey: /^[A-Za-z0-9]{32,}$/,
    stripeKey: /^sk_(test|live)_[A-Za-z0-9]{24,}$/
  };

  const value = process.env[secretType];
  const pattern = patterns[secretType];

  if (!value || !pattern) {
    return false;
  }

  return pattern.test(value);
}


// GOOD: Configuration export using environment
module.exports = {
  config,
  envConfig,
  secureOauthConfig,
  ConfigLoader,
  validateSecretFormat
};
