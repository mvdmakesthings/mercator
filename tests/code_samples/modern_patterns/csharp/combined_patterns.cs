// Combined modern patterns - multiple patterns in one file

using System;
using System.Linq;
using System.Threading.Tasks;

public class CombinedPatternsExample
{
    // LINQ + null-conditional + expression-bodied
    public string GetFirstName(User[] users) =>
        users?.FirstOrDefault()?.Name;

    // Pattern matching + expression-bodied
    public string GetCategory(int value) =>
        value switch
        {
            < 0 => "Negative",
            0 => "Zero",
            > 0 => "Positive"
        };

    // Async + LINQ + expression-bodied
    public async Task<int> GetTotalAsync(int[] numbers) =>
        await Task.FromResult(numbers?.Sum() ?? 0);

    // Null-conditional + pattern matching + expression-bodied
    public bool IsValidUser(User user) =>
        user?.Name switch
        {
            null => false,
            { Length: > 0 } => true,
            _ => false
        };

    // LINQ + pattern matching
    public void ProcessUsers(User[] users)
    {
        var adults = from u in users
                     where u is { Age: >= 18 }
                     select u;

        foreach (var user in adults)
        {
            Console.WriteLine(user.Name);
        }
    }

    // Async + null-conditional + expression-bodied
    public async Task<string> GetUserNameAsync(int userId) =>
        (await FetchUserAsync(userId))?.Name ?? "Unknown";

    // All 5 patterns in one method
    public async Task<string> ComplexOperationAsync(User[] users)
    {
        // LINQ query expression
        var activeUsers = from u in users
                         where u.IsActive
                         select u;

        // Null-conditional operator
        var firstUser = activeUsers?.FirstOrDefault();

        // Pattern matching with is expression
        if (firstUser is { Age: >= 18 })
        {
            // Expression-bodied local function
            string FormatName(string name) => name?.ToUpper() ?? "N/A";

            // Async/await
            await Task.Delay(100);

            return FormatName(firstUser.Name);
        }

        return "No valid users";
    }

    // Multiple expression-bodied members using different patterns
    public User FindUser(int id) => GetUsers()?.FirstOrDefault(u => u.Id == id);
    public bool HasAccess(User user) => user?.Role switch { "Admin" => true, _ => false };
    public Task<bool> ValidateAsync(User user) => Task.FromResult(user?.IsActive ?? false);

    private Task<User> FetchUserAsync(int id) => Task.FromResult(new User());
    private User[] GetUsers() => new User[0];
}

public class User
{
    public int Id { get; set; }
    public string Name { get; set; }
    public int Age { get; set; }
    public bool IsActive { get; set; }
    public string Role { get; set; }
}
