from app.models import Cart, CartItem, Products
from app.extensions import db
from typing import List, Optional

class CartService:
    @staticmethod
    def get_or_create_cart(user_id: int) -> Cart:
        """Get existing cart or create a new one for the user"""
        cart = Cart.query.filter_by(user_id=user_id).first()
        if not cart:
            cart = Cart(user_id=user_id)
            db.session.add(cart)
            db.session.commit()
        return cart

    @staticmethod
    def add_item(user_id: int, product_id: int, quantity: int = 1) -> CartItem:
        """Add a product to the cart"""
        cart = CartService.get_or_create_cart(user_id)
        
        # Check if product already exists in cart
        cart_item = CartItem.query.filter_by(
            cart_id=cart.cart_id,
            product_id=product_id
        ).first()
        
        if cart_item:
            # Update quantity if product exists
            cart_item.quantity += quantity
        else:
            # Create new cart item if product doesn't exist
            cart_item = CartItem(
                cart_id=cart.cart_id,
                product_id=product_id,
                quantity=quantity
            )
            db.session.add(cart_item)
        
        db.session.commit()
        return cart_item

    @staticmethod
    def remove_item(user_id: int, product_id: int) -> bool:
        """Remove a product from the cart"""
        cart = CartService.get_or_create_cart(user_id)
        cart_item = CartItem.query.filter_by(
            cart_id=cart.cart_id,
            product_id=product_id
        ).first()
        
        if cart_item:
            db.session.delete(cart_item)
            db.session.commit()
            return True
        return False

    @staticmethod
    def update_quantity(user_id: int, product_id: int, quantity: int) -> Optional[CartItem]:
        """Update the quantity of a product in the cart"""
        cart = CartService.get_or_create_cart(user_id)
        cart_item = CartItem.query.filter_by(
            cart_id=cart.cart_id,
            product_id=product_id
        ).first()
        
        if cart_item:
            cart_item.quantity = quantity
            db.session.commit()
            return cart_item
        return None

    @staticmethod
    def get_cart_items(user_id: int) -> List[CartItem]:
        """Get all items in the user's cart"""
        cart = CartService.get_or_create_cart(user_id)
        return CartItem.query.filter_by(cart_id=cart.cart_id).all()

    @staticmethod
    def clear_cart(user_id: int) -> bool:
        """Remove all items from the cart"""
        cart = CartService.get_or_create_cart(user_id)
        CartItem.query.filter_by(cart_id=cart.cart_id).delete()
        db.session.commit()
        return True 