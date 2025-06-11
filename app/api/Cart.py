# c:\Murali\fresh_retail_system\app\api\cart.py
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from ..extensions import db  # Corrected: Import db from extensions
from ..models import Cart, CartItem, Products
from sqlalchemy.exc import IntegrityError

cart_bp = Blueprint('cart', __name__, url_prefix='/cart')

def _calculate_cart_total(cart_id):
    """Helper function to recalculate the total amount for a cart."""
    cart = Cart.query.get(cart_id)
    if not cart:
        return
    
    total = 0.0
    for item in cart.items:
        total += item.price_at_addition * item.quantity
    cart.total_amount = total
    db.session.commit()


@cart_bp.route('/items', methods=['POST'])
@login_required
def add_or_update_cart_item():
    """Add a product to the cart or update its quantity."""
    data = request.get_json()
    if not data or 'product_id' not in data or 'quantity' not in data:
        return jsonify({'error': 'Missing product_id or quantity'}), 400

    try:
        product_id = int(data['product_id'])
        quantity_to_add = int(data['quantity'])
    except ValueError:
        return jsonify({'error': 'Invalid product_id or quantity format'}), 400

    if quantity_to_add == 0: # No change if 0 quantity is explicitly sent to add
        return jsonify({'message': 'No change in cart for quantity 0'}), 200

    product = Products.query.get(product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    if product.price is None: # Ensure product has a price
        return jsonify({'error': 'Product price not set'}), 400

    # Find or create a cart for the current user
    cart = Cart.query.filter_by(user_id=current_user.user_id).first()
    if not cart:
        cart = Cart(user_id=current_user.user_id)
        db.session.add(cart)
        db.session.commit() # Commit to get cart.cart_id

    # Check if the item is already in the cart
    cart_item = CartItem.query.filter_by(cart_id=cart.cart_id, product_id=product_id).first()

    if cart_item:
        # Update existing item's quantity (REQ-ATC-010)
        cart_item.quantity += quantity_to_add
        if cart_item.quantity <= 0:
            db.session.delete(cart_item)
        else:
            db.session.add(cart_item)
    elif quantity_to_add > 0:
        # Add new item
        cart_item = CartItem(
            cart_id=cart.cart_id,
            product_id=product_id,
            quantity=quantity_to_add,
            price_at_addition=float(product.price) # Store current price
        )
        db.session.add(cart_item)
    
    db.session.commit()
    _calculate_cart_total(cart.cart_id) # Recalculate cart total

    return jsonify({'message': 'Cart updated successfully', 'cart_id': cart.cart_id}), 200


@cart_bp.route('', methods=['GET'])
@login_required
def view_cart():
    """View the contents of the current user's cart."""
    cart = Cart.query.filter_by(user_id=current_user.user_id).first()

    if not cart or not cart.items:
        return jsonify({'message': 'Your cart is empty.', 'items': [], 'total_amount': 0.0}), 200

    cart_items_data = []
    for item in cart.items:
        product = Products.query.get(item.product_id)
        if product: # Should always be true if data integrity is maintained
            cart_items_data.append({
                'product_id': item.product_id,
                'name': product.product_name,
                'quantity': item.quantity,
                'price_at_addition': item.price_at_addition, # Price when item was added
                'current_price': float(product.price) if product.price is not None else None, # Current product price
                'image_url': product.image_url,
                'subtotal': item.price_at_addition * item.quantity
            })
        else:
            # Handle rare case where product might have been deleted
            # Or log this as an inconsistency
            pass 

    return jsonify({
        'cart_id': cart.cart_id,
        'items': cart_items_data,
        'total_amount': cart.total_amount
    }), 200

@cart_bp.route('/items/<int:product_id>', methods=['PUT'])
@login_required
def update_cart_item_quantity(product_id):
    """Update the quantity of a specific item in the cart."""
    data = request.get_json()
    if not data or 'quantity' not in data:
        return jsonify({'error': 'Missing quantity'}), 400

    try:
        new_quantity = int(data['quantity'])
    except ValueError:
        return jsonify({'error': 'Invalid quantity format'}), 400

    cart = Cart.query.filter_by(user_id=current_user.user_id).first()
    if not cart:
        return jsonify({'error': 'Cart not found'}), 404

    cart_item = CartItem.query.filter_by(cart_id=cart.cart_id, product_id=product_id).first()

    if not cart_item:
        return jsonify({'error': 'Item not in cart'}), 404

    if new_quantity <= 0:
        db.session.delete(cart_item)
    else:
        cart_item.quantity = new_quantity
        db.session.add(cart_item)
    
    db.session.commit()
    _calculate_cart_total(cart.cart_id)

    if new_quantity <= 0:
        return jsonify({'message': f'Product ID {product_id} removed from cart.'}), 200
    else:
        return jsonify({
            'message': f'Quantity for product ID {product_id} updated to {new_quantity}.',
            'item': {'product_id': product_id, 'quantity': new_quantity, 'price_at_addition': cart_item.price_at_addition}
        }), 200

@cart_bp.route('/items/<int:product_id>', methods=['DELETE'])
@login_required
def remove_cart_item(product_id):
    """Remove a specific item from the cart."""
    cart = Cart.query.filter_by(user_id=current_user.user_id).first()
    if not cart:
        return jsonify({'error': 'Cart not found'}), 404

    cart_item = CartItem.query.filter_by(cart_id=cart.cart_id, product_id=product_id).first()

    if not cart_item:
        return jsonify({'error': 'Item not in cart'}), 404

    db.session.delete(cart_item)
    db.session.commit()
    _calculate_cart_total(cart.cart_id)

    return jsonify({
        'message': f'Product ID {product_id} removed from cart successfully.',
        'cart_id': cart.cart_id,
        'total_amount': cart.total_amount
    }), 200

@cart_bp.route('', methods=['DELETE'])
@login_required
def clear_cart():
    """Clear all items from the current user's cart."""
    cart = Cart.query.filter_by(user_id=current_user.user_id).first()

    if not cart:
        return jsonify({'message': 'Cart not found or already empty.'}), 200 # Or 404 if preferred

    # Delete all items associated with this cart
    # The cascade='all, delete-orphan' on Cart.items relationship should handle this,
    # but explicit deletion of CartItems is safer if cascade isn't perfectly set up or understood.
    CartItem.query.filter_by(cart_id=cart.cart_id).delete()
    
    cart.total_amount = 0.0
    db.session.add(cart) # To update total_amount
    db.session.commit()

    return jsonify({'message': 'Cart cleared successfully.', 'cart_id': cart.cart_id}), 200