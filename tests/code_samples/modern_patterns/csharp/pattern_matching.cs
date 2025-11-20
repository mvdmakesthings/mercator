// Pattern matching - comprehensive examples (switch expressions, is patterns)

using System;

public class PatternMatchingExamples
{
    // Switch expression with type patterns
    public string GetTypeDescription(object obj) =>
        obj switch
        {
            int i => $"Integer: {i}",
            string s => $"String: {s}",
            bool b => $"Boolean: {b}",
            _ => "Unknown type"
        };

    // Switch expression with constant patterns
    public string GetDayType(int day) =>
        day switch
        {
            1 => "Monday",
            2 => "Tuesday",
            6 or 7 => "Weekend",
            _ => "Weekday"
        };

    // Switch expression with property patterns
    public decimal CalculateDiscount(Order order) =>
        order switch
        {
            { Items: > 10 } => 0.20m,
            { Total: > 100 } => 0.15m,
            { IsPriority: true } => 0.10m,
            _ => 0m
        };

    // Switch expression with nested property patterns
    public string GetUserStatus(User user) =>
        user switch
        {
            { IsActive: true, Age: >= 18 } => "Active Adult",
            { IsActive: true, Age: < 18 } => "Active Minor",
            { IsActive: false } => "Inactive",
            null => "No User",
            _ => "Unknown"
        };

    // Is pattern expression with type check
    public void ProcessValue(object value)
    {
        if (value is int number)
        {
            Console.WriteLine($"Number: {number}");
        }
    }

    // Is pattern with property pattern
    public void CheckUser(User user)
    {
        if (user is { Age: > 18, Name: not null })
        {
            Console.WriteLine("Valid adult user");
        }
    }

    // Is pattern with declaration pattern
    public void ProcessShape(object shape)
    {
        if (shape is Circle { Radius: > 0 } circle)
        {
            Console.WriteLine($"Circle area: {Math.PI * circle.Radius * circle.Radius}");
        }
    }

    // Switch expression with relational patterns
    public string GetTemperatureDescription(int temp) =>
        temp switch
        {
            < 0 => "Freezing",
            >= 0 and < 10 => "Cold",
            >= 10 and < 20 => "Cool",
            >= 20 and < 30 => "Warm",
            >= 30 => "Hot"
        };

    // Switch expression with tuple patterns
    public string GetQuadrant(int x, int y) =>
        (x, y) switch
        {
            (> 0, > 0) => "Quadrant I",
            (< 0, > 0) => "Quadrant II",
            (< 0, < 0) => "Quadrant III",
            (> 0, < 0) => "Quadrant IV",
            (0, 0) => "Origin",
            _ => "On axis"
        };

    // Is pattern with negation
    public void ValidateUser(User user)
    {
        if (user is not null and { Age: >= 0 })
        {
            Console.WriteLine("Valid user");
        }
    }

    // Switch expression with var pattern
    public string DescribeObject(object obj) =>
        obj switch
        {
            int => "It's an integer",
            string => "It's a string",
            var x when x.GetType().IsValueType => "It's a value type",
            var _ => "It's a reference type"
        };

    // Is pattern with list patterns
    public void ProcessArray(int[] numbers)
    {
        if (numbers is [1, 2, 3])
        {
            Console.WriteLine("Exact match: 1, 2, 3");
        }

        if (numbers is [var first, .., var last])
        {
            Console.WriteLine($"First: {first}, Last: {last}");
        }
    }

    // Switch expression with recursive patterns
    public string GetAddressInfo(Address address) =>
        address switch
        {
            { City: "New York", ZipCode: var zip } => $"NYC - {zip}",
            { City: var city, State: "CA" } => $"California - {city}",
            { Country: "USA" } => "United States",
            _ => "Unknown location"
        };

    // Is pattern with or combinator
    public bool IsWeekend(DayOfWeek day) =>
        day is DayOfWeek.Saturday or DayOfWeek.Sunday;

    // Switch expression with when guards
    public string CategorizeNumber(int n) =>
        n switch
        {
            var x when x < 0 => "Negative",
            var x when x == 0 => "Zero",
            var x when x > 0 && x <= 10 => "Small positive",
            var x when x > 10 => "Large positive"
        };

    // Is pattern checking for null
    public void ProcessData(string data)
    {
        if (data is not null)
        {
            Console.WriteLine(data);
        }

        if (data is null)
        {
            Console.WriteLine("No data");
        }
    }

    // Switch expression with discard pattern
    public int GetDefaultValue(object obj) =>
        obj switch
        {
            int i => i,
            string s => s.Length,
            _ => 0
        };
}

public class Order
{
    public int Items { get; set; }
    public decimal Total { get; set; }
    public bool IsPriority { get; set; }
}

public class User
{
    public string Name { get; set; }
    public int Age { get; set; }
    public bool IsActive { get; set; }
}

public class Circle
{
    public double Radius { get; set; }
}

public class Address
{
    public string City { get; set; }
    public string State { get; set; }
    public string Country { get; set; }
    public string ZipCode { get; set; }
}
