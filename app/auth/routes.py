from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_user, logout_user, login_required
from ..models import Users
from ..extensions import db
from werkzeug.security import generate_password_hash

auth = Blueprint('auth', __name__, url_prefix='/auth')

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = Users.query.filter_by(username=username).first()
        
        if user and user.password_hash == password:  # Direct comparison since password is stored as plain text
            login_user(user)
            return redirect(url_for('main.index'))
        else:
            flash('Invalid username or password')
    
    return render_template('auth/login.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login')) 

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')

        # Basic validation
        if not username or not password or not email:
            flash('Username, password, and email are required.', 'danger')
            return render_template('auth/register.html')

        if Users.query.filter_by(username=username).first():
            flash('Username already exists.', 'warning')
            return render_template('auth/register.html')
        
        if Users.query.filter_by(email=email).first():
            flash('Email address already registered.', 'warning')
            return render_template('auth/register.html')

        # Create new user
        # Note: Your Users model expects password_hash.
        # Your create_test_user.py stores plain text, but for registration, hashing is better.
        new_user = Users(username=username, 
                         password_hash=generate_password_hash(password, method='pbkdf2:sha256'), 
                         email=email,
                         first_name=first_name,
                         last_name=last_name)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')