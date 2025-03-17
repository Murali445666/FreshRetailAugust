from app import create_app
from app.models import Users, db

def create_test_user():
    app = create_app()
    with app.app_context():
        # Check if test user already exists
        if Users.query.filter_by(username='testuser').first():
            print("Test user already exists")
            return
        
        # Create test user
        test_user = Users(
            username='testuser',
            password_hash='testpass',  # Store password as plain text
            first_name='Test',
            last_name='User',
            email='test@example.com',
            city='Test City',
            state='TS',
            zip_code='12345'
        )
        
        db.session.add(test_user)
        db.session.commit()
        print("Test user created successfully")

if __name__ == '__main__':
    create_test_user() 