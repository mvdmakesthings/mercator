/**
 * Clean code test fixture with no secrets.
 *
 * Expected detections:
 * - Total secrets: 0
 *
 * This file demonstrates secure configuration practices:
 * - Environment variable usage
 * - Configuration templates
 * - Security documentation
 * - Placeholder values
 */

const crypto = require('crypto');


/**
 * GOOD: Secure configuration management.
 */
class SecureConfig {
  constructor() {
    // All sensitive values loaded from environment
    this.database = {
      host: process.env.DB_HOST || 'localhost',
      port: parseInt(process.env.DB_PORT || '5432', 10),
      name: process.env.DB_NAME || 'appdb',
      user: process.env.DB_USER || 'appuser',
      password: process.env.DB_PASSWORD  // From environment, not hard-coded
    };

    this.api = {
      key: process.env.API_KEY,
      secret: process.env.API_SECRET,
      endpoint: process.env.API_ENDPOINT || 'https://api.example.com'
    };

    this.auth = {
      jwtSecret: process.env.JWT_SECRET,
      sessionSecret: process.env.SESSION_SECRET,
      tokenExpiry: process.env.TOKEN_EXPIRY || '1h'
    };
  }

  validate() {
    const required = [
      'DB_PASSWORD',
      'API_KEY',
      'JWT_SECRET'
    ];

    const missing = required.filter(key => !process.env[key]);

    if (missing.length > 0) {
      throw new Error(`Missing required environment variables: ${missing.join(', ')}`);
    }
  }
}


/**
 * GOOD: JWT token utilities using environment-based secret.
 */
class TokenService {
  constructor() {
    this.secret = process.env.JWT_SECRET;

    if (!this.secret) {
      throw new Error('JWT_SECRET environment variable is required');
    }
  }

  generateToken(payload) {
    const jwt = require('jsonwebtoken');
    return jwt.sign(payload, this.secret, { expiresIn: '1h' });
  }

  verifyToken(token) {
    const jwt = require('jsonwebtoken');
    return jwt.verify(token, this.secret);
  }
}


/**
 * GOOD: Encryption utilities using environment-based key.
 */
class EncryptionService {
  constructor() {
    this.algorithm = 'aes-256-cbc';
    // Key loaded from environment, not hard-coded
    this.key = Buffer.from(process.env.ENCRYPTION_KEY || '', 'hex');

    if (this.key.length !== 32) {
      throw new Error('ENCRYPTION_KEY must be 32 bytes (64 hex characters)');
    }
  }

  encrypt(text) {
    const iv = crypto.randomBytes(16);
    const cipher = crypto.createCipheriv(this.algorithm, this.key, iv);

    let encrypted = cipher.update(text, 'utf8', 'hex');
    encrypted += cipher.final('hex');

    return iv.toString('hex') + ':' + encrypted;
  }

  decrypt(text) {
    const parts = text.split(':');
    const iv = Buffer.from(parts[0], 'hex');
    const encryptedText = parts[1];

    const decipher = crypto.createDecipheriv(this.algorithm, this.key, iv);

    let decrypted = decipher.update(encryptedText, 'hex', 'utf8');
    decrypted += decipher.final('utf8');

    return decrypted;
  }
}


/**
 * GOOD: Configuration template for documentation.
 */
const configTemplate = {
  database: {
    url: '${DATABASE_URL}',  // Placeholder, not actual secret
    password: '${DB_PASSWORD}'
  },
  api: {
    key: '${API_KEY}',
    secret: '${API_SECRET}'
  },
  auth: {
    jwtSecret: '${JWT_SECRET}',
    sessionSecret: '${SESSION_SECRET}'
  },
  thirdParty: {
    stripe: '${STRIPE_SECRET_KEY}',
    sendgrid: '${SENDGRID_API_KEY}',
    twilio: {
      sid: '${TWILIO_ACCOUNT_SID}',
      token: '${TWILIO_AUTH_TOKEN}'
    }
  }
};


/**
 * GOOD: Security documentation (no actual secrets).
 */
const securityGuidelines = {
  description: 'Security best practices for this application',

  secrets: {
    storage: 'All secrets must be stored in environment variables or a secrets manager',
    rotation: 'Rotate secrets every 90 days',
    access: 'Limit access to secrets to only necessary services'
  },

  patterns: {
    apiKey: /^[A-Za-z0-9]{32,64}$/,  // Pattern for validation, not actual key
    jwtSecret: /^[A-Za-z0-9-_]{32,}$/,
    password: /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d@$!%*#?&]{12,}$/
  },

  examples: {
    good: [
      'const apiKey = process.env.API_KEY;',
      'const secret = await secretsManager.getSecret("jwt-secret");',
      'dotenv.config();'
    ],
    bad: [
      'const apiKey = "hardcoded-key-12345";  // NEVER DO THIS',
      'const password = "admin123";  // NEVER DO THIS',
      'const token = "sk_live_abc123...";  // NEVER DO THIS'
    ]
  }
};


/**
 * GOOD: Example environment variable loader.
 */
function loadEnvironment(requiredVars = []) {
  // Load .env file for local development
  require('dotenv').config();

  // Validate required variables are present
  const missing = requiredVars.filter(varName => !process.env[varName]);

  if (missing.length > 0) {
    console.error('Missing required environment variables:', missing);
    process.exit(1);
  }

  return {
    nodeEnv: process.env.NODE_ENV || 'development',
    isDevelopment: process.env.NODE_ENV !== 'production',
    isProduction: process.env.NODE_ENV === 'production'
  };
}


module.exports = {
  SecureConfig,
  TokenService,
  EncryptionService,
  configTemplate,
  securityGuidelines,
  loadEnvironment
};
