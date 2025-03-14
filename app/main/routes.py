from flask import render_template, request, redirect, url_for, flash, current_app
from . import main
from ..models import Products, Departments, Aisle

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
def cart():
    return render_template('main/cart.html')

@main.route('/checkout')
def checkout():
    return render_template('main/checkout.html')

@main.route('/orders')
def orders():
    return render_template('main/orders.html') 