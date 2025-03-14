from app import create_app, db
from app.models.users import Users
from werkzeug.security import generate_password_hash

def create_test_user():
    app = create_app('development')
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        
        # Check if test user already exists
        test_user = Users.query.filter_by(username='testuser').first()
        if not test_user:
            # Create test user
            test_user = Users(
                username='testuser',
                password_hash=generate_password_hash('testpass'),
                email='test@example.com',
                first_name='Test',
                last_name='User'
            )
            db.session.add(test_user)
            db.session.commit()
            print('Test user created successfully!')
        else:
            print('Test user already exists!')

if __name__ == '__main__':
    create_test_user() 