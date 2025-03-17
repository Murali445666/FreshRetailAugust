from flask import Blueprint
from flask_login import LoginManager
from ..models import Users

auth = Blueprint('auth', __name__)
login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    return Users.query.get(int(user_id))

from . import routes

__all__ = ['auth'] 