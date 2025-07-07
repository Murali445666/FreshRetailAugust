from flask import render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from . import main
from ..extensions import db  # Import db directly from extensions
from ..models import Products, Departments, Aisle, Orders, OrdersProducts # Models are fine from ..models

@main.route('/')
def index():
    """Home page"""
    # Get departments for categories
    departments = Departments.query.all()
    
    # Get featured products
    featured_products = Products.query.join(Aisle).join(Departments).limit(6).all()
    
    return render_template('main/index.html',
                         departments=departments,
                         featured_products=featured_products)

@main.route('/products')
def products():
    """Products page with filtering and pagination"""
    # Get filter parameters
    department_id = request.args.get('department_id', type=int)
    aisle_id = request.args.get('aisle_id', type=int)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Get all departments and aisles for filters
    departments = Departments.query.all()
    aisles = Aisle.query.all()
    
    # Base query
    products_query = Products.query.join(Aisle).join(Departments)
    
    # Apply filters
    if department_id:
        products_query = products_query.filter(Products.department_id == department_id)
        # Get aisles for selected department
        aisles = Aisle.query.join(Products).filter(Products.department_id == department_id).distinct().all()
    
    if aisle_id:
        products_query = products_query.filter(Products.aisle_id == aisle_id)
    
    # Get paginated products
    products = products_query.paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('main/products.html',
                         products=products.items,
                         departments=departments,
                         aisles=aisles,
                         current_page=page,
                         total_pages=products.pages,
                         selected_department_id=department_id,
                         selected_aisle_id=aisle_id)

@main.route('/cart')
@login_required
def cart():
    """Display the user's shopping cart."""
    # Find the user's cart, which is an order with status 'cart'
    user_cart = Orders.query.filter_by(user_id=current_user.user_id, status='cart').first()
    
    cart_items = []
    total_amount = 0.0
    
    if user_cart:
        # Prepare item details for the template
        for item in user_cart.products:
            cart_items.append({
                'product_id': item.product_id,
                'product_name': item.product.product_name,
                'quantity': item.quantity,
                'price': item.product.price,
                'line_total': (item.product.price or 0.0) * item.quantity
            })
        total_amount = user_cart.total_amount or 0.0

    return render_template('main/cart.html', items=cart_items, total_amount=total_amount)

@main.route('/checkout')
@login_required
def checkout():
    """Display checkout page with order summary."""
    user_cart = Orders.query.filter_by(user_id=current_user.user_id, status='cart').first()

    cart_items = []
    total_amount = 0.0

    if user_cart:
        # This logic is identical to the /cart route, can be refactored later
        for item in user_cart.products:
            cart_items.append({
                'product_id': item.product_id,
                'product_name': item.product.product_name,
                'quantity': item.quantity,
                'price': item.product.price,
                'line_total': (item.product.price or 0.0) * item.quantity
            })
        total_amount = user_cart.total_amount or 0.0

    if not cart_items:
        flash("Your cart is empty, can't proceed to checkout.", "warning")
        return redirect(url_for('main.products'))

    return render_template('main/checkout.html', items=cart_items, total_amount=total_amount)

@main.route('/orders')
@login_required
def orders():
    """Display orders for the logged-in user."""
    user_orders = Orders.query.filter_by(user_id=current_user.user_id).order_by(Orders.order_number.desc()).all()
    
    orders_data = []
    if user_orders:
        for order in user_orders:
            # Fetch products for each order
            # Assuming OrdersProducts links orders to products
            # and Products table has product_name
            order_items = db.session.query(
                Products.product_name
            ).join(
                OrdersProducts, OrdersProducts.product_id == Products.product_id
            ).filter(
                OrdersProducts.order_id == order.order_id
            ).all()
            
            product_names = [item.product_name for item in order_items]
            orders_data.append({
                'order': order,
                'product_names': product_names
            })
            
    return render_template('main/orders.html', orders_data=orders_data)