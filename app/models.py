from flask_login import UserMixin
from .extensions import db
# Import models from the app.models package
# This relies on app/models/__init__.py correctly importing individual model files.
from .models.users import Users
from .models.aisle import Aisle
from .models.departments import Departments
from .models.products import Products
from .models.orders import Orders, OrdersProducts
from .models.cart import Cart, CartItem

# This makes the models available via `from app.models import Users, Cart, ...`
# if some code is importing directly from this file.
# Ideally, imports should be `from app.models.users import Users` or
# `from app.models import Users` (if __init__.py handles it).