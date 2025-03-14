from flask import Blueprint, jsonify, request
from ..models import Aisle, Products, Departments, Users, Orders, OrdersProducts
from ..extensions import db
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash

api = Blueprint('api', __name__, url_prefix='/api/v1')

# Health Check
@api.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})

# Department Routes
@api.route('/departments', methods=['GET'])
def get_departments():
    """Get all departments"""
    try:
        departments = Departments.query.all()
        return jsonify({
            'departments': [{
                'id': dept.department_id,
                'name': dept.department
            } for dept in departments]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/departments/<int:dept_id>', methods=['GET'])
def get_department(dept_id):
    """Get a specific department"""
    try:
        department = Departments.query.get_or_404(dept_id)
        return jsonify({
            'id': department.department_id,
            'name': department.department
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@api.route('/departments/<int:dept_id>/products', methods=['GET'])
def get_department_products(dept_id):
    """Get all products in a department"""
    try:
        # Validate and sanitize input parameters
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 20, type=int)))
        
        # Get department and validate it exists
        department = Departments.query.get_or_404(dept_id)
        
        # Build query with joins for related data
        query = Products.query.filter_by(department_id=dept_id).join(Aisle)
        
        # Apply pagination
        products = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'department_id': dept_id,
            'department_name': department.department,
            'page': page,
            'per_page': per_page,
            'total_pages': products.pages,
            'total_products': products.total,
            'products': [{
                'id': product.product_id,
                'name': product.product_name,
                'aisle_id': product.aisle_id,
                'aisle_name': product.aisle.aisle
            } for product in products.items]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Aisle Routes
@api.route('/aisles', methods=['GET'])
def get_aisles():
    """Get all aisles"""
    try:
        aisles = Aisle.query.all()
        return jsonify({
            'aisles': [{
                'id': aisle.aisle_id,
                'name': aisle.aisle
            } for aisle in aisles]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/aisles/<int:aisle_id>', methods=['GET'])
def get_aisle(aisle_id):
    """Get a specific aisle"""
    try:
        aisle = Aisle.query.get_or_404(aisle_id)
        return jsonify({
            'id': aisle.aisle_id,
            'name': aisle.aisle
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@api.route('/aisles/<int:aisle_id>/products', methods=['GET'])
def get_aisle_products(aisle_id):
    """Get all products in an aisle"""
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
        return jsonify({'error': str(e)}), 500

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

# User Routes
@api.route('/users', methods=['GET'])
def get_users():
    """Get all users"""
    try:
        users = Users.query.all()
        return jsonify({
            'users': [{
                'id': user.user_id,
                'username': user.username,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'email': user.email,
                'city': user.city,
                'state': user.state,
                'zip_code': user.zip_code
            } for user in users]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user"""
    try:
        user = Users.query.get_or_404(user_id)
        return jsonify({
            'id': user.user_id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
            'city': user.city,
            'state': user.state,
            'zip_code': user.zip_code
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@api.route('/users', methods=['POST'])
def create_user():
    """Create a new user"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        required_fields = ['username', 'password', 'email']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Check if username already exists
        if Users.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        # Create new user
        new_user = Users(
            username=data['username'],
            password_hash=generate_password_hash(data['password']),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            email=data['email'],
            city=data.get('city'),
            state=data.get('state'),
            zip_code=data.get('zip_code')
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({
            'message': 'User created successfully',
            'user': {
                'id': new_user.user_id,
                'username': new_user.username,
                'email': new_user.email,
                'first_name': new_user.first_name,
                'last_name': new_user.last_name,
                'city': new_user.city,
                'state': new_user.state,
                'zip_code': new_user.zip_code
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update an existing user"""
    try:
        user = Users.query.get_or_404(user_id)
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update fields if provided
        if 'username' in data:
            if Users.query.filter_by(username=data['username']).first():
                return jsonify({'error': 'Username already exists'}), 400
            user.username = data['username']
        
        if 'password' in data:
            user.password_hash = generate_password_hash(data['password'])
        
        if 'first_name' in data:
            user.first_name = data['first_name']
        
        if 'last_name' in data:
            user.last_name = data['last_name']
        
        if 'email' in data:
            user.email = data['email']
        
        if 'city' in data:
            user.city = data['city']
        
        if 'state' in data:
            user.state = data['state']
        
        if 'zip_code' in data:
            user.zip_code = data['zip_code']
        
        db.session.commit()
        
        return jsonify({
            'message': 'User updated successfully',
            'user': {
                'id': user.user_id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'city': user.city,
                'state': user.state,
                'zip_code': user.zip_code
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    try:
        user = Users.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User deleted successfully',
            'user_id': user_id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api.route('/users/<int:user_id>/orders', methods=['GET'])
def get_user_orders(user_id):
    """Get all orders for a specific user"""
    try:
        # Validate user exists
        user = Users.query.get_or_404(user_id)
        
        # Get all orders for the user
        orders = Orders.query.filter_by(user_id=user_id).all()
        
        return jsonify({
            'user_id': user_id,
            'orders': [{
                'id': order.order_id,
                'order_number': order.order_number,
                'order_dow': order.order_dow,
                'order_hour_of_day': order.order_hour_of_day,
                'days_since_prior_order': order.days_since_prior_order
            } for order in orders]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/users/<int:user_id>/orders/<int:order_id>/products', methods=['GET'])
def get_user_order_products(user_id, order_id):
    """Get all products in a user's order"""
    try:
        # Validate user exists
        user = Users.query.get_or_404(user_id)
        
        # Validate order exists and belongs to user
        order = Orders.query.filter_by(user_id=user_id, order_id=order_id).first_or_404()
        
        # Get all products in the order
        order_products = OrdersProducts.query.filter_by(order_id=order_id).all()
        
        return jsonify({
            'user_id': user_id,
            'order_id': order_id,
            'products': [{
                'id': op.product_id,
                'name': Products.query.get(op.product_id).product_name,
                'add_to_cart_order': op.add_to_cart_order,
                'reordered': op.reordered
            } for op in order_products]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Order Routes
@api.route('/orders', methods=['GET'])
def get_orders():
    """Get all orders"""
    try:
        orders = Orders.query.all()
        return jsonify({
            'orders': [{
                'id': order.order_id,
                'user_id': order.user_id,
                'order_number': order.order_number,
                'order_dow': order.order_dow,
                'order_hour_of_day': order.order_hour_of_day,
                'days_since_prior_order': order.days_since_prior_order
            } for order in orders]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get a specific order with its products"""
    try:
        order = Orders.query.get_or_404(order_id)
        
        # Get products in the order
        order_products = OrdersProducts.query.filter_by(order_id=order_id).join(
            Products, OrdersProducts.product_id == Products.product_id
        ).all()
        
        return jsonify({
            'id': order.order_id,
            'user_id': order.user_id,
            'order_number': order.order_number,
            'order_dow': order.order_dow,
            'order_hour_of_day': order.order_hour_of_day,
            'days_since_prior_order': order.days_since_prior_order,
            'products': [{
                'id': op.product_id,
                'name': Products.query.get(op.product_id).product_name,
                'add_to_cart_order': op.add_to_cart_order,
                'reordered': op.reordered
            } for op in order_products]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api.route('/orders', methods=['POST'])
def create_order():
    """Create a new order"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        required_fields = ['user_id', 'order_number', 'order_dow', 'order_hour_of_day']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate user exists
        user = Users.query.get(data['user_id'])
        if not user:
            return jsonify({'error': 'Invalid user_id'}), 400
        
        # Create new order
        new_order = Orders(
            user_id=data['user_id'],
            order_number=data['order_number'],
            order_dow=data['order_dow'],
            order_hour_of_day=data['order_hour_of_day'],
            days_since_prior_order=data.get('days_since_prior_order', 0)
        )
        
        db.session.add(new_order)
        db.session.commit()
        
        return jsonify({
            'message': 'Order created successfully',
            'order': {
                'id': new_order.order_id,
                'user_id': new_order.user_id,
                'order_number': new_order.order_number,
                'order_dow': new_order.order_dow,
                'order_hour_of_day': new_order.order_hour_of_day,
                'days_since_prior_order': new_order.days_since_prior_order
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api.route('/orders/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    """Update an existing order"""
    try:
        order = Orders.query.get_or_404(order_id)
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update fields if provided
        if 'user_id' in data:
            user = Users.query.get(data['user_id'])
            if not user:
                return jsonify({'error': 'Invalid user_id'}), 400
            order.user_id = data['user_id']
        
        if 'order_number' in data:
            order.order_number = data['order_number']
        
        if 'order_dow' in data:
            order.order_dow = data['order_dow']
        
        if 'order_hour_of_day' in data:
            order.order_hour_of_day = data['order_hour_of_day']
        
        if 'days_since_prior_order' in data:
            order.days_since_prior_order = data['days_since_prior_order']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Order updated successfully',
            'order': {
                'id': order.order_id,
                'user_id': order.user_id,
                'order_number': order.order_number,
                'order_dow': order.order_dow,
                'order_hour_of_day': order.order_hour_of_day,
                'days_since_prior_order': order.days_since_prior_order
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@api.route('/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    """Delete an order"""
    try:
        order = Orders.query.get_or_404(order_id)
        db.session.delete(order)
        db.session.commit()
        
        return jsonify({
            'message': 'Order deleted successfully',
            'order_id': order_id
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500 