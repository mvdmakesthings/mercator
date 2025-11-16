"""Module with only module-level code, no functions or classes."""

# Module-level variables
application_name = "ReadabilityTest"
version_number = "1.0.0"
debug_enabled = True

# Configuration dictionary
configuration = {
    "database_host": "localhost",
    "database_port": 5432,
    "max_connections": 10,
}

# Simple calculations at module level
total_connections = configuration["max_connections"]
connection_timeout = 30

# String formatting at module level
status_message = f"Application {application_name} v{version_number} initialized"
config_summary = f"Database: {configuration['database_host']}:{configuration['database_port']}"
