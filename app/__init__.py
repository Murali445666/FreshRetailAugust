import os
from flask import Flask
from flask_login import LoginManager
from dotenv import load_dotenv
from .extensions import db

# Load environment variables
load_dotenv()

def create_app(config_name='default'):
    # Initialize Flask app
    app = Flask(__name__)
    
    # Base configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev')
    app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'localhost')
    app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
    app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', 'root')
    app.config['MYSQL_DATABASE'] = 'instacart_db'  # Use instacart_db directly
    
    # Environment-specific configuration
    if config_name == 'testing':
        app.config['TESTING'] = True
        app.config['DEBUG'] = True
    elif config_name == 'production':
        app.config['DEBUG'] = False
    else:  # development
        app.config['DEBUG'] = True
    
    # Set database URI
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+mysqlconnector://{app.config['MYSQL_USER']}:{app.config['MYSQL_PASSWORD']}"
        f"@{app.config['MYSQL_HOST']}/{app.config['MYSQL_DATABASE']}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions with app
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    @login_manager.user_loader
    def load_user(user_id):
        from .models.users import Users
        return Users.query.get(int(user_id))
    
    # Register blueprints
    from .api import api
    from .main import main
    from .auth import auth
    app.register_blueprint(api)
    app.register_blueprint(main)
    app.register_blueprint(auth)
    
    # Import models after db initialization to avoid circular imports
    from .models import Users, Departments, Aisle, Products, Orders
        
    return app