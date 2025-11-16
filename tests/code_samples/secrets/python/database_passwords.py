"""
Database password test fixture.

Expected detections:
- PostgreSQL connection string with password: 1 instance (line 16)
- MySQL connection string with password: 1 instance (line 20)
- MongoDB connection string with password: 1 instance (line 24)
- Hard-coded database password variable: 1 instance (line 28)
- Total secrets: 4
- Severity: All critical
"""

import psycopg2
import mysql.connector
from pymongo import MongoClient

# PostgreSQL connection string with embedded password (CRITICAL - Line 16)
POSTGRES_URL = "postgresql://admin:MyS3cr3tP@ssw0rd!@localhost:5432/production_db"

# MySQL connection string with password (CRITICAL - Line 20)
MYSQL_URL = "mysql://root:SuperSecret123!@localhost:3306/app_database"

# MongoDB connection string with password (CRITICAL - Line 24)
MONGO_URI = "mongodb://dbuser:Passw0rd123!@cluster0.mongodb.net:27017/mydb?retryWrites=true"

# Hard-coded password variable (CRITICAL - Line 28)
DB_PASSWORD = "ProductionP@ssw0rd2024!"


class DatabaseConnection:
    """Database connection with hard-coded credentials."""

    def __init__(self):
        # Bad practice: credentials should be in environment variables
        self.postgres_conn = None
        self.mysql_conn = None
        self.mongo_client = None

    def connect_postgres(self):
        """Connect to PostgreSQL with hard-coded credentials."""
        # Direct connection string usage
        self.postgres_conn = psycopg2.connect(POSTGRES_URL)
        return self.postgres_conn

    def connect_mysql(self):
        """Connect to MySQL with hard-coded credentials."""
        # Parse connection string manually (still insecure)
        self.mysql_conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=DB_PASSWORD,
            database="app_database"
        )
        return self.mysql_conn

    def connect_mongo(self):
        """Connect to MongoDB with hard-coded URI."""
        self.mongo_client = MongoClient(MONGO_URI)
        return self.mongo_client

    def close_all(self):
        """Close all database connections."""
        if self.postgres_conn:
            self.postgres_conn.close()
        if self.mysql_conn:
            self.mysql_conn.close()
        if self.mongo_client:
            self.mongo_client.close()


def get_database_config():
    """Return database configuration with hard-coded password."""
    return {
        "host": "localhost",
        "port": 5432,
        "database": "production_db",
        "user": "admin",
        "password": DB_PASSWORD  # References hard-coded password
    }
