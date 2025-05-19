using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using MyCompany.MyLib;
using static System.Math;
using ILogger = MyCompany.MyLib.Logging.ILogger;

namespace Demo {
    /// <summary>
    /// Represents a comprehensive demo class that demonstrates various C# features.
    /// This class is used for testing the code analysis toolkit.
    /// </summary>
    /// <typeparam name="T">The type of items this class can process</typeparam>
    /// <typeparam name="TResult">The result type of processing operations</typeparam>
    public class Foo<T, TResult> : Bar, IBaz, IDisposable where T : class, new() where TResult : struct {
        // Fields with different access modifiers
        private readonly ILogger _logger;
        protected internal int _counter;
        public const string VERSION = "1.0.0";
        private static readonly Dictionary<string, object> _cache = new Dictionary<string, object>();

        #region Properties
        /// <summary>Gets or sets the name of this Foo instance</summary>
        public string Name { get; set; }

        /// <summary>Gets the creation date of this instance</summary>
        public DateTime CreatedAt { get; private set; }

        /// <summary>Computed property that depends on other state</summary>
        public bool IsValid => !string.IsNullOrEmpty(Name) && _counter > 0;

        /// <summary>Complex property with custom getter and setter</summary>
        private List<T> _items = new List<T>();
        public IReadOnlyList<T> Items {
            get => _items.AsReadOnly();
            set {
                _items.Clear();
                if (value != null) {
                    _items.AddRange(value);
                }
                OnItemsChanged();
            }
        }
        #endregion

        #region Events
        /// <summary>Event that fires when items are changed</summary>
        public event EventHandler<ItemsChangedEventArgs> ItemsChanged;

        /// <summary>Event arguments for the ItemsChanged event</summary>
        public class ItemsChangedEventArgs : EventArgs {
            public int Count { get; }
            public ItemsChangedEventArgs(int count) {
                Count = count;
            }
        }
        #endregion

        #region Constructors
        /// <summary>
        /// Default constructor that initializes a new instance of the Foo class.
        /// </summary>
        public Foo() : this(null) {
        }

        /// <summary>
        /// Constructor that initializes a new instance of the Foo class with a logger.
        /// </summary>
        /// <param name="logger">The logger to use for this instance</param>
        public Foo(ILogger logger) {
            _logger = logger;
            CreatedAt = DateTime.UtcNow;
            _logger?.Log("Foo instance created");
        }
        #endregion

        #region Methods
        /// <summary>
        /// Processes a single item and returns a result.
        /// </summary>
        /// <param name="item">The item to process</param>
        /// <param name="options">Optional processing options</param>
        /// <returns>The processing result</returns>
        /// <exception cref="ArgumentNullException">Thrown when item is null</exception>
        /// <exception cref="InvalidOperationException">Thrown when processing fails</exception>
        public TResult Process(T item, ProcessOptions options = null) {
            if (item == null) {
                throw new ArgumentNullException(nameof(item));
            }

            _logger?.Log($"Processing item with options: {options?.ToString() ?? "default"}");
            
            try {
                _counter++;
                // Complex processing logic with multiple branches
                if (options?.FastProcessing == true) {
                    return FastProcess(item);
                } 
                else if (options?.Recursive == true && _counter < options.MaxRecursionDepth) {
                    var intermediateResult = Process(item, new ProcessOptions { 
                        FastProcessing = true,
                        Recursive = false
                    });
                    
                    // Do something with intermediateResult
                    _logger?.Log($"Intermediate result produced");
                    
                    return default; // Simplified for demo
                }
                else {
                    return SlowProcess(item);
                }
            }
            catch (Exception ex) {
                _logger?.Log($"Error processing item: {ex.Message}");
                throw new InvalidOperationException("Processing failed", ex);
            }
        }

        /// <summary>
        /// Asynchronously processes a batch of items.
        /// </summary>
        /// <param name="items">The items to process</param>
        /// <returns>A task representing the asynchronous operation</returns>
        public async Task<IEnumerable<TResult>> ProcessBatchAsync(IEnumerable<T> items) {
            if (items == null) {
                return Enumerable.Empty<TResult>();
            }

            var results = new List<TResult>();
            foreach (var item in items) {
                await Task.Delay(10); // Simulate async work
                results.Add(Process(item));
            }

            // Use LINQ for functional operations
            var validResults = results
                .Where(r => IsValidResult(r))
                .OrderBy(r => r.ToString())
                .ToList();

            return validResults;
        }

        /// <summary>
        /// Fast processing implementation with a high cyclomatic complexity.
        /// </summary>
        private TResult FastProcess(T item) {
            // Complex algorithm with high cyclomatic complexity
            var type = item.GetType();
            if (type == typeof(string)) {
                if (((string)(object)item).Length > 10) {
                    _logger?.Log("Processing long string");
                    return default;
                } 
                else {
                    _logger?.Log("Processing short string");
                    return default;
                }
            } 
            else if (type.IsValueType) {
                if (type == typeof(int)) {
                    _logger?.Log("Processing integer");
                    return default;
                } 
                else if (type == typeof(double)) {
                    _logger?.Log("Processing double");
                    var value = (double)(object)item;
                    if (value > 0) {
                        if (value < 1) {
                            _logger?.Log("Small positive double");
                        } else if (value > 1000) {
                            _logger?.Log("Large positive double");
                        } else {
                            _logger?.Log("Medium positive double");
                        }
                    } else if (value < 0) {
                        _logger?.Log("Negative double");
                    } else {
                        _logger?.Log("Zero double");
                    }
                    return default;
                } 
                else {
                    _logger?.Log("Processing other value type");
                    return default;
                }
            } 
            else {
                _logger?.Log("Processing complex object");
                return default;
            }
        }

        /// <summary>
        /// Slow but thorough processing implementation.
        /// </summary>
        private TResult SlowProcess(T item) {
            _logger?.Log("Performing slow processing");
            // Simulate complex processing with mathematical operations
            var result = default(TResult);
            
            // Use static import
            var randomValue = Sin(PI / 4) * Cos(PI / 3);
            _logger?.Log($"Calculated random value: {randomValue}");
            
            return result;
        }

        /// <summary>
        /// Validates a processing result.
        /// </summary>
        private bool IsValidResult(TResult result) {
            // Simple validation logic
            return !EqualityComparer<TResult>.Default.Equals(result, default);
        }

        /// <summary>
        /// Called when items are changed.
        /// </summary>
        protected virtual void OnItemsChanged() {
            var handler = ItemsChanged;
            if (handler != null) {
                var args = new ItemsChangedEventArgs(_items.Count);
                handler(this, args);
            }
        }

        /// <summary>
        /// Implementation of the IDisposable pattern.
        /// </summary>
        private bool _disposed = false;
        public void Dispose() {
            Dispose(true);
            GC.SuppressFinalize(this);
        }

        /// <summary>
        /// Protected implementation of Dispose pattern.
        /// </summary>
        protected virtual void Dispose(bool disposing) {
            if (!_disposed) {
                if (disposing) {
                    // Dispose managed resources
                    _items.Clear();
                    _logger?.Log("Foo instance disposed");
                }
                
                // Free unmanaged resources
                _disposed = true;
            }
        }
        #endregion

        #region Nested Types
        /// <summary>
        /// Options for processing items.
        /// </summary>
        public class ProcessOptions {
            /// <summary>Whether to use the fast processing algorithm</summary>
            public bool FastProcessing { get; set; }
            
            /// <summary>Whether to use recursive processing</summary>
            public bool Recursive { get; set; }
            
            /// <summary>Maximum recursion depth to prevent stack overflow</summary>
            public int MaxRecursionDepth { get; set; } = 3;
            
            /// <summary>Returns a string representation of the options</summary>
            public override string ToString() {
                return $"FastProcessing={FastProcessing}, Recursive={Recursive}, MaxDepth={MaxRecursionDepth}";
            }
        }
        #endregion
    }

    /// <summary>
    /// A static utility class with extension methods.
    /// </summary>
    public static class Extensions {
        /// <summary>
        /// Extension method to convert an object to a string representation.
        /// </summary>
        public static string ToDebugString<T>(this T obj) where T : class {
            if (obj == null) {
                return "null";
            }
            
            return $"{typeof(T).Name}@{obj.GetHashCode()}";
        }
    }

    /// <summary>
    /// Example of a struct value type.
    /// </summary>
    public struct Point {
        public int X { get; }
        public int Y { get; }
        
        public Point(int x, int y) {
            X = x;
            Y = y;
        }
        
        // Operator overloading
        public static Point operator +(Point a, Point b) {
            return new Point(a.X + b.X, a.Y + b.Y);
        }
        
        // Deconstruction pattern
        public void Deconstruct(out int x, out int y) {
            x = X;
            y = Y;
        }
        
        // Value equality implementation
        public override bool Equals(object obj) {
            if (!(obj is Point)) return false;
            var other = (Point)obj;
            return X == other.X && Y == other.Y;
        }
        
        public override int GetHashCode() {
            return X.GetHashCode() ^ Y.GetHashCode();
        }
    }

    /// <summary>
    /// Example of a record type (C# 9.0 feature).
    /// If your analyzer doesn't support C# 9.0, you can comment this out.
    /// </summary>
    public record Person(string FirstName, string LastName, int Age) {
        // Derived records with additional properties
        public record Employee(string FirstName, string LastName, int Age, string EmployeeId) 
            : Person(FirstName, LastName, Age);
    }

    /// <summary>
    /// Example of using pattern matching and switch expressions (C# 8.0+ features).
    /// </summary>
    public class PatternMatchingDemo {
        public string ClassifyValue(object value) => value switch {
            null => "null",
            int i when i < 0 => "negative integer",
            int i => $"positive integer: {i}",
            string s when s.Length == 0 => "empty string",
            string s => $"string: {s}",
            DateTime { Kind: DateTimeKind.Utc } dt => $"UTC datetime: {dt}",
            DateTime dt => $"local datetime: {dt}",
            Person { Age: > 18 } p => $"adult: {p.FirstName}",
            Person p => $"minor: {p.FirstName}",
            _ => "unknown"
        };
    }

    /// <summary>
    /// Class doc
    /// </summary>
    public class MyClass {
        /// <summary>
        /// Writes a message to the console.
        /// </summary>
        public void PrintMessage(string message) {
            System.Console.WriteLine(message);
        }
        
        /// <summary>
        /// Example method named Bar.
        /// </summary>
        public int Bar(int x) {
            if (x > 0) return x * 2;
            return -x;
        }
    }

    /// <summary>
    /// Outer class for nested class test.
    /// </summary>
    public class OuterClass {
        /// <summary>
        /// Inner class inside OuterClass.
        /// </summary>
        public class InnerClass {
            public void DoSomething() {}
        }
    }
}
