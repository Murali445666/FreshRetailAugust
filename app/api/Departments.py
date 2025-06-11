from flask import Blueprint, jsonify, request
from ..models import Departments, Products, Aisle
from ..extensions import db

departments_bp = Blueprint('departments', __name__, url_prefix='/departments')

@departments_bp.route('', methods=['GET'])
def get_departments():
    """Get all departments"""
    try:
        departments = Departments.query.all()
        return jsonify({
            'departments': [{
                'id': dept.department_id,
                'name': dept.department
            } for dept in departments]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@departments_bp.route('/<int:dept_id>', methods=['GET'])
def get_department(dept_id):
    """Get a specific department"""
    try:
        department = Departments.query.get_or_404(dept_id)
        return jsonify({
            'id': department.department_id,
            'name': department.department
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 404

@departments_bp.route('/<int:dept_id>/products', methods=['GET'])
def get_department_products(dept_id):
    """Get all products in a department"""
    try:
        page = max(1, request.args.get('page', 1, type=int))
        per_page = min(100, max(1, request.args.get('per_page', 20, type=int)))
        department = Departments.query.get_or_404(dept_id)
        query = Products.query.filter_by(department_id=dept_id).join(Aisle)
        products_pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        return jsonify({
            'department_id': dept_id, 'department_name': department.department, 'page': page, 'per_page': per_page,
            'total_pages': products_pagination.pages, 'total_products': products_pagination.total,
            'products': [{'id': p.product_id, 'name': p.product_name, 'aisle_id': p.aisle_id, 'aisle_name': p.aisle.aisle} for p in products_pagination.items]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500