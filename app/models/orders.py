from ..extensions import db
from datetime import datetime
from .products import Products

class Orders(db.Model):
    __tablename__ = 'smaller_orders'
    
    order_id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.user_id'))
    eval_set = db.Column(db.Text, nullable=True) # Original dataset field
    
    # Fields that are null for an active cart
    order_number = db.Column(db.BigInteger, nullable=True)
    order_dow = db.Column(db.BigInteger, nullable=True)
    order_hour_of_day = db.Column(db.BigInteger, nullable=True)
    days_since_prior_order = db.Column(db.Float, nullable=True)

    # New fields for cart/order lifecycle from Phase 0 plan
    status = db.Column(db.String(50), nullable=False, default='cart')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    total_amount = db.Column(db.Float, nullable=True)

    # Relationship to the User model
    user = db.relationship('Users', back_populates='orders')

    # Relationship to the association object
    products = db.relationship('OrdersProducts', back_populates='order', lazy='dynamic', cascade="all, delete-orphan")

class OrdersProducts(db.Model):
    __tablename__ = 'smaller_orders_products_prior'
    
    order_id = db.Column(db.BigInteger, db.ForeignKey('smaller_orders.order_id'), primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.product_id'), primary_key=True)
    add_to_cart_order = db.Column(db.Integer, nullable=True) # Original dataset field
    reordered = db.Column(db.Boolean, nullable=True) # Original dataset field

    # New fields for cart/order lifecycle from Phase 0 plan
    quantity = db.Column(db.Integer, nullable=False, default=1)
    price_at_purchase = db.Column(db.Float, nullable=True)

    # Relationships
    order = db.relationship('Orders', back_populates='products')
    product = db.relationship('Products', back_populates='order_items')