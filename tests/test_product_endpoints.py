import os
import sys
import unittest
from flask import json

# Add the project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app, db
from app.models import Products, Aisle, Departments

class TestProductEndpoints(unittest.TestCase):
    def setUp(self):
        """Set up test database and sample data"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        # Create tables
        db.create_all()
        
        # Create test data
        test_department = Departments(
            department_id=1,
            department='Test Department'
        )
        db.session.add(test_department)
        
        test_aisle = Aisle(
            aisle_id=1,
            aisle='Test Aisle'
        )
        db.session.add(test_aisle)
        
        test_product = Products(
            product_id=1,
            product_name='Test Product',
            aisle_id=1,
            department_id=1
        )
        db.session.add(test_product)
        
        # Add a second product for testing list endpoints
        test_product2 = Products(
            product_id=2,
            product_name='Another Product',
            aisle_id=1,
            department_id=1
        )
        db.session.add(test_product2)
        
        db.session.commit()
    
    def tearDown(self):
        """Clean up after each test"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_get_product(self):
        """Test getting a single product"""
        # Test getting existing product
        response = self.client.get('/api/v1/products/1')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['id'], 1)
        self.assertEqual(data['name'], 'Test Product')
        self.assertEqual(data['aisle_id'], 1)
        self.assertEqual(data['aisle_name'], 'Test Aisle')
        self.assertEqual(data['department_id'], 1)
        self.assertEqual(data['department_name'], 'Test Department')
        
        # Test getting non-existent product
        response = self.client.get('/api/v1/products/999')
        self.assertEqual(response.status_code, 404)
    
    def test_get_products(self):
        """Test getting all products"""
        response = self.client.get('/api/v1/products')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('products', data)
        self.assertEqual(len(data['products']), 2)
        self.assertEqual(data['total_products'], 2)
        
        # Test pagination
        response = self.client.get('/api/v1/products?page=1&per_page=1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 1)
        self.assertEqual(data['total_products'], 2)
        self.assertEqual(data['page'], 1)
        self.assertEqual(data['per_page'], 1)
    
    def test_create_product(self):
        """Test creating a new product"""
        new_product = {
            'name': 'New Product',
            'aisle_id': 1,
            'department_id': 1
        }
        
        response = self.client.post(
            '/api/v1/products',
            data=json.dumps(new_product),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['product']['name'], 'New Product')
        
        # Test creating product with missing fields
        invalid_product = {'name': 'Invalid Product'}
        response = self.client.post(
            '/api/v1/products',
            data=json.dumps(invalid_product),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_update_product(self):
        """Test updating a product"""
        update_data = {
            'name': 'Updated Product Name'
        }
        
        response = self.client.put(
            '/api/v1/products/1',
            data=json.dumps(update_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['product']['name'], 'Updated Product Name')
        
        # Test updating non-existent product
        response = self.client.put(
            '/api/v1/products/999',
            data=json.dumps(update_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 404)
    
    def test_delete_product(self):
        """Test deleting a product"""
        response = self.client.delete('/api/v1/products/1')
        self.assertEqual(response.status_code, 200)
        
        # Verify product is deleted
        response = self.client.get('/api/v1/products/1')
        self.assertEqual(response.status_code, 404)
        
        # Test deleting non-existent product
        response = self.client.delete('/api/v1/products/999')
        self.assertEqual(response.status_code, 404)
    
    def test_search_products(self):
        """Test searching products"""
        # Test successful search
        response = self.client.get('/api/v1/products/search?q=Test')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 1)
        self.assertEqual(data['products'][0]['name'], 'Test Product')
        
        # Test search with no query parameter
        response = self.client.get('/api/v1/products/search')
        self.assertEqual(response.status_code, 400)

if __name__ == '__main__':
    unittest.main(verbosity=2) 