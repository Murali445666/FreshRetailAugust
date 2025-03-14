import os
import sys
import mysql.connector

# Add the project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app

def setup_test_database():
    """Create the test database if it doesn't exist"""
    # Create test app to get configuration
    app = create_app('testing')
    
    # Get database connection details from testing config
    host = app.config['MYSQL_HOST']
    user = app.config['MYSQL_USER']
    password = app.config['MYSQL_PASSWORD']
    database = app.config['MYSQL_DATABASE']
    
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