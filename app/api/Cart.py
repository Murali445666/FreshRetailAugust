from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from ..models import Orders, Products, OrdersProducts
from ..extensions import db
from sqlalchemy.orm.exc import NoResultFound

cart_bp = Blueprint('cart_api', __name__, url_prefix='/cart')

def _calculate_cart_total(cart):
    """Helper function to recalculate the total amount of a cart."""
    total = 0.0
    for item in cart.products:
        total += (item.product.price or 0.0) * item.quantity
    cart.total_amount = total
    return total

@cart_bp.route('', methods=['GET'])
@login_required
def view_cart():
    """
    View the contents of the current user's cart.
    Corresponds to: GET /cart
    """
    cart = Orders.query.filter_by(user_id=current_user.user_id, status='cart').first()

    if not cart:
        return jsonify({'items': [], 'total_amount': 0.0})

    cart_items = []
    for item in cart.products:
        cart_items.append({
            'product_id': item.product_id,
            'product_name': item.product.product_name,
            'quantity': item.quantity,
            'price': item.product.price,
            'line_total': (item.product.price or 0.0) * item.quantity
        })

    return jsonify({
        'items': cart_items,
        'total_amount': cart.total_amount or 0.0
    })

@cart_bp.route('/items', methods=['POST'])
@login_required
def add_or_update_item():
    """
    Add a product to the cart or update its quantity.
    Corresponds to: POST /cart/items
    """
    data = request.get_json()
    if not data or 'product_id' not in data or 'quantity' not in data:
        return jsonify({'error': 'Missing product_id or quantity'}), 400

    product_id = data['product_id']
    quantity = int(data['quantity'])

    product = Products.query.get(product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404

    # Find or create a cart for the user
    cart = Orders.query.filter_by(user_id=current_user.user_id, status='cart').first()
    if not cart:
        cart = Orders(user_id=current_user.user_id, status='cart')
        db.session.add(cart)
        db.session.flush() # Flush to get the cart.order_id

    # Check if the item is already in the cart
    cart_item = cart.products.filter_by(product_id=product_id).first()

    if cart_item:
        if quantity > 0:
            cart_item.quantity = quantity
            message = 'Cart item quantity updated.'
        else:
            db.session.delete(cart_item)
            message = 'Cart item removed.'
    elif quantity > 0:
        cart_item = OrdersProducts(
            order_id=cart.order_id,
            product_id=product_id,
            quantity=quantity,
            add_to_cart_order=0,  # Provide a default value
            reordered=False         # Provide a default value
        )
        db.session.add(cart_item)
        message = 'Item added to cart.'
    else:
        return jsonify({'error': 'Quantity must be positive to add a new item.'}), 400

    _calculate_cart_total(cart)
    db.session.commit()

    return jsonify({'message': message, 'total_amount': cart.total_amount})

@cart_bp.route('/items/<int:product_id>', methods=['DELETE'])
@login_required
def remove_item(product_id):
    """
    Remove a single item from the cart.
    Corresponds to: DELETE /cart/items/<int:product_id>
    """
    cart = Orders.query.filter_by(user_id=current_user.user_id, status='cart').first()
    if not cart:
        return jsonify({'error': 'Cart not found'}), 404

    item_to_delete = cart.products.filter_by(product_id=product_id).first()
    if not item_to_delete:
        return jsonify({'error': 'Item not in cart'}), 404

    db.session.delete(item_to_delete)
    _calculate_cart_total(cart)
    db.session.commit()

    return jsonify({'message': 'Item removed successfully', 'total_amount': cart.total_amount})

@cart_bp.route('', methods=['DELETE'])
@login_required
def clear_cart():
    """
    Remove all items from the cart.
    Corresponds to: DELETE /cart
    """
    cart = Orders.query.filter_by(user_id=current_user.user_id, status='cart').first()
    if not cart:
        return jsonify({'error': 'Cart not found'}), 404

    # The cascade="all, delete-orphan" on the relationship handles this
    for item in cart.products.all():
        db.session.delete(item)

    cart.total_amount = 0.0
    db.session.commit()

    return jsonify({'message': 'Cart cleared successfully'})