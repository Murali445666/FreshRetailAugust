import sys
from app import create_app, db
from app.models import Users

def make_admin(username):
    """Assigns admin privileges to a user."""
    app = create_app()
    with app.app_context():
        user = Users.query.filter_by(username=username).first()
        if not user:
            print(f"Error: User '{username}' not found.")
            return

        user.is_admin = True
        db.session.commit()
        print(f"Success: User '{username}' has been granted admin privileges.")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python make_admin.py <username>")
        sys.exit(1)

    make_admin(sys.argv[1])