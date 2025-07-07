from ..extensions import db
from flask_login import UserMixin

class Users(db.Model, UserMixin):
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    email = db.Column(db.String(120), unique=True)
    city = db.Column(db.String(50))
    state = db.Column(db.String(50))
    zip_code = db.Column(db.String(10))
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    
    # Relationship with orders - Updated to use 'Orders'
    orders = db.relationship('Orders', back_populates='user', lazy=True)

    def get_id(self):
        """Return the user ID as a string"""
        return str(self.user_id)

    def check_password(self, password):
        """Check if the provided password matches the stored hash"""
        return self.password_hash == password

    def __repr__(self):
        return f'<User {self.username}>'