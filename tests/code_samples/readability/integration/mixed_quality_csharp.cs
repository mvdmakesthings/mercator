using System;
using System.Collections.Generic;
using System.Linq;

namespace MixedQuality
{
    /// <summary>
    /// Mixed quality C# code for readability testing.
    ///
    /// This module demonstrates realistic mix of practices:
    /// - PascalCase for classes (correct)
    /// - camelCase for methods (correct)
    /// - Some good names, some abbreviated
    /// - A few TODO comments
    /// </summary>
    public class DataProcessor  // Good: PascalCase
    {
        private string src;  // Poor: abbreviated
        private List<string> processedItems;
        private Dictionary<string, object> cfg;  // Poor: abbreviated

        /// <summary>
        /// Initialize processor with data source.
        /// TODO: Add connection pooling
        /// TODO: Add validation
        /// FIXME: Poor variable naming
        /// </summary>
        public DataProcessor(string dataSource)
        {
            // TODO: Validate dataSource
            this.src = dataSource;
            this.processedItems = new List<string>();
            this.cfg = new Dictionary<string, object>();
            // FIXME: Missing initialization
        }

        /// <summary>
        /// Process items with validation.
        /// </summary>
        public List<string> ProcessItems(List<string> items)  // Good: PascalCase
        {
            foreach (var item in items)
            {
                if (ValidateItem(item))
                {
                    var processed = TransformItem(item);
                    processedItems.Add(processed);
                }
            }

            return processedItems;
        }

        /// <summary>
        /// Validate item meets requirements.
        /// FIXME: Add more comprehensive validation
        /// </summary>
        private bool ValidateItem(string item)
        {
            return !string.IsNullOrEmpty(item);
        }

        /// <summary>
        /// Transform item to standard format.
        /// </summary>
        private string TransformItem(string item)
        {
            return $"processed_{item}";  // Good: interpolated string
        }
    }

    /// <summary>
    /// Calculate statistics from data values.
    /// </summary>
    public class StatisticsCalculator  // Good: descriptive name
    {
        public Dictionary<string, double> Calculate(List<double> values)
        {
            var total = values.Sum();
            var avg = values.Average();  // Poor: abbreviated 'avg'
            var cnt = values.Count;  // Poor: abbreviated 'cnt'

            return new Dictionary<string, double>
            {
                { "total", total },
                { "average", avg },
                { "count", cnt }
            };
        }
    }

    /// <summary>
    /// Generate reports for users.
    /// </summary>
    public static class ReportGenerator
    {
        /// <summary>
        /// Generate report for user.
        /// TODO: Add PDF export support
        /// </summary>
        public static string GenReport(Dictionary<string, object> usr, List<string> items)  // Poor: abbreviated method and param
        {
            var userName = usr["name"].ToString();
            var itemCount = items.Count;  // Good: descriptive

            var header = $"Report for {userName}";
            var details = $"Total items: {itemCount}";

            return $"{header}\n{details}";
        }
    }

    /// <summary>
    /// Configuration manager.
    /// </summary>
    public class cfg_manager  // Poor: lowercase class name, abbreviated
    {
        private Dictionary<string, string> config;

        public cfg_manager()
        {
            config = new Dictionary<string, string>();
        }

        /// <summary>
        /// Load configuration from file.
        /// </summary>
        public void LoadConfig(string filePath)  // Good: descriptive
        {
            // Simulated loading
            config["setting"] = "value";
        }

        /// <summary>
        /// Get configuration value.
        /// </summary>
        public string Get(string key)  // Poor: too generic
        {
            return config.ContainsKey(key) ? config[key] : null;
        }
    }
}
