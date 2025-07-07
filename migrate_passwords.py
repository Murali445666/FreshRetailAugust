import sys
from app import create_app
from app.models.users import Users
from app.extensions import db
from werkzeug.security import generate_password_hash

def migrate_plain_text_passwords():
    """
    Scans the Users table for plain-text passwords and hashes them.
    This is a one-time migration script.
    """
    app = create_app()
    with app.app_context():
        # Process in batches to avoid loading the entire table into memory.
        page = 1
        per_page = 100  # Process 100 users at a time
        updated_count = 0
        
        print("Starting password migration for all users...")

        while True:
            # Paginate through users to manage memory usage
            users_to_process = Users.query.paginate(page=page, per_page=per_page, error_out=False)
            
            if not users_to_process.items:
                break # No more users to process

            users_updated_in_batch = False
            for user in users_to_process.items:
                # Heuristic to detect if password is NOT hashed.
                # Werkzeug hashes start with a method prefix like 'pbkdf2:sha256:'.
                # We assume any password without this prefix is plain text.
                if user.password_hash and not user.password_hash.startswith('pbkdf2:sha256'):
                    plain_text_password = user.password_hash
                    print(f"Updating password for user: {user.username} (ID: {user.user_id})")
                    user.password_hash = generate_password_hash(plain_text_password)
                    updated_count += 1
                    users_updated_in_batch = True

            # Commit after each batch to save progress
            if users_updated_in_batch:
                db.session.commit()
                print(f"--- Batch {page} committed. ---")
            
            page += 1

        print(f"\nMigration complete. Successfully updated {updated_count} user passwords.")

if __name__ == '__main__':
    # Confirmation prompt to prevent accidental runs
    if input("This script will permanently hash all plain-text passwords in the database. This is irreversible. Type 'yes' to continue: ").lower() == 'yes':
        migrate_plain_text_passwords()
    else:
        print("Migration cancelled.")