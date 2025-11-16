/**
 * C# API keys test fixture.
 *
 * Expected detections:
 * - Azure Storage Account Key: 1 instance (line 18)
 * - SendGrid API Key: 1 instance (line 22)
 * - Stripe Secret Key: 1 instance (line 26)
 * - Google API Key: 1 instance (line 30)
 * - Generic API Key: 1 instance (line 65)
 * - Total secrets: 5
 * - Severity: All critical
 */

using System;
using System.Net.Http;
using System.Threading.Tasks;
using Azure.Storage.Blobs;

// Azure Storage account key (CRITICAL - Line 18)
private const string AzureStorageAccountKey = "DefaultEndpointsProtocol=https;AccountName=mystorageaccount;AccountKey=abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789abcdefghijklmnopqrstuvwxyz==;EndpointSuffix=core.windows.net";

// SendGrid API key for email (CRITICAL - Line 22)
private const string SendGridApiKey = "SG.1234567890aBcDeFgHiJkLmNoPqRsTuVwXyZ.1234567890aBcDeFgHiJkLmNoPqRsTuVwXyZ1234567890";

// Stripe secret key for payments (CRITICAL - Line 26)
private const string StripeSecretKey = "sk_live_51AbCdEfGhIjKlMnOpQrStUvWxYz1234567890AbCdEfGhIjKlMnOpQrStUvWxYz";

// Google API key (CRITICAL - Line 30)
private const string GoogleApiKey = "AIzaSyDaGmWKa4JsXZ-HjGw7ISLn_3namBGewQe";


namespace Services
{
    /// <summary>
    /// Azure Blob Storage service with embedded credentials.
    /// </summary>
    public class BlobStorageService
    {
        private readonly BlobServiceClient _blobServiceClient;

        public BlobStorageService()
        {
            // Bad practice: connection string should come from configuration
            _blobServiceClient = new BlobServiceClient(AzureStorageAccountKey);
        }

        public async Task UploadBlobAsync(string containerName, string blobName, Stream content)
        {
            var containerClient = _blobServiceClient.GetBlobContainerClient(containerName);
            await containerClient.CreateIfNotExistsAsync();

            var blobClient = containerClient.GetBlobClient(blobName);
            await blobClient.UploadAsync(content, overwrite: true);
        }
    }

    /// <summary>
    /// Email service using SendGrid with hard-coded API key.
    /// </summary>
    public class EmailService
    {
        private readonly string _apiKey;
        // Another API key in a different field (CRITICAL - Line 65)
        private readonly string _backupApiKey = "api_key_abcdefghijklmnopqrstuvwxyz1234567890";

        public EmailService()
        {
            // Insecure: API key should be injected from configuration
            _apiKey = SendGridApiKey;
        }

        public async Task<bool> SendEmailAsync(string to, string subject, string body)
        {
            using var client = new HttpClient();
            client.DefaultRequestHeaders.Add("Authorization", $"Bearer {_apiKey}");

            var content = new StringContent(
                $"{{\"to\":\"{to}\",\"subject\":\"{subject}\",\"body\":\"{body}\"}}",
                System.Text.Encoding.UTF8,
                "application/json"
            );

            var response = await client.PostAsync("https://api.sendgrid.com/v3/mail/send", content);
            return response.IsSuccessStatusCode;
        }
    }

    /// <summary>
    /// Payment processing service using Stripe.
    /// </summary>
    public class PaymentService
    {
        private readonly string _secretKey;

        public PaymentService()
        {
            // Bad practice: secret key should come from secure configuration
            _secretKey = StripeSecretKey;
        }

        public async Task<string> CreatePaymentIntentAsync(decimal amount, string currency = "usd")
        {
            using var client = new HttpClient();
            client.DefaultRequestHeaders.Add("Authorization", $"Bearer {_secretKey}");

            var requestData = new Dictionary<string, string>
            {
                { "amount", ((int)(amount * 100)).ToString() },
                { "currency", currency },
                { "payment_method_types[]", "card" }
            };

            var content = new FormUrlEncodedContent(requestData);
            var response = await client.PostAsync(
                "https://api.stripe.com/v1/payment_intents",
                content
            );

            var responseBody = await response.Content.ReadAsStringAsync();
            return responseBody;
        }
    }

    /// <summary>
    /// Google Maps geocoding service.
    /// </summary>
    public class GeocodingService
    {
        private readonly string _apiKey;

        public GeocodingService()
        {
            // Insecure: API key should be in configuration
            _apiKey = GoogleApiKey;
        }

        public async Task<string> GeocodeAddressAsync(string address)
        {
            var encodedAddress = Uri.EscapeDataString(address);
            var url = $"https://maps.googleapis.com/maps/api/geocode/json?address={encodedAddress}&key={_apiKey}";

            using var client = new HttpClient();
            var response = await client.GetAsync(url);
            return await response.Content.ReadAsStringAsync();
        }
    }

    /// <summary>
    /// Configuration class with multiple API keys.
    /// </summary>
    public static class ApiConfiguration
    {
        public static string AzureKey => AzureStorageAccountKey;
        public static string SendGridKey => SendGridApiKey;
        public static string StripeKey => StripeSecretKey;
        public static string GoogleKey => GoogleApiKey;
    }
}
