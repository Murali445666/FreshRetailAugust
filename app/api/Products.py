# app/api/products.py
from flask import Blueprint, jsonify, request
from ..models import Products, Aisle, Departments
from ..extensions import db
from sqlalchemy.exc import IntegrityError

products_bp = Blueprint('products', __name__)

@products_bp.route('', methods=['GET'])
def get_products():
    # ... (rest of the get_products function)
    pass

@products_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    # ... (rest of the get_product function)
    pass

# ... (other product-related routes)
