import os
from flask import Flask
from flask_login import LoginManager
from dotenv import load_dotenv
from .extensions import db, login_manager, migrate

# Load environment variables
load_dotenv()

def create_app(config_name='default'):
    # Initialize Flask app
    app = Flask(__name__, 
                static_folder='../static',
                static_url_path='/static')
    
    # Base configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev')
    app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'localhost')
    app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
    app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', 'root')
    app.config['MYSQL_DATABASE'] = 'instacart_db'
    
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
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    
    # Set up login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        from .models.users import Users
        return Users.query.get(int(user_id))
    
    # Register blueprints
    from .api.routes import api
    from .main.routes import main
    from .auth.routes import auth
    
    app.register_blueprint(api, url_prefix='/api/v1')
    app.register_blueprint(main, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/auth')
    
    # Import models
    from .models import Users, Departments, Aisle, Products, Orders, Cart, CartItem
    
    return app