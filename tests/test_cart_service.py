import pytest
from app.services.cart_service import CartService
from app.models import Cart, CartItem, Products, Users
from app.extensions import db

@pytest.fixture
def test_user():
    user = Users(
        username='testuser',
        email='test@example.com',
        password_hash='test_hash'
    )
    db.session.add(user)
    db.session.commit()
    return user

@pytest.fixture
def test_product():
    product = Products(
        product_id=1,
        name='Test Product',
        price=10.00
    )
    db.session.add(product)
    db.session.commit()
    return product

@pytest.fixture
def test_cart(test_user):
    cart = Cart(user_id=test_user.user_id)
    db.session.add(cart)
    db.session.commit()
    return cart

def test_get_or_create_cart(test_user):
    """Test getting or creating a cart"""
    # Test creating new cart
    cart = CartService.get_or_create_cart(test_user.user_id)
    assert cart.user_id == test_user.user_id
    
    # Test getting existing cart
    existing_cart = CartService.get_or_create_cart(test_user.user_id)
    assert existing_cart.cart_id == cart.cart_id

def test_add_item(test_user, test_product):
    """Test adding items to cart"""
    # Test adding single item
    cart_item = CartService.add_item(test_user.user_id, test_product.product_id)
    assert cart_item.product_id == test_product.product_id
    assert cart_item.quantity == 1
    
    # Test adding same item again (should update quantity)
    updated_item = CartService.add_item(test_user.user_id, test_product.product_id)
    assert updated_item.quantity == 2
    
    # Test adding with specific quantity
    new_item = CartService.add_item(test_user.user_id, test_product.product_id, quantity=3)
    assert new_item.quantity == 5  # 2 + 3

def test_remove_item(test_user, test_product):
    """Test removing items from cart"""
    # Add item first
    CartService.add_item(test_user.user_id, test_product.product_id)
    
    # Test removing existing item
    result = CartService.remove_item(test_user.user_id, test_product.product_id)
    assert result is True
    
    # Verify item is removed
    cart_items = CartService.get_cart_items(test_user.user_id)
    assert len(cart_items) == 0
    
    # Test removing non-existing item
    result = CartService.remove_item(test_user.user_id, 999)
    assert result is False

def test_update_quantity(test_user, test_product):
    """Test updating item quantities"""
    # Add item first
    CartService.add_item(test_user.user_id, test_product.product_id)
    
    # Test updating existing item
    updated_item = CartService.update_quantity(test_user.user_id, test_product.product_id, 5)
    assert updated_item.quantity == 5
    
    # Test updating non-existing item
    result = CartService.update_quantity(test_user.user_id, 999, 1)
    assert result is None

def test_get_cart_items(test_user, test_product):
    """Test getting all cart items"""
    # Add multiple items
    CartService.add_item(test_user.user_id, test_product.product_id, 2)
    
    # Get cart items
    cart_items = CartService.get_cart_items(test_user.user_id)
    assert len(cart_items) == 1
    assert cart_items[0].quantity == 2
    assert cart_items[0].product_id == test_product.product_id

def test_clear_cart(test_user, test_product):
    """Test clearing the entire cart"""
    # Add items first
    CartService.add_item(test_user.user_id, test_product.product_id, 2)
    
    # Clear cart
    result = CartService.clear_cart(test_user.user_id)
    assert result is True
    
    # Verify cart is empty
    cart_items = CartService.get_cart_items(test_user.user_id)
    assert len(cart_items) == 0 