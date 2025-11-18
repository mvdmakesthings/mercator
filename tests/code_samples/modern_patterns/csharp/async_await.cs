// Async/await patterns - comprehensive examples

using System;
using System.Threading.Tasks;
using System.Net.Http;
using System.Collections.Generic;

public class AsyncAwaitExamples
{
    private readonly HttpClient _httpClient = new HttpClient();

    // Basic async method with await
    public async Task<string> FetchDataAsync()
    {
        await Task.Delay(100);
        return "Data";
    }

    // Async method with multiple awaits
    public async Task<string> ProcessMultipleAsync()
    {
        var data1 = await FetchDataAsync();
        var data2 = await FetchDataAsync();
        return data1 + data2;
    }

    // Async method with HttpClient
    public async Task<string> GetWebContentAsync(string url)
    {
        var response = await _httpClient.GetAsync(url);
        var content = await response.Content.ReadAsStringAsync();
        return content;
    }

    // Async void method (event handler)
    public async void OnButtonClick(object sender, EventArgs e)
    {
        await Task.Delay(100);
        Console.WriteLine("Clicked");
    }

    // Async method with error handling
    public async Task<string> SafeFetchAsync()
    {
        try
        {
            return await FetchDataAsync();
        }
        catch (Exception)
        {
            return "Error";
        }
    }

    // Async method with ConfigureAwait
    public async Task<string> FetchWithConfigureAwaitAsync()
    {
        var result = await FetchDataAsync().ConfigureAwait(false);
        return result;
    }

    // Async method returning Task.Run
    public async Task<int> ComputeAsync(int value)
    {
        return await Task.Run(() => value * 2);
    }

    // Async method with Task.WhenAll
    public async Task<string[]> FetchAllAsync()
    {
        var task1 = FetchDataAsync();
        var task2 = FetchDataAsync();
        var task3 = FetchDataAsync();

        return await Task.WhenAll(task1, task2, task3);
    }

    // Async method with Task.WhenAny
    public async Task<string> FetchFirstAsync()
    {
        var task1 = FetchDataAsync();
        var task2 = FetchDataAsync();

        var completedTask = await Task.WhenAny(task1, task2);
        return await completedTask;
    }

    // Async method with cancellation token
    public async Task<string> FetchWithCancellationAsync(CancellationToken token)
    {
        await Task.Delay(100, token);
        return "Data";
    }

    // Async method with IAsyncEnumerable
    public async IAsyncEnumerable<int> GenerateNumbersAsync()
    {
        for (int i = 0; i < 10; i++)
        {
            await Task.Delay(100);
            yield return i;
        }
    }

    // Async LINQ operation
    public async Task<List<string>> FilterDataAsync(string[] items)
    {
        var tasks = items.Select(async item =>
        {
            await Task.Delay(10);
            return item.ToUpper();
        });

        return (await Task.WhenAll(tasks)).ToList();
    }

    // Async method with ValueTask
    public async ValueTask<int> GetCachedValueAsync(int key)
    {
        await Task.Delay(10);
        return key * 10;
    }

    // Nested async methods
    public async Task<string> OuterAsync()
    {
        var result = await InnerAsync();
        return result;
    }

    private async Task<string> InnerAsync()
    {
        await Task.Delay(50);
        return "Inner";
    }

    // Async expression-bodied member
    public Task<int> GetValueAsync() => Task.FromResult(42);

    // Multiple awaits in expression
    public async Task<int> SumAsync(int a, int b)
    {
        var result1 = await Task.FromResult(a);
        var result2 = await Task.FromResult(b);
        return result1 + result2;
    }
}

public class CancellationToken
{
}
