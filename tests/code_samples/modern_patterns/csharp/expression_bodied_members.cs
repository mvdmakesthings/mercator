// Expression-bodied members (=>) - comprehensive examples

using System;

public class ExpressionBodiedExamples
{
    // Expression-bodied method
    public int Add(int a, int b) => a + b;

    // Expression-bodied method with single line
    public string GetGreeting(string name) => $"Hello, {name}!";

    // Expression-bodied property getter
    private string _name;
    public string Name => _name?.ToUpper();

    // Expression-bodied property with calculation
    public int Age { get; set; }
    public bool IsAdult => Age >= 18;

    // Expression-bodied readonly property
    public DateTime CreatedAt { get; }
    public int DaysSinceCreation => (DateTime.Now - CreatedAt).Days;

    // Expression-bodied void method
    public void LogMessage(string message) => Console.WriteLine($"[LOG] {message}");

    // Expression-bodied method with conditional
    public string GetStatus(int value) => value > 0 ? "Positive" : "Non-positive";

    // Expression-bodied method returning complex type
    public User CreateUser(string name, int age) => new User { Name = name, Age = age };

    // Expression-bodied property getter and setter
    private int _value;
    public int Value
    {
        get => _value;
        set => _value = value < 0 ? 0 : value;
    }

    // Expression-bodied indexer
    private string[] _items = new string[10];
    public string this[int index] => index >= 0 && index < _items.Length ? _items[index] : null;

    // Expression-bodied constructor
    public ExpressionBodiedExamples(string name) => _name = name;

    // Expression-bodied finalizer
    ~ExpressionBodiedExamples() => Console.WriteLine("Finalizing");

    // Expression-bodied static method
    public static int Multiply(int a, int b) => a * b;

    // Expression-bodied method with LINQ
    public int GetSum(int[] numbers) => numbers?.Sum() ?? 0;

    // Expression-bodied method with method call
    public string FormatName(string name) => name.Trim().ToLower();

    // Multiple expression-bodied members in succession
    public int Square(int x) => x * x;
    public int Cube(int x) => x * x * x;
    public double Half(int x) => x / 2.0;

    // Expression-bodied property with complex expression
    public string DisplayName => !string.IsNullOrEmpty(Name) ? Name : "Anonymous";

    // Expression-bodied method with null-conditional
    public int? GetLength(string text) => text?.Length;
}

// Entire class with only expression-bodied members
public class Calculator
{
    public int Add(int a, int b) => a + b;
    public int Subtract(int a, int b) => a - b;
    public int Multiply(int a, int b) => a * b;
    public double Divide(int a, int b) => b != 0 ? (double)a / b : 0;
    public int Power(int baseNum, int exponent) => (int)Math.Pow(baseNum, exponent);
}

public class User
{
    public string Name { get; set; }
    public int Age { get; set; }
}
