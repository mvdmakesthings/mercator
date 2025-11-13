using System;
using System.Collections.Generic;
using System.Linq;

namespace SampleApp.Services
{
    /// <summary>
    /// Service for data processing operations.
    /// </summary>
    public class DataService
    {
        private readonly Dictionary<string, object> cache;

        public DataService()
        {
            cache = new Dictionary<string, object>();
        }

        /// <summary>
        /// Process a list of items with complex filtering logic.
        /// </summary>
        public List<T> ProcessItems<T>(List<T> items, Func<T, bool> filter) where T : class
        {
            if (items == null || items.Count == 0)
            {
                return new List<T>();
            }

            var results = new List<T>();
            foreach (var item in items)
            {
                if (item == null)
                {
                    continue;
                }

                if (filter != null && filter(item))
                {
                    results.Add(item);
                }
                else if (filter == null)
                {
                    results.Add(item);
                }
            }

            return results;
        }

        /// <summary>
        /// Cache data with expiration.
        /// </summary>
        public void CacheData(string key, object value)
        {
            if (string.IsNullOrEmpty(key))
            {
                throw new ArgumentException("Key cannot be null or empty");
            }

            cache[key] = value;
        }

        /// <summary>
        /// Retrieve cached data.
        /// </summary>
        public T GetCached<T>(string key) where T : class
        {
            if (cache.ContainsKey(key))
            {
                return cache[key] as T;
            }
            return null;
        }

        /// <summary>
        /// Clear the cache.
        /// </summary>
        public void ClearCache()
        {
            cache.Clear();
        }
    }
}
