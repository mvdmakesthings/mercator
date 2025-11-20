// Null-conditional operators (?. and ?[]) - comprehensive examples

using System;

public class NullConditionalExamples
{
    // Basic null-conditional member access
    public void BasicNullConditional()
    {
        User user = GetUser();
        var name = user?.Name;
    }

    // Chained null-conditional operators
    public void ChainedNullConditional()
    {
        User user = GetUser();
        var city = user?.Address?.City;
        var zip = user?.Address?.ZipCode?.ToString();
    }

    // Null-conditional with indexer
    public void NullConditionalIndexer()
    {
        int[] numbers = GetNumbers();
        var first = numbers?[0];
        var value = GetDictionary()?["key"];
    }

    // Null-conditional with method invocation
    public void NullConditionalMethod()
    {
        User user = GetUser();
        user?.UpdateProfile();
        var result = user?.GetFullName()?.ToUpper();
    }

    // Null-conditional in conditional expressions
    public void NullConditionalInConditional()
    {
        User user = GetUser();
        if (user?.Age > 18)
        {
            Console.WriteLine("Adult");
        }
    }

    // Null-conditional with null-coalescing
    public void NullConditionalWithCoalescing()
    {
        User user = GetUser();
        var name = user?.Name ?? "Unknown";
        var city = user?.Address?.City ?? "No City";
    }

    // Multiple null-conditionals in same expression
    public void MultipleNullConditionals()
    {
        User user = GetUser();
        var result = user?.Name?.Length + user?.Age;
    }

    // Null-conditional with array indexer chaining
    public void NullConditionalArrayChaining()
    {
        User user = GetUser();
        var firstOrderItem = user?.Orders?[0]?.Items?[0];
    }

    // Null-conditional in LINQ-like operations
    public void NullConditionalInLinq()
    {
        var users = GetUsers();
        var names = users?.Where(u => u.Age > 18)?.Select(u => u.Name);
    }

    // Null-conditional with event invocation
    public void NullConditionalEvent()
    {
        EventHandler handler = GetHandler();
        handler?.Invoke(this, EventArgs.Empty);
    }

    private User GetUser() => null;
    private int[] GetNumbers() => null;
    private Dictionary<string, string> GetDictionary() => null;
    private List<User> GetUsers() => null;
    private EventHandler GetHandler() => null;
}

public class User
{
    public string Name { get; set; }
    public int Age { get; set; }
    public Address Address { get; set; }
    public Order[] Orders { get; set; }

    public void UpdateProfile() { }
    public string GetFullName() => Name;
}

public class Address
{
    public string City { get; set; }
    public int? ZipCode { get; set; }
}

public class Order
{
    public OrderItem[] Items { get; set; }
}

public class OrderItem
{
    public string Name { get; set; }
}
