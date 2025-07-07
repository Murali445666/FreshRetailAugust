from flask import Blueprint, jsonify, request
from ..models import Orders
from ..extensions import db
from ..auth.decorators import admin_required

admin_bp = Blueprint('admin_api', __name__, url_prefix='/admin')

@admin_bp.route('/orders/<int:order_id>/payment', methods=['PUT'])
@admin_required
def validate_payment(order_id):
    """
    Allows an admin to mark an order as 'paid'.
    """
    data = request.get_json()
    if not data or data.get('status') != 'paid':
        return jsonify({'error': "Request body must be {'status': 'paid'}"}), 400

    order = Orders.query.get_or_404(order_id)

    if order.status != 'pending_payment':
        return jsonify({
            'error': 'Order is not pending payment.',
            'current_status': order.status
        }), 409  # HTTP 409 Conflict

    try:
        order.status = 'paid'
        db.session.commit()

        return jsonify({
            'message': 'Order status updated to paid.',
            'order_id': order.order_id,
            'new_status': order.status
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'An unexpected error occurred: {str(e)}'}), 500