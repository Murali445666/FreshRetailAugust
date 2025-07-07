import unittest
import json
from app import create_app, db
from app.models import Users, Products, Orders

class TestAdminAPI(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # Create users
        self.admin_user = Users(
            username='adminuser',
            password_hash='adminpass',
            email='admin@example.com',
            is_admin=True
        )
        self.normal_user = Users(
            username='testuser',
            password_hash='testpass',
            email='test@example.com'
        )
        db.session.add_all([self.admin_user, self.normal_user])
        db.session.commit()

        # Create an order that is pending payment
        self.pending_order = Orders(
            user_id=self.normal_user.user_id,
            status='pending_payment',
            total_amount=20.0
        )
        db.session.add(self.pending_order)
        db.session.commit()

        # Create an order that is already paid to test conflict
        self.paid_order = Orders(
            user_id=self.normal_user.user_id,
            status='paid',
            total_amount=30.0
        )
        db.session.add(self.paid_order)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def _login(self, username, password):
        """Helper function to log in a user."""
        return self.client.post(
            '/auth/login',
            data=dict(username=username, password=password),
            follow_redirects=True
        )

    def test_validate_payment_success(self):
        """Test an admin successfully validating a payment."""
        self._login('adminuser', 'adminpass')
        response = self.client.put(
            f'/api/v1/admin/orders/{self.pending_order.order_id}/payment',
            data=json.dumps({'status': 'paid'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['message'], 'Order status updated to paid.')
        self.assertEqual(data['new_status'], 'paid')

        # Verify in DB
        order = Orders.query.get(self.pending_order.order_id)
        self.assertEqual(order.status, 'paid')

    def test_validate_payment_not_admin(self):
        """Test a non-admin user trying to validate a payment."""
        self._login('testuser', 'testpass')
        response = self.client.put(
            f'/api/v1/admin/orders/{self.pending_order.order_id}/payment',
            data=json.dumps({'status': 'paid'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 403)  # Forbidden

    def test_validate_payment_not_logged_in(self):
        """Test an unauthenticated user trying to validate a payment."""
        response = self.client.put(
            f'/api/v1/admin/orders/{self.pending_order.order_id}/payment',
            data=json.dumps({'status': 'paid'}),
            content_type='application/json'
        )
        # Flask-Login's @login_required redirects to the login page by default
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/auth/login'))

    def test_validate_payment_wrong_status(self):
        """Test validating an order that is not 'pending_payment'."""
        self._login('adminuser', 'adminpass')
        response = self.client.put(
            f'/api/v1/admin/orders/{self.paid_order.order_id}/payment',
            data=json.dumps({'status': 'paid'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 409)  # Conflict
        data = response.get_json()
        self.assertEqual(data['error'], 'Order is not pending payment.')

    def test_validate_payment_bad_payload(self):
        """Test validating with an incorrect payload."""
        self._login('adminuser', 'adminpass')
        response = self.client.put(
            f'/api/v1/admin/orders/{self.pending_order.order_id}/payment',
            data=json.dumps({'status': 'shipped'}),  # Invalid status
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)  # Bad Request

if __name__ == '__main__':
    unittest.main(verbosity=2)