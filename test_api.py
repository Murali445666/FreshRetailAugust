import os
import sys
import unittest
from werkzeug.security import generate_password_hash

# Add the project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app, db
from app.models import Users, Orders, Products, Departments, Aisle, OrdersProducts

class TestAPI(unittest.TestCase):
    def setUp(self):
        """Set up test database and test data"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Create test data
        self.test_user = Users(
            user_id=1,
            username='testuser',
            password_hash=generate_password_hash('testpassword'),
            first_name='Test',
            last_name='User',
            email='test@example.com',
            city='Test City',
            state='TS',
            zip_code='12345'
        )
        db.session.add(self.test_user)
        
        self.test_department = Departments(
            department_id=1,
            department='Test Department'
        )
        db.session.add(self.test_department)
        
        self.test_aisle = Aisle(
            aisle_id=1,
            aisle='Test Aisle'
        )
        db.session.add(self.test_aisle)
        
        self.test_product = Products(
            product_id=1,
            product_name='Test Product',
            aisle_id=1,
            department_id=1
        )
        db.session.add(self.test_product)
        
        self.test_order = Orders(
            order_id=1,
            user_id=1,
            order_number=1,
            order_dow=1,
            order_hour_of_day=12,
            days_since_prior_order=0
        )
        db.session.add(self.test_order)
        
        self.test_order_product = OrdersProducts(
            order_id=1,
            product_id=1,
            add_to_cart_order=1,
            reordered=0
        )
        db.session.add(self.test_order_product)
        
        db.session.commit()
    
    def tearDown(self):
        """Clean up after each test"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    # Department Tests
    def test_get_departments(self):
        """Test getting all departments"""
        response = self.client.get('/api/v1/departments')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/departments Response:")
        print(data)
        self.assertIn('departments', data)
        self.assertEqual(len(data['departments']), 1)
    
    def test_get_department(self):
        """Test getting a specific department"""
        response = self.client.get('/api/v1/departments/1')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/departments/1 Response:")
        print(data)
        self.assertEqual(data['id'], 1)
        self.assertEqual(data['name'], 'Test Department')
    
    def test_get_department_products(self):
        """Test getting products in a department"""
        response = self.client.get('/api/v1/departments/1/products')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/departments/1/products Response:")
        print(data)
        self.assertEqual(len(data['products']), 1)
        self.assertEqual(data['products'][0]['id'], 1)
    
    # Aisle Tests
    def test_get_aisles(self):
        """Test getting all aisles"""
        response = self.client.get('/api/v1/aisles')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/aisles Response:")
        print(data)
        self.assertIn('aisles', data)
        self.assertEqual(len(data['aisles']), 1)
    
    def test_get_aisle(self):
        """Test getting a specific aisle"""
        response = self.client.get('/api/v1/aisles/1')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/aisles/1 Response:")
        print(data)
        self.assertEqual(data['id'], 1)
        self.assertEqual(data['name'], 'Test Aisle')
    
    def test_get_aisle_products(self):
        """Test getting products in an aisle"""
        response = self.client.get('/api/v1/aisles/1/products')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/aisles/1/products Response:")
        print(data)
        self.assertEqual(len(data['products']), 1)
        self.assertEqual(data['products'][0]['id'], 1)
    
    # Product Tests
    def test_get_products(self):
        """Test getting all products"""
        response = self.client.get('/api/v1/products')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/products Response:")
        print(data)
        self.assertIn('products', data)
        self.assertEqual(len(data['products']), 1)
    
    def test_get_product(self):
        """Test getting a specific product"""
        response = self.client.get('/api/v1/products/1')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/products/1 Response:")
        print(data)
        self.assertEqual(data['id'], 1)
        self.assertEqual(data['name'], 'Test Product')
    
    def test_search_products(self):
        """Test searching for products"""
        response = self.client.get('/api/v1/products/search?q=Test')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/products/search?q=Test Response:")
        print(data)
        self.assertEqual(len(data['products']), 1)
        self.assertEqual(data['products'][0]['name'], 'Test Product')
    
    def test_get_products_advanced(self):
        """Test advanced product filtering"""
        response = self.client.get('/api/v1/products/advanced?department_id=1&aisle_id=1')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/products/advanced Response:")
        print(data)
        self.assertEqual(len(data['products']), 1)
        self.assertEqual(data['products'][0]['id'], 1)
    
    def test_create_product(self):
        """Test creating a new product"""
        new_product = {
            'name': 'New Product',
            'aisle_id': 1,
            'department_id': 1
        }
        response = self.client.post('/api/v1/products', json=new_product)
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        print("\nPOST /api/v1/products Response:")
        print(data)
        self.assertEqual(data['product']['name'], 'New Product')
    
    def test_update_product(self):
        """Test updating a product"""
        update_data = {
            'name': 'Updated Product'
        }
        response = self.client.put('/api/v1/products/1', json=update_data)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nPUT /api/v1/products/1 Response:")
        print(data)
        self.assertEqual(data['product']['name'], 'Updated Product')
    
    def test_delete_product(self):
        """Test deleting a product"""
        response = self.client.delete('/api/v1/products/1')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nDELETE /api/v1/products/1 Response:")
        print(data)
        # Verify product is deleted
        response = self.client.get('/api/v1/products/1')
        self.assertEqual(response.status_code, 404)
    
    # Order Tests
    def test_get_orders(self):
        """Test getting all orders"""
        response = self.client.get('/api/v1/orders')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/orders Response:")
        print(data)
        self.assertIn('orders', data)
        self.assertEqual(len(data['orders']), 1)
    
    def test_get_order(self):
        """Test getting a specific order"""
        response = self.client.get('/api/v1/orders/1')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/orders/1 Response:")
        print(data)
        self.assertEqual(data['id'], 1)
        self.assertEqual(len(data['products']), 1)
    
    # User Tests
    def test_get_users(self):
        """Test getting all users"""
        response = self.client.get('/api/v1/users')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/users Response:")
        print(data)
        self.assertIn('users', data)
        self.assertEqual(len(data['users']), 1)
    
    def test_get_user(self):
        """Test getting a specific user"""
        response = self.client.get('/api/v1/users/1')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/users/1 Response:")
        print(data)
        self.assertEqual(data['id'], 1)
        self.assertEqual(data['username'], 'testuser')
    
    def test_get_user_orders(self):
        """Test getting orders for a specific user"""
        response = self.client.get('/api/v1/users/1/orders')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/users/1/orders Response:")
        print(data)
        self.assertEqual(data['user_id'], 1)
        self.assertEqual(len(data['orders']), 1)
    
    def test_get_user_order_products(self):
        """Test getting products in a user's order"""
        response = self.client.get('/api/v1/users/1/orders/1/products')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        print("\nGET /api/v1/users/1/orders/1/products Response:")
        print(data)
        self.assertEqual(data['user_id'], 1)
        self.assertEqual(data['order_id'], 1)
        self.assertEqual(len(data['products']), 1)

if __name__ == '__main__':
    unittest.main()