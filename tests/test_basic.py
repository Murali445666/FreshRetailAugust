import os
import sys
import unittest
import traceback

# Add the project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app, db

class TestBasicSetup(unittest.TestCase):
    def setUp(self):
        """Set up test database"""
        try:
            self.app = create_app('testing')
            self.client = self.app.test_client()
            self.app_context = self.app.app_context()
            self.app_context.push()
            db.create_all()
        except Exception as e:
            print(f"Setup failed: {str(e)}")
            print("Traceback:")
            traceback.print_exc()
            raise
    
    def tearDown(self):
        """Clean up after each test"""
        try:
            db.session.remove()
            db.drop_all()
            self.app_context.pop()
        except Exception as e:
            print(f"Teardown failed: {str(e)}")
            print("Traceback:")
            traceback.print_exc()
    
    def test_app_creation(self):
        """Test if the app is created successfully"""
        self.assertIsNotNone(self.app)
        self.assertEqual(self.app.config['TESTING'], True)
        print(f"Database URI: {self.app.config['SQLALCHEMY_DATABASE_URI']}")
    
    def test_database_connection(self):
        """Test if database connection is working"""
        try:
            # Try to execute a simple query
            result = db.session.execute('SELECT 1')
            self.assertTrue(True)
            print("Database connection successful")
        except Exception as e:
            print(f"Database connection failed: {str(e)}")
            print("Traceback:")
            traceback.print_exc()
            self.fail(f"Database connection failed: {str(e)}")
    
    def test_api_health(self):
        """Test if the API is responding"""
        try:
            response = self.client.get('/api/v1/health')
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertEqual(data['status'], 'ok')
            print("Health check successful")
        except Exception as e:
            print(f"Health check failed: {str(e)}")
            print("Traceback:")
            traceback.print_exc()
            self.fail(f"Health check failed: {str(e)}")

if __name__ == '__main__':
    unittest.main(verbosity=2) 