from flask import redirect, url_for, request
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user
from ..extensions import db
from ..models import Users, Products, Orders, Departments, Aisle

# Create a custom, secure AdminIndexView to protect the admin dashboard
class MyAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        # Redirect non-admins to the login page
        if not current_user.is_authenticated or not current_user.is_admin:
            return redirect(url_for('auth.login', next=request.url))
        return super(MyAdminIndexView, self).index()

# Create a custom, secure ModelView to protect all admin model views
class SecureModelView(ModelView):
    def is_accessible(self):
        """Check if the current user is an authenticated admin."""
        return current_user.is_authenticated and current_user.is_admin

    def _handle_view(self, name, **kwargs):
        """Override builtin _handle_view to redirect users if they don't have access."""
        if not self.is_accessible():
            return redirect(url_for('auth.login', next=request.url))

# --- Customize the display for each model in the admin panel ---

class UserAdminView(SecureModelView):
    # Don't display the password hash in the list view
    column_exclude_list = ['password_hash',]
    # Don't allow the password hash to be edited directly in forms
    form_excluded_columns = ['password_hash',]
    # Add a search box for username and email
    column_searchable_list = ['username', 'email']

class OrderAdminView(SecureModelView):
    # Customize columns in the list view
    column_list = ['order_id', 'user', 'status', 'total_amount', 'created_at']
    # Allow searching by user's username and order status
    column_searchable_list = ['user.username', 'status']
    # Allow filtering by status
    column_filters = ['status']
    # Make the 'status' field editable directly from the list view
    column_editable_list = ['status']

# Initialize Flask-Admin with a custom index view
admin_ui = Admin(name='Fresh Retail Admin', template_mode='bootstrap4', index_view=MyAdminIndexView())

# Add your models to the admin interface using the secure view
admin_ui.add_view(UserAdminView(Users, db.session))
admin_ui.add_view(SecureModelView(Products, db.session, category="Products"))
admin_ui.add_view(SecureModelView(Departments, db.session, category="Products"))
admin_ui.add_view(SecureModelView(Aisle, db.session, category="Products"))
admin_ui.add_view(OrderAdminView(Orders, db.session))