from ..extensions import db # Corrected import
from datetime import datetime

class Cart(db.Model):
    __tablename__ = 'cart'
    
    cart_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    # Relationship with CartItems
    items = db.relationship('CartItem', backref='cart', lazy=True, cascade='all, delete-orphan')
    
    def __init__(self, user_id, total_amount=0.0): 
        self.user_id = user_id
        self.total_amount = total_amount

class CartItem(db.Model):
    __tablename__ = 'cart_item'
    
    cart_item_id = db.Column(db.Integer, primary_key=True)
    cart_id = db.Column(db.Integer, db.ForeignKey('cart.cart_id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.product_id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    price_at_addition = db.Column(db.Float, nullable=False) 
    
    # Relationship with Products
    product = db.relationship('Products', backref='cart_items')
    
    def __init__(self, cart_id, product_id, price_at_addition, quantity=1): # Add price_at_addition back
        self.cart_id = cart_id
        self.product_id = product_id
        self.price_at_addition = price_at_addition
        self.quantity = quantity