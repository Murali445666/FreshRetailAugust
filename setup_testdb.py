import mysql.connector
import os
from dotenv import load_dotenv

def setup_test_database():
    """Create the test database if it doesn't exist"""
    # Load environment variables
    load_dotenv()
    
    # Get database connection details from environment variables
    host = os.getenv('MYSQL_HOST', 'localhost')
    user = os.getenv('MYSQL_USER', 'root')
    password = os.getenv('MYSQL_PASSWORD', 'root')
    database = os.getenv('MYSQL_DATABASE', 'instacart_db')
    
    # Connect to MySQL server
    conn = mysql.connector.connect(
        host=host,
        user=user,
        password=password
    )
    cursor = conn.cursor()
    
    # Create test database if it doesn't exist
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
    
    # Close connections
    cursor.close()
    conn.close()

if __name__ == '__main__':
    setup_test_database()