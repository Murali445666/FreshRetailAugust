from flask import Blueprint, jsonify, request
from ..models import Aisle, Products, Departments
from ..extensions import db

aisles_bp = Blueprint('aisles', __name__, url_prefix='/aisles')

@aisles_bp.route('', methods=['GET'])
def get_aisles():
    """Get all aisles"""
    try:
     aisles = Aisle.query.all()
     return jsonify({
        'aisles': [{
            'id': aisle.aisle_id,
            'name': aisle.aisle
        } for aisle in aisles]
    })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@aisles_bp.route('/<int:aisle_id>', methods=['GET'])
def get_aisle(aisle_id):
    """Get a specific aisle"""
    try:
     aisle = Aisle.query.get_or_404(aisle_id)
     return jsonify({
        'id': aisle.aisle_id,
            'name': aisle.aisle
    })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@aisles_bp.route('/<int:aisle_id>/products', methods=['GET'])
def get_aisle_products(aisle_id):
    """Get all products in an aisle"""
    try:
        # Validate and sanitize input parameters
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 20, type=int)))
        
        # Get aisle and validate it exists
        aisle = Aisle.query.get_or_404(aisle_id)
        
        # Build query with joins for related data
        query = Products.query.filter_by(aisle_id=aisle_id).join(Departments)
        
        # Apply pagination
        products_pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'aisle_id': aisle_id,
            'aisle_name': aisle.aisle,
            'page': page,
            'per_page': per_page,
            'total_pages': products_pagination.pages,
            'total_products': products_pagination.total,
            'products': [{'id': p.product_id, 'name': p.product_name, 'department_id': p.department_id, 'department_name': p.department.department} for p in products_pagination.items]
        })
    except Exception as e:
     return jsonify({'error': str(e)}), 500