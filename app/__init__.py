import os
from dotenv import load_dotenv
from flask import Flask, send_from_directory
from .extensions import db, login_manager, migrate
import datetime

# Load environment variables
load_dotenv()

# Custom Jinja2 filter for date formatting
def format_datetime(value, fmt='%Y-%m-%d %H:%M:%S'):
    """
    Formats a datetime object or the string "now".
    If 'value' is "now", it uses the current UTC datetime.
    """
    if value == "now":
        dt_obj = datetime.datetime.utcnow()
    elif isinstance(value, (datetime.datetime, datetime.date)):
        dt_obj = value
    else:
        return value # Return as is if not a recognized type or "now"
    
    return dt_obj.strftime(fmt)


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
        # Import here to break the circular dependency cycle.
        # This ensures that the app and db are initialized before models are imported.
        from .models.users import Users
        return Users.query.get(int(user_id))
    
    # Register blueprints
    from .api.routes import api
    from .main.routes import main
    from .auth.routes import auth
    from .admin.routes import admin_ui
    from .api.Cart import cart_bp
    from .api.Admin import admin_bp as admin_api_bp
    
    app.register_blueprint(api, url_prefix='/api/v1')
    app.register_blueprint(main, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(cart_bp, url_prefix='/api/v1/cart')
    app.register_blueprint(admin_api_bp, url_prefix='/api/v1/admin')
    
    # Define the root directory for external product images.
    # This directory should contain subfolders named by product_id,
    # e.g., C:/Murali/scrap/Product images for Ecommerce/2334/image.jpg
    PRODUCT_IMAGES_DIR = os.path.abspath('C:/Murali/scrap/Product images for Ecommerce')

    @app.route('/static/product_images/<path:filename>')
    def serve_product_image(filename):
        """Serves product images from the external directory."""
        return send_from_directory(PRODUCT_IMAGES_DIR, filename)

    # Initialize the admin interface
    admin_ui.init_app(app)

    # Register CLI commands
    from . import commands
    commands.register_commands(app)

    # The models are imported within their respective routes or in the user_loader.
    # A global import here is not necessary and can contribute to circular import issues.
    # from .models import Users, Departments, Aisle, Products, Orders, Cart, CartItem
    
    # Register custom Jinja2 filters
    app.jinja_env.filters['date'] = format_datetime
    
    return app