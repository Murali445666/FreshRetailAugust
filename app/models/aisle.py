from ..extensions import db

class Aisle(db.Model):
    __tablename__ = 'aisles'
    
    aisle_id = db.Column(db.Integer, primary_key=True)
    aisle = db.Column(db.String(255))
    
    # Relationship with products
    products = db.relationship('Products', back_populates='aisle', lazy=True)