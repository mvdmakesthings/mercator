#nullable enable

/// <summary>
/// C# with nullable reference types.
/// </summary>
public class NullableExample
{
    public string? GetValue(int? id)
    {
        return id?.ToString();
    }

    public List<string> GetItems(string? filter = null)
    {
        return new List<string>();
    }
}
