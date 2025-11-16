/**
 * API keys test fixture.
 *
 * Expected detections:
 * - Stripe Secret Key: 1 instance (line 15)
 * - Stripe Publishable Key: 1 instance (line 19)
 * - Google API Key: 1 instance (line 23)
 * - SendGrid API Key: 1 instance (line 27)
 * - Twilio Account SID: 1 instance (line 31)
 * - Twilio Auth Token: 1 instance (line 32)
 * - Generic API Key: 1 instance (line 56)
 * - Total secrets: 7
 * - Severity: All critical
 */

// Stripe secret key (CRITICAL - Line 15)
const STRIPE_SECRET_KEY = 'sk_live_51AbCdEfGhIjKlMnOpQrStUvWxYz1234567890AbCdEfGhIjKlMnOpQrStUvWxYz';

// Stripe publishable key (CRITICAL - Line 19)
const STRIPE_PUBLISHABLE_KEY = 'pk_live_51AbCdEfGhIjKlMnOpQrStUvWxYz1234567890AbCdEfGhIjKlMnOpQrStUvWx';

// Google API key (CRITICAL - Line 23)
const GOOGLE_API_KEY = 'AIzaSyDaGmWKa4JsXZ-HjGw7ISLn_3namBGewQe';

// SendGrid API key (CRITICAL - Line 27)
const SENDGRID_API_KEY = 'SG.1234567890aBcDeFgHiJkLmNoPqRsTuVwXyZ.1234567890aBcDeFgHiJkLmNoPqRsTuVwXyZ1234567890';

// Twilio credentials (CRITICAL - Lines 31-32)
const TWILIO_ACCOUNT_SID = 'AC1234567890abcdef1234567890abcdef';
const TWILIO_AUTH_TOKEN = '1234567890abcdef1234567890abcdef';


/**
 * Payment processing with Stripe.
 */
class PaymentProcessor {
  constructor() {
    // Should use environment variables
    this.stripeSecretKey = STRIPE_SECRET_KEY;
    this.stripePublishableKey = STRIPE_PUBLISHABLE_KEY;
  }

  async createPaymentIntent(amount, currency = 'usd') {
    const stripe = require('stripe')(this.stripeSecretKey);

    return await stripe.paymentIntents.create({
      amount,
      currency,
      payment_method_types: ['card']
    });
  }

  getPublishableKey() {
    // Generic hardcoded API key in return statement (CRITICAL - Line 56)
    return 'api_key_1234567890abcdefghijklmnopqrstuvwxyz';
  }
}


/**
 * Email service using SendGrid.
 */
class EmailService {
  constructor() {
    this.sendgridApiKey = SENDGRID_API_KEY;
    this.client = require('@sendgrid/mail');
    this.client.setApiKey(this.sendgridApiKey);
  }

  async sendEmail(to, subject, body) {
    const msg = {
      to,
      from: 'noreply@example.com',
      subject,
      text: body
    };

    try {
      await this.client.send(msg);
      return { success: true };
    } catch (error) {
      console.error('SendGrid error:', error);
      throw error;
    }
  }
}


/**
 * SMS service using Twilio.
 */
class SMSService {
  constructor() {
    // Insecure: credentials should come from environment
    this.accountSid = TWILIO_ACCOUNT_SID;
    this.authToken = TWILIO_AUTH_TOKEN;
    this.client = require('twilio')(this.accountSid, this.authToken);
  }

  async sendSMS(to, message) {
    return await this.client.messages.create({
      body: message,
      from: '+15551234567',
      to
    });
  }
}


/**
 * Google Maps integration.
 */
class MapsService {
  constructor() {
    this.apiKey = GOOGLE_API_KEY;
  }

  getGeocodingUrl(address) {
    // API key exposed in URL
    return `https://maps.googleapis.com/maps/api/geocode/json?address=${encodeURIComponent(address)}&key=${this.apiKey}`;
  }

  async geocode(address) {
    const url = this.getGeocodingUrl(address);
    const response = await fetch(url);
    return await response.json();
  }
}


module.exports = {
  PaymentProcessor,
  EmailService,
  SMSService,
  MapsService
};
