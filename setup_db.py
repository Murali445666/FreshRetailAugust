from flask_migrate import Migrate, upgrade, init, migrate
from app import create_app
import os

def setup_database():
    app = create_app()
    
    with app.app_context():
        # Initialize migrations directory if it doesn't exist
        if not os.path.exists('migrations'):
            init()
        
        # Create initial migration
        migrate(message='Initial migration')
        
        # Apply migrations
        upgrade()
        
        print("Database setup completed successfully!")

if __name__ == '__main__':
    setup_database() 