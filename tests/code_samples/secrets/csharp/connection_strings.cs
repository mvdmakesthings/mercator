/**
 * C# connection strings test fixture.
 *
 * Expected detections:
 * - SQL Server connection string with password: 1 instance (line 18)
 * - PostgreSQL connection string with password: 1 instance (line 22)
 * - MySQL connection string with password: 1 instance (line 26)
 * - Hard-coded database password: 1 instance (line 30)
 * - Total secrets: 4
 * - Severity: All critical
 */

using System;
using System.Data.SqlClient;
using Npgsql;
using MySql.Data.MySqlClient;

// SQL Server connection string with embedded password (CRITICAL - Line 18)
private const string SqlServerConnectionString = "Server=localhost;Database=ProductionDB;User Id=sa;Password=MyS3cr3tP@ssw0rd!;";

// PostgreSQL connection string with password (CRITICAL - Line 22)
private const string PostgresConnectionString = "Host=localhost;Database=appdb;Username=postgres;Password=Postgr3sP@ss!;";

// MySQL connection string with password (CRITICAL - Line 26)
private const string MySqlConnectionString = "Server=localhost;Database=myapp;Uid=root;Pwd=MyS3cur3Passw0rd!;";

// Hard-coded database password (CRITICAL - Line 30)
private const string DatabasePassword = "Prod_P@ssw0rd_2024!";


namespace DataAccess
{
    /// <summary>
    /// Database connection manager with hard-coded credentials (BAD PRACTICE).
    /// </summary>
    public class DatabaseConnection
    {
        /// <summary>
        /// Connect to SQL Server using hard-coded connection string.
        /// </summary>
        public SqlConnection GetSqlServerConnection()
        {
            // Bad practice: connection string should come from configuration
            return new SqlConnection(SqlServerConnectionString);
        }

        /// <summary>
        /// Connect to PostgreSQL using hard-coded connection string.
        /// </summary>
        public NpgsqlConnection GetPostgresConnection()
        {
            return new NpgsqlConnection(PostgresConnectionString);
        }

        /// <summary>
        /// Connect to MySQL using hard-coded connection string.
        /// </summary>
        public MySqlConnection GetMySqlConnection()
        {
            return new MySqlConnection(MySqlConnectionString);
        }

        /// <summary>
        /// Build connection string with hard-coded password.
        /// </summary>
        public string BuildConnectionString(string server, string database)
        {
            // Insecure: password should come from secure configuration
            return $"Server={server};Database={database};User Id=admin;Password={DatabasePassword};";
        }
    }

    /// <summary>
    /// Repository pattern with embedded credentials.
    /// </summary>
    public class UserRepository
    {
        private readonly string _connectionString;

        public UserRepository()
        {
            // Bad practice: should use dependency injection with configuration
            _connectionString = SqlServerConnectionString;
        }

        public void CreateUser(string username, string email)
        {
            using (var connection = new SqlConnection(_connectionString))
            {
                connection.Open();
                var command = new SqlCommand(
                    "INSERT INTO Users (Username, Email) VALUES (@username, @email)",
                    connection
                );
                command.Parameters.AddWithValue("@username", username);
                command.Parameters.AddWithValue("@email", email);
                command.ExecuteNonQuery();
            }
        }

        public void DeleteUser(int userId)
        {
            using (var connection = new SqlConnection(_connectionString))
            {
                connection.Open();
                var command = new SqlCommand(
                    "DELETE FROM Users WHERE Id = @userId",
                    connection
                );
                command.Parameters.AddWithValue("@userId", userId);
                command.ExecuteNonQuery();
            }
        }
    }

    /// <summary>
    /// Data context with multiple database connections.
    /// </summary>
    public class ApplicationDbContext : IDisposable
    {
        private SqlConnection _sqlConnection;
        private NpgsqlConnection _postgresConnection;
        private MySqlConnection _mysqlConnection;

        public ApplicationDbContext()
        {
            // All connections using hard-coded credentials
            _sqlConnection = new SqlConnection(SqlServerConnectionString);
            _postgresConnection = new NpgsqlConnection(PostgresConnectionString);
            _mysqlConnection = new MySqlConnection(MySqlConnectionString);
        }

        public void OpenConnections()
        {
            _sqlConnection.Open();
            _postgresConnection.Open();
            _mysqlConnection.Open();
        }

        public void Dispose()
        {
            _sqlConnection?.Dispose();
            _postgresConnection?.Dispose();
            _mysqlConnection?.Dispose();
        }
    }
}
