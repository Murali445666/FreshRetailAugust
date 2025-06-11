# c:\Murali\fresh_retail_system\app\api\Orders.py
from flask import Blueprint, jsonify, request
from ..models import Orders, OrdersProducts, Products, Users # Ensure all necessary models are imported
from ..extensions import db # Import db from extensions
from sqlalchemy.exc import IntegrityError

orders_bp = Blueprint('orders_api', __name__, url_prefix='/orders')

# Order Routes
@orders_bp.route('', methods=['GET'])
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

@orders_bp.route('/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get a specific order with its products"""
    try:
        order = Orders.query.get_or_404(order_id)
        
        # Get products in the order
        order_products_query = db.session.query(
            OrdersProducts.product_id,
            Products.product_name,
            OrdersProducts.add_to_cart_order,
            OrdersProducts.reordered
        ).join(
            Products, OrdersProducts.product_id == Products.product_id
        ).filter(
            OrdersProducts.order_id == order_id
        ).all()
        
        products_list = [{
            'id': op.product_id,
            'name': op.product_name,
            'add_to_cart_order': op.add_to_cart_order,
            'reordered': op.reordered
        } for op in order_products_query]
        
        return jsonify({
            'id': order.order_id,
            'user_id': order.user_id,
            'order_number': order.order_number,
            'order_dow': order.order_dow,
            'order_hour_of_day': order.order_hour_of_day,
            'days_since_prior_order': order.days_since_prior_order,
            'products': products_list
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500 # Changed to 500 for general exceptions

@orders_bp.route('', methods=['POST'])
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
        
        user = Users.query.get(data['user_id'])
        if not user:
            return jsonify({'error': 'Invalid user_id'}), 400
        
        new_order = Orders(
            user_id=data['user_id'],
            order_number=data['order_number'],
            order_dow=data['order_dow'],
            order_hour_of_day=data['order_hour_of_day'],
            days_since_prior_order=data.get('days_since_prior_order', 0) # Default if not provided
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

@orders_bp.route('/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    """Update an existing order"""
    # This route is less common for typical e-commerce orders once placed,
    # but provided based on the original structure.
    # Consider if this functionality is truly needed or if orders are immutable post-creation.
    order = Orders.query.get_or_404(order_id)
    # ... (implementation similar to create_order, but for updating fields)
    return jsonify({'message': 'Order update endpoint placeholder - implement if needed'}), 501

@orders_bp.route('/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    """Delete an order"""
    # Similar to PUT, consider if orders should be deletable or marked as 'cancelled'.
    order = Orders.query.get_or_404(order_id)
    # ... (implementation for deletion)
    return jsonify({'message': 'Order delete endpoint placeholder - implement if needed'}), 501