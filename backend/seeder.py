from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
from auth import get_password_hash
from datetime import datetime

def seed_data():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(models.User).first():
            print("Data already exists, skipping seeding")
            return
        
        # Create sample users
        users_data = [
            {"name": "John Doe", "email": "john@example.com", "password": "password123", "role": "user"},
            {"name": "Jane Smith", "email": "jane@example.com", "password": "password123", "role": "user"},
            {"name": "Admin User", "email": "admin@example.com", "password": "admin123", "role": "admin"}
        ]
        
        users = []
        for user_data in users_data:
            user = models.User(
                name=user_data["name"],
                email=user_data["email"],
                password=get_password_hash(user_data["password"]),
                role=user_data["role"]
            )
            db.add(user)
            users.append(user)
        
        db.commit()
        
        # Create sample expenses
        expenses_data = [
            {"user_id": 1, "amount": 50.0, "category": "Food", "date": datetime(2024, 1, 15), "description": "Team lunch"},
            {"user_id": 1, "amount": 25.0, "category": "Transport", "date": datetime(2024, 1, 16), "description": "Taxi fare"},
            {"user_id": 2, "amount": 100.0, "category": "Office Supplies", "date": datetime(2024, 1, 17), "description": "Stationery"},
            {"user_id": 2, "amount": 75.0, "category": "Food", "date": datetime(2024, 1, 18), "description": "Client dinner"},
        ]
        
        for expense_data in expenses_data:
            expense = models.Expense(**expense_data)
            db.add(expense)
        
        db.commit()
        print("Sample data seeded successfully!")
        
    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()