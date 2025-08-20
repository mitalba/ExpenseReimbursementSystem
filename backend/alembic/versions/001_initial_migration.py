"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
import os
from datetime import datetime

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('password', sa.String(), nullable=False),
        sa.Column('role', sa.String(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)

    # Create expenses table
    op.create_table('expenses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('category', sa.String(), nullable=False),
        sa.Column('date', sa.DateTime(), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('bill_image', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_expenses_id'), 'expenses', ['id'], unique=False)
    
    # Auto-seed data after creating tables
    seed_data()

def seed_data():
    from passlib.context import CryptContext
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    bind = op.get_bind()
    session = Session(bind=bind)
    
    try:
        # Check if data already exists
        result = session.execute(sa.text("SELECT COUNT(*) FROM users")).scalar()
        if result > 0:
            print("Data already exists, skipping seeding")
            return
        
        # Insert sample users
        users_data = [
            {"name": "John Doe", "email": "john@example.com", "password": pwd_context.hash("password123"), "role": "user"},
            {"name": "Jane Smith", "email": "jane@example.com", "password": pwd_context.hash("password123"), "role": "user"},
            {"name": "Admin User", "email": "admin@example.com", "password": pwd_context.hash("admin123"), "role": "admin"}
        ]
        
        for user_data in users_data:
            session.execute(sa.text(
                "INSERT INTO users (name, email, password, role) VALUES (:name, :email, :password, :role)"
            ), user_data)
        
        # Insert sample expenses
        expenses_data = [
            {"user_id": 1, "amount": 50.0, "category": "Food", "date": datetime(2024, 1, 15), "description": "Team lunch", "created_at": datetime.utcnow()},
            {"user_id": 1, "amount": 25.0, "category": "Transport", "date": datetime(2024, 1, 16), "description": "Taxi fare", "created_at": datetime.utcnow()},
            {"user_id": 2, "amount": 100.0, "category": "Office Supplies", "date": datetime(2024, 1, 17), "description": "Stationery", "created_at": datetime.utcnow()},
            {"user_id": 2, "amount": 75.0, "category": "Food", "date": datetime(2024, 1, 18), "description": "Client dinner", "created_at": datetime.utcnow()},
        ]
        
        for expense_data in expenses_data:
            session.execute(sa.text(
                "INSERT INTO expenses (user_id, amount, category, date, description, created_at) VALUES (:user_id, :amount, :category, :date, :description, :created_at)"
            ), expense_data)
        
        session.commit()
        print("Sample data seeded successfully!")
        
    except Exception as e:
        print(f"Error seeding data: {e}")
        session.rollback()
    finally:
        session.close()

def downgrade() -> None:
    op.drop_index(op.f('ix_expenses_id'), table_name='expenses')
    op.drop_table('expenses')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')