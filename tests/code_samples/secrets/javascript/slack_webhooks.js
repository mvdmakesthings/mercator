/**
 * Slack webhook test fixture.
 *
 * Expected detections:
 * - Slack Webhook URL: 2 instances (lines 14, 19)
 * - Slack Bot Token: 1 instance (line 23)
 * - Slack User Token: 1 instance (line 42)
 * - Total secrets: 4
 * - Severity: All critical
 */

// Slack webhook URL for notifications (CRITICAL - Line 14)
const SLACK_WEBHOOK_URL = 'https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX';

// Another webhook for different channel (CRITICAL - Line 19)
const SLACK_ERROR_WEBHOOK = 'https://hooks.slack.com/services/T12345678/B87654321/abcdefghijklmnopqrstuvwx';

// Slack bot token (CRITICAL - Line 23)
const SLACK_BOT_TOKEN = 'xoxb-1234567890123-1234567890123-ABCdefGHIjklMNOpqrSTUvwx';


/**
 * Send notification to Slack using webhook.
 */
async function sendSlackNotification(message, channel = 'general') {
  const webhook = channel === 'errors' ? SLACK_ERROR_WEBHOOK : SLACK_WEBHOOK_URL;

  const payload = {
    text: message,
    channel: channel,
    username: 'NotificationBot',
    icon_emoji: ':robot_face:'
  };

  // User token in authorization header (CRITICAL - Line 42)
  const headers = {
    'Authorization': 'Bearer xoxp-1234567890-1234567890-1234567890-abcdef1234567890abcdef1234567890',
    'Content-Type': 'application/json'
  };

  try {
    const response = await fetch(webhook, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      throw new Error(`Slack API error: ${response.status}`);
    }

    return await response.json();
  } catch (error) {
    console.error('Failed to send Slack notification:', error);
    throw error;
  }
}


/**
 * Slack client class with embedded credentials.
 */
class SlackClient {
  constructor() {
    // Bad practice: token should come from environment variable
    this.botToken = SLACK_BOT_TOKEN;
    this.baseUrl = 'https://slack.com/api';
  }

  async postMessage(channel, text) {
    const url = `${this.baseUrl}/chat.postMessage`;

    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.botToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ channel, text })
    });

    return await response.json();
  }

  async getUserInfo(userId) {
    const url = `${this.baseUrl}/users.info?user=${userId}`;

    const response = await fetch(url, {
      headers: {
        'Authorization': `Bearer ${this.botToken}`,
        'Content-Type': 'application/json'
      }
    });

    return await response.json();
  }
}


// Export for use in application
module.exports = {
  sendSlackNotification,
  SlackClient
};
