from ..extensions import db

class Products(db.Model):
    __tablename__ = 'products'
    
    product_id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(255))
    aisle_id = db.Column(db.Integer, db.ForeignKey('aisles.aisle_id'))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.department_id'))
    price = db.Column(db.Float, nullable=False, default=0.0)
    image_url = db.Column(db.String(255), nullable=True)
    
    # Relationships
    aisle = db.relationship('Aisle', back_populates='products')
    department = db.relationship('Departments', back_populates='products')
    order_items = db.relationship('OrdersProducts', back_populates='product', lazy=True)