from flask import Blueprint, jsonify, request
from ..models import Aisle, Products, Departments, Users, Orders, OrdersProducts
from ..extensions import db
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_required
from .Departments import departments_bp # Corrected import casing
from .Aisles import aisles_bp
from .Users import users_bp
from .Orders import orders_bp # Import the new orders blueprint
from .Cart import cart_bp # Import the new cart blueprint

api = Blueprint('api', __name__, url_prefix='/api/v1')

# Health Check
@api.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})

# Register Blueprints
api.register_blueprint(departments_bp)
api.register_blueprint(aisles_bp)
api.register_blueprint(users_bp)
api.register_blueprint(orders_bp) # Register the orders blueprint
api.register_blueprint(cart_bp) # Register the cart blueprint

# Product Routes
@api.route('/products', methods=['GET'])
def get_products():
    """Get all products with pagination and filtering"""
    try:
        # Validate and sanitize input parameters
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 20, type=int)))
        department_id = request.args.get('department_id', type=int)
        aisle_id = request.args.get('aisle_id', type=int)
        sort_by = request.args.get('sort', 'name')
        
        # Build base query with joins
        query = Products.query.join(Aisle).join(Departments)
        
        # Apply filters
        if department_id:
            query = query.filter(Products.department_id == department_id)
        if aisle_id:
            query = query.filter(Products.aisle_id == aisle_id)
        
        # Apply sorting
        if sort_by == 'id':
            query = query.order_by(Products.product_id)
        else:
            query = query.order_by(Products.product_name)
        
        # Apply pagination
        products = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
    )
    
        return jsonify({
        'page': page,
        'per_page': per_page,
        'total_pages': products.pages,
        'total_products': products.total,
        'products': [{
            'id': product.product_id,
            'name': product.product_name,
            'aisle_id': product.aisle_id,
                'aisle_name': product.aisle.aisle,
                'department_id': product.department_id,
                'department_name': product.department.department,
                'price': product.price
            } for product in products.items]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a specific product"""
    try:
        product = Products.query.get_or_404(product_id)
        return jsonify({
            'id': product.product_id,
            'name': product.product_name,
            'aisle_id': product.aisle_id,
            'aisle_name': product.aisle.aisle if product.aisle else None,
            'department_id': product.department_id,
            'department_name': product.department.department if product.department else None,
            'price': product.price
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@api.route('/products/aisle/<int:aisle_id>', methods=['GET'])
def get_products_by_aisle(aisle_id):
    """Get all products in an aisle with pagination"""
    try:
        # Validate and sanitize input parameters
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 20, type=int)))
        
        # Get aisle and validate it exists
        aisle = Aisle.query.get_or_404(aisle_id)
        
        # Build query with joins for related data
        query = Products.query.filter_by(aisle_id=aisle_id).join(Departments)
        
        # Apply pagination
        products = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'aisle_id': aisle_id,
            'aisle_name': aisle.aisle,
            'page': page,
            'per_page': per_page,
            'total_pages': products.pages,
            'total_products': products.total,
            'products': [{
                'id': product.product_id,
                'name': product.product_name,
                'department_id': product.department_id,
                'department_name': product.department.department
        } for product in products.items]
    })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@api.route('/products/search', methods=['GET'])
def search_products():
    """Search products with filters"""
    try:
        # Get and validate search parameters
        search_term = request.args.get('q', '').strip()
        aisle_id = request.args.get('aisle_id', type=int)
        sort_by = request.args.get('sort', 'name')
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 20, type=int)))
        
        if not search_term:
            return jsonify({'error': 'No search term provided'}), 400
        
        # Build base query
        query = Products.query.join(Aisle).join(Departments)
        
        # Apply search filter
        query = query.filter(Products.product_name.ilike(f'%{search_term}%'))
        
        # Apply aisle filter if provided
        if aisle_id:
            query = query.filter(Products.aisle_id == aisle_id)
        
        # Apply sorting
        if sort_by == 'id':
            query = query.order_by(Products.product_id)
        else:
            query = query.order_by(Products.product_name)
        
        # Apply pagination
        products = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'search_term': search_term,
            'aisle_filter': aisle_id,
            'sort_by': sort_by,
            'page': page,
            'per_page': per_page,
            'total_pages': products.pages,
            'total_products': products.total,
            'products': [{
                'id': product.product_id,
                'name': product.product_name,
                'aisle_id': product.aisle_id,
                'aisle_name': product.aisle.aisle,
                'department_id': product.department_id,
                'department_name': product.department.department
            } for product in products.items]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/products', methods=['POST'])
def create_product():
    """Create a new product"""
    try:
        # Get and validate request data
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        required_fields = ['name', 'aisle_id', 'department_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate name
        if not data['name'].strip():
            return jsonify({'error': 'Product name cannot be empty'}), 400
        
        # Validate related entities exist
        aisle = Aisle.query.get(data['aisle_id'])
        department = Departments.query.get(data['department_id'])
        
        if not aisle:
            return jsonify({'error': 'Invalid aisle_id'}), 400
        if not department:
            return jsonify({'error': 'Invalid department_id'}), 400
        
        # Create new product
        new_product = Products(
            product_name=data['name'].strip(),
            aisle_id=data['aisle_id'],
            department_id=data['department_id']
        )
        
        # Save to database
        db.session.add(new_product)
        db.session.commit()
        
        return jsonify({
            'message': 'Product created successfully',
            'product': {
                'id': new_product.product_id,
                'name': new_product.product_name,
                'aisle_id': new_product.aisle_id,
                'aisle_name': aisle.aisle,
                'department_id': new_product.department_id,
                'department_name': department.department
            }
        }), 201
        
    except IntegrityError as e:
        db.session.rollback()
        return jsonify({'error': 'Product with this name already exists'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    """Update an existing product"""
    try:
        # Get and validate product exists
        product = Products.query.get_or_404(product_id)
        
        # Get and validate request data
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update fields if provided
        if 'name' in data:
            if not data['name'].strip():
                return jsonify({'error': 'Product name cannot be empty'}), 400
            product.product_name = data['name'].strip()
        
        if 'aisle_id' in data:
            aisle = Aisle.query.get(data['aisle_id'])
            if not aisle:
                return jsonify({'error': 'Invalid aisle_id'}), 400
            product.aisle_id = data['aisle_id']
        
        if 'department_id' in data:
            department = Departments.query.get(data['department_id'])
            if not department:
                return jsonify({'error': 'Invalid department_id'}), 400
            product.department_id = data['department_id']
        
        # Save changes
        db.session.commit()
        
        return jsonify({
            'message': 'Product updated successfully',
            'product': {
                'id': product.product_id,
                'name': product.product_name,
                'aisle_id': product.aisle_id,
                'aisle_name': product.aisle.aisle,
                'department_id': product.department_id,
                'department_name': product.department.department
            }
        })
        
    except IntegrityError as e:
        db.session.rollback()
        return jsonify({'error': 'Product with this name already exists'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete a product"""
    try:
        # Get and validate product exists
        product = Products.query.get_or_404(product_id)
        
        # Delete product
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({
            'message': 'Product deleted successfully',
            'product_id': product_id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api.route('/products/advanced', methods=['GET'])
def get_products_advanced():
    """Advanced product filtering"""
    try:
        # Validate and sanitize input parameters
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 20, type=int)))
        department_id = request.args.get('department_id', type=int)
        aisle_id = request.args.get('aisle_id', type=int)
        sort_by = request.args.get('sort', 'name')
        
        # Build base query with joins
        query = Products.query.join(Aisle).join(Departments)
        
        # Apply filters
        if department_id:
            query = query.filter(Products.department_id == department_id)
        if aisle_id:
            query = query.filter(Products.aisle_id == aisle_id)
        
        # Apply sorting
        if sort_by == 'id':
            query = query.order_by(Products.product_id)
        else:
            query = query.order_by(Products.product_name)
        
        # Apply pagination
        products = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'filters': {
                'department_id': department_id,
                'aisle_id': aisle_id,
                'sort_by': sort_by
            },
            'page': page,
            'per_page': per_page,
            'total_pages': products.pages,
            'total_products': products.total,
        'products': [{
            'id': product.product_id,
            'name': product.product_name,
            'aisle_id': product.aisle_id,
                'aisle_name': product.aisle.aisle,
                'department_id': product.department_id,
                'department_name': product.department.department
            } for product in products.items]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500