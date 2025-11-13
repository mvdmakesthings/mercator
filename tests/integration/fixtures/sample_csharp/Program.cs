using System;
using System.Collections.Generic;
using System.Linq;

namespace SampleApp
{
    /// <summary>
    /// Main program class for sample application.
    /// </summary>
    public class Program
    {
        public static void Main(string[] args)
        {
            Console.WriteLine("Sample C# Application");
            var calculator = new Calculator();
            var result = calculator.Add(5, 3);
            Console.WriteLine($"5 + 3 = {result}");
        }
    }

    /// <summary>
    /// Simple calculator class.
    /// </summary>
    public class Calculator
    {
        private double memory;

        public Calculator()
        {
            memory = 0;
        }

        public double Add(double a, double b)
        {
            return a + b;
        }

        public double Subtract(double a, double b)
        {
            return a - b;
        }

        public double Multiply(double a, double b)
        {
            return a * b;
        }

        public double Divide(double a, double b)
        {
            if (b == 0)
            {
                throw new DivideByZeroException("Cannot divide by zero");
            }
            return a / b;
        }

        public void Store(double value)
        {
            memory = value;
        }

        public double Recall()
        {
            return memory;
        }
    }
}
