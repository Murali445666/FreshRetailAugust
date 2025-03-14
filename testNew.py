from app import create_app, db
from app.models import Users, Aisle, Departments, Products, Orders, OrdersProducts

def test_app():
    print("Starting test...")
    app = create_app()
    print("App created successfully")
    
    with app.app_context():
        print("Inside app context")
        try:
            print("Attempting database connection...")
            db.engine.connect()
            print("✅ Database connection successful")
            
            # Test querying each table
            print("\nTesting database queries...")
            users = Users.query.count()
            aisles = Aisle.query.count()
            departments = Departments.query.count()
            products = Products.query.count()
            orders = Orders.query.count()
            
            print(f"Found {users} users")
            print(f"Found {aisles} aisles")
            print(f"Found {departments} departments")
            print(f"Found {products} products")
            print(f"Found {orders} orders")
            
        except Exception as e:
            print("❌ Error:", str(e))

if __name__ == '__main__':
    test_app()