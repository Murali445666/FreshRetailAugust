import os
import sys
import unittest
from flask import json

# Add the project root directory to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from app import create_app, db
from app.models import Products, Aisle, Departments

class TestProducts(unittest.TestCase):
    """Test cases for product endpoints"""
    
    def setUp(self):
        """Set up test database and sample data"""
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        # Create tables
        db.create_all()
        
        # Create test data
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
        
        # Add a second product for testing list endpoints
        self.test_product2 = Products(
            product_id=2,
            product_name='Another Product',
            aisle_id=1,
            department_id=1
        )
        db.session.add(self.test_product2)
        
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
        # Test getting all products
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
        
        # Test invalid pagination
        response = self.client.get('/api/v1/products?page=0&per_page=1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['page'], 1)  # Should default to page 1
    
    def test_create_product(self):
        """Test creating a new product"""
        # Test creating valid product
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
        
        # Test creating product with invalid aisle_id
        invalid_aisle_product = {
            'name': 'Invalid Aisle Product',
            'aisle_id': 999,
            'department_id': 1
        }
        response = self.client.post(
            '/api/v1/products',
            data=json.dumps(invalid_aisle_product),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_update_product(self):
        """Test updating a product"""
        # Test updating product name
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
        
        # Test updating aisle_id
        update_aisle = {
            'aisle_id': 1
        }
        response = self.client.put(
            '/api/v1/products/1',
            data=json.dumps(update_aisle),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        
        # Test updating non-existent product
        response = self.client.put(
            '/api/v1/products/999',
            data=json.dumps(update_data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 404)
        
        # Test updating with invalid aisle_id
        invalid_update = {
            'aisle_id': 999
        }
        response = self.client.put(
            '/api/v1/products/1',
            data=json.dumps(invalid_update),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
    
    def test_delete_product(self):
        """Test deleting a product"""
        # Test deleting existing product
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
        
        # Test search with empty query
        response = self.client.get('/api/v1/products/search?q=')
        self.assertEqual(response.status_code, 400)
        
        # Test search with aisle filter
        response = self.client.get('/api/v1/products/search?q=Test&aisle_id=1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 1)
    
    def test_get_products_by_aisle(self):
        """Test getting products by aisle"""
        # Test getting products from existing aisle
        response = self.client.get('/api/v1/products/aisle/1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 2)
        self.assertEqual(data['aisle_id'], 1)
        self.assertEqual(data['aisle_name'], 'Test Aisle')
        
        # Test getting products from non-existent aisle
        response = self.client.get('/api/v1/products/aisle/999')
        self.assertEqual(response.status_code, 404)
        
        # Test pagination
        response = self.client.get('/api/v1/products/aisle/1?page=1&per_page=1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 1)
        self.assertEqual(data['total_products'], 2)
    
    def test_advanced_product_search(self):
        """Test advanced product filtering and sorting"""
        # Test basic advanced search
        response = self.client.get('/api/v1/products/advanced')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 2)
        
        # Test with department filter
        response = self.client.get('/api/v1/products/advanced?department_id=1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 2)
        
        # Test with aisle filter
        response = self.client.get('/api/v1/products/advanced?aisle_id=1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 2)
        
        # Test sorting
        response = self.client.get('/api/v1/products/advanced?sort_by=name&sort_order=desc')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['products'][0]['name'], 'Test Product')
        
        # Test pagination
        response = self.client.get('/api/v1/products/advanced?page=1&per_page=1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['products']), 1)
        self.assertEqual(data['total_products'], 2)

if __name__ == '__main__':
    unittest.main(verbosity=2) 