import click
from .extensions import db
from .models.users import Users

def register_commands(app):
    """Register CLI commands with the Flask app."""

    @app.cli.command('create-user')
    @click.option('--username', required=True, help='Username for the new user.')
    @click.option('--password', required=True, prompt=True, hide_input=True, confirmation_prompt=True, help='Password for the new user.')
    @click.option('--email', required=True, help='Email for the new user.')
    @click.option('--admin', is_flag=True, help='Make the new user an admin.')
    def create_user_command(username, password, email, admin):
        """Creates a new user with a plain-text password."""
        if Users.query.filter_by(username=username).first():
            click.echo(f"Error: User '{username}' already exists.")
            return

        # Storing password as plain text as per project requirements for recommendation system testing.
        new_user = Users(username=username, password_hash=password, email=email, is_admin=admin)
        db.session.add(new_user)
        db.session.commit()
        
        click.echo(f"✅ Success: {'Admin user' if admin else 'User'} '{username}' created.")

    @app.cli.command('make-admin')
    @click.argument('username')
    def make_admin_command(username):
        """Assigns admin privileges to an existing user."""
        user = Users.query.filter_by(username=username).first()
        if not user:
            click.echo(f"Error: User '{username}' not found.")
            return

        user.is_admin = True
        db.session.commit()
        click.echo(f"✅ Success: User '{username}' has been granted admin privileges.")