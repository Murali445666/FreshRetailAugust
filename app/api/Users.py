from flask import Blueprint, jsonify, request
from ..models import Users, Orders, OrdersProducts, Products
from ..extensions import db
from werkzeug.security import generate_password_hash # Note: check_password_hash will be used in auth routes
from flask_login import login_required

users_bp = Blueprint('users', __name__, url_prefix='/users')

@users_bp.route('', methods=['GET'])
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

@users_bp.route('/<int:user_id>', methods=['GET'])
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

@users_bp.route('', methods=['POST'])
def create_user():
    data = request.get_json()
    
    if not data or not all(k in data for k in ['username', 'password', 'first_name', 'last_name', 'email']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if Users.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    if Users.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    # IMPORTANT: Hashing password as per plan
    hashed_password = generate_password_hash(data['password'])
    
    new_user = Users(
        username=data['username'],
        password_hash=hashed_password, # Store hashed password
        first_name=data['first_name'],
        last_name=data['last_name'],
        email=data['email'],
        city=data.get('city'),
        state=data.get('state'),
        zip_code=data.get('zip_code')
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({'message': 'User created successfully'}), 201

@users_bp.route('/<int:user_id>', methods=['PUT'])
@login_required # Assuming login_required will be set up
def update_user(user_id):
    user = Users.query.get_or_404(user_id)
    data = request.get_json()
    
    if 'username' in data:
        if Users.query.filter(Users.user_id != user_id, Users.username == data['username']).first(): # Corrected filter
            return jsonify({'error': 'Username already exists'}), 400
        user.username = data['username']
    
    if 'password' in data:
        # IMPORTANT: Hashing password as per plan
        user.password_hash = generate_password_hash(data['password'])
    
    if 'email' in data:
        if Users.query.filter(Users.user_id != user_id, Users.email == data['email']).first(): # Corrected filter
            return jsonify({'error': 'Email already exists'}), 400
        user.email = data['email']
    
    # Optional fields
    for field in ['first_name', 'last_name', 'city', 'state', 'zip_code']:
        if field in data:
            setattr(user, field, data[field])
            
    db.session.commit()
    return jsonify({'message': 'User updated successfully'})

@users_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    try:
        user = Users.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        return jsonify({'message': 'User deleted successfully', 'user_id': user_id})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@users_bp.route('/<int:user_id>/orders', methods=['GET'])
def get_user_orders(user_id):
    Users.query.get_or_404(user_id) # Validate user exists
    orders = Orders.query.filter_by(user_id=user_id).all()
    return jsonify({'user_id': user_id, 'orders': [{'id': o.order_id, 'order_number': o.order_number, 'order_dow': o.order_dow, 'order_hour_of_day': o.order_hour_of_day, 'days_since_prior_order': o.days_since_prior_order} for o in orders]})

@users_bp.route('/<int:user_id>/orders/<int:order_id>/products', methods=['GET'])
def get_user_order_products(user_id, order_id):
    Users.query.get_or_404(user_id)
    Orders.query.filter_by(user_id=user_id, order_id=order_id).first_or_404()
    order_products = OrdersProducts.query.filter_by(order_id=order_id).all()
    return jsonify({'user_id': user_id, 'order_id': order_id, 'products': [{'id': op.product_id, 'name': Products.query.get(op.product_id).product_name, 'add_to_cart_order': op.add_to_cart_order, 'reordered': op.reordered} for op in order_products]})