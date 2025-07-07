from ..extensions import db

class Departments(db.Model):
    __tablename__ = 'departments'
    
    department_id = db.Column(db.Integer, primary_key=True)
    department = db.Column(db.String(255))
    
    # Relationship with products
    products = db.relationship('Products', back_populates='department', lazy=True)