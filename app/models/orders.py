from app import db

class Orders(db.Model):
    __tablename__ = 'smaller_orders'
    
    order_id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.user_id'))
    eval_set = db.Column(db.Text)
    order_number = db.Column(db.BigInteger)
    order_dow = db.Column(db.BigInteger)
    order_hour_of_day = db.Column(db.BigInteger)
    days_since_prior_order = db.Column(db.Float)

class OrdersProducts(db.Model):
    __tablename__ = 'smaller_orders_products_prior'
    
    order_id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, primary_key=True)
    add_to_cart_order = db.Column(db.Integer)
    reordered = db.Column(db.Boolean)