// LINQ query expressions - comprehensive examples

using System;
using System.Linq;
using System.Collections.Generic;

public class LinqExamples
{
    // Basic LINQ query with from-where-select
    public void BasicQuery()
    {
        var numbers = new[] { 1, 2, 3, 4, 5 };
        var result = from n in numbers
                     where n > 2
                     select n * 2;
    }

    // LINQ with multiple from clauses
    public void MultipleFromClauses()
    {
        var users = new List<User>();
        var orders = new List<Order>();

        var result = from u in users
                     from o in orders
                     where u.Id == o.UserId
                     select new { u.Name, o.Total };
    }

    // LINQ with orderby
    public void OrderByQuery()
    {
        var users = new List<User>();
        var result = from u in users
                     orderby u.Age descending, u.Name ascending
                     select u;
    }

    // LINQ with group by
    public void GroupByQuery()
    {
        var users = new List<User>();
        var result = from u in users
                     group u by u.Country into g
                     select new { Country = g.Key, Count = g.Count() };
    }

    // LINQ with join
    public void JoinQuery()
    {
        var users = new List<User>();
        var profiles = new List<Profile>();

        var result = from u in users
                     join p in profiles on u.Id equals p.UserId
                     select new { u.Name, p.Bio };
    }

    // LINQ with let clause
    public void LetClause()
    {
        var users = new List<User>();
        var result = from u in users
                     let fullName = u.FirstName + " " + u.LastName
                     select new { fullName, u.Age };
    }

    // Nested LINQ queries
    public void NestedQueries()
    {
        var departments = new List<Department>();
        var result = from d in departments
                     where (from e in d.Employees
                            where e.Salary > 50000
                            select e).Any()
                     select d.Name;
    }

    // LINQ with into keyword
    public void IntoKeyword()
    {
        var users = new List<User>();
        var result = from u in users
                     group u by u.Department into g
                     where g.Count() > 5
                     select new { Department = g.Key, Size = g.Count() };
    }
}

public class User
{
    public int Id { get; set; }
    public string Name { get; set; }
    public string FirstName { get; set; }
    public string LastName { get; set; }
    public int Age { get; set; }
    public string Country { get; set; }
    public string Department { get; set; }
}

public class Order
{
    public int Id { get; set; }
    public int UserId { get; set; }
    public decimal Total { get; set; }
}

public class Profile
{
    public int UserId { get; set; }
    public string Bio { get; set; }
}

public class Department
{
    public string Name { get; set; }
    public List<Employee> Employees { get; set; }
}

public class Employee
{
    public decimal Salary { get; set; }
}
