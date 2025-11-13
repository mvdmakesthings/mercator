using System;

namespace MixedApp
{
    public class Utils
    {
        public static string FormatResult(double value)
        {
            return $"Result: {value:F2}";
        }

        public static bool IsEven(int number)
        {
            return number % 2 == 0;
        }
    }
}
