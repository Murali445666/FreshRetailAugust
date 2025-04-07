import pytest
from app.models import Users, Cart, CartItem, Products
from app.extensions import db
from datetime import datetime

@pytest.fixture
def test_user():
    user = Users(
        username='testuser',
        email='test@example.com',
        password_hash='test_hash'
    )
    return user

@pytest.fixture
def test_product():
    product = Products(
        product_id=1,
        name='Test Product',
        price=10.00
    )
    return product

@pytest.fixture
def test_cart(test_user):
    cart = Cart(user_id=test_user.user_id)
    return cart

def test_cart_creation(test_user):
    """Test creating a new cart"""
    cart = Cart(user_id=test_user.user_id)
    assert cart.user_id == test_user.user_id
    assert isinstance(cart.created_at, datetime)
    assert isinstance(cart.updated_at, datetime)

def test_cartitem_creation(test_cart, test_product):
    """Test creating a new cart item"""
    cart_item = CartItem(
        cart_id=test_cart.cart_id,
        product_id=test_product.product_id,
        quantity=2
    )
    assert cart_item.cart_id == test_cart.cart_id
    assert cart_item.product_id == test_product.product_id
    assert cart_item.quantity == 2
    assert isinstance(cart_item.created_at, datetime)
    assert isinstance(cart_item.updated_at, datetime)

def test_cartitem_default_quantity(test_cart, test_product):
    """Test cart item creation with default quantity"""
    cart_item = CartItem(
        cart_id=test_cart.cart_id,
        product_id=test_product.product_id
    )
    assert cart_item.quantity == 1

def test_cart_user_relationship(test_user):
    """Test the relationship between User and Cart"""
    cart = Cart(user_id=test_user.user_id)
    test_user.cart = cart
    assert test_user.cart == cart
    assert cart.user == test_user

def test_cart_cartitem_relationship(test_cart, test_product):
    """Test the relationship between Cart and CartItem"""
    cart_item = CartItem(
        cart_id=test_cart.cart_id,
        product_id=test_product.product_id,
        quantity=1
    )
    test_cart.items.append(cart_item)
    assert len(test_cart.items) == 1
    assert test_cart.items[0] == cart_item
    assert cart_item.cart == test_cart

def test_cartitem_product_relationship(test_cart, test_product):
    """Test the relationship between CartItem and Product"""
    cart_item = CartItem(
        cart_id=test_cart.cart_id,
        product_id=test_product.product_id,
        quantity=1
    )
    assert cart_item.product == test_product
    assert test_product.cart_items[0] == cart_item 