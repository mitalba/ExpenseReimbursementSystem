"""Add RBAC tables

Revision ID: 002
Revises: 001
Create Date: 2024-01-02 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.orm import Session

# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Create operations table
    op.create_table('operations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create roles table
    op.create_table('roles',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create role_operations table (many-to-many)
    op.create_table('role_operations',
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column('operation_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['role_id'], ['roles.id'], ),
        sa.ForeignKeyConstraint(['operation_id'], ['operations.id'], ),
        sa.PrimaryKeyConstraint('role_id', 'operation_id')
    )
    
    # Add role_id to users table
    op.add_column('users', sa.Column('role_id', sa.Integer(), nullable=True))
    op.create_foreign_key('fk_users_role', 'users', 'roles', ['role_id'], ['id'])
    
    # Remove old role column
    op.drop_column('users', 'role')
    
    # Seed RBAC data
    seed_rbac_data()

def seed_rbac_data():
    bind = op.get_bind()
    session = Session(bind=bind)
    
    try:
        # Create operations
        operations = [
            {'name': 'create_expense', 'description': 'Create new expense'},
            {'name': 'view_expense', 'description': 'View expenses'},
            {'name': 'edit_expense', 'description': 'Edit own expenses'},
            {'name': 'delete_expense', 'description': 'Delete own expenses'},
            {'name': 'view_all_expenses', 'description': 'View all user expenses'},
            {'name': 'manage_users', 'description': 'Manage user accounts'},
        ]
        
        for op_data in operations:
            session.execute(sa.text(
                "INSERT INTO operations (name, description) VALUES (:name, :description)"
            ), op_data)
        
        # Create roles
        roles = [
            {'name': 'user', 'description': 'Regular user'},
            {'name': 'admin', 'description': 'Administrator'},
        ]
        
        for role_data in roles:
            session.execute(sa.text(
                "INSERT INTO roles (name, description) VALUES (:name, :description)"
            ), role_data)
        
        # Assign operations to roles
        # User role operations (id=1)
        user_operations = [1, 2, 3, 4]  # create, view, edit, delete own
        for op_id in user_operations:
            session.execute(sa.text(
                "INSERT INTO role_operations (role_id, operation_id) VALUES (1, :op_id)"
            ), {'op_id': op_id})
        
        # Admin role operations (id=2) - all operations
        admin_operations = [1, 2, 3, 4, 5, 6]  # all operations
        for op_id in admin_operations:
            session.execute(sa.text(
                "INSERT INTO role_operations (role_id, operation_id) VALUES (2, :op_id)"
            ), {'op_id': op_id})
        
        # Update existing users with roles
        session.execute(sa.text("UPDATE users SET role_id = 1 WHERE email IN ('john@example.com', 'jane@example.com')"))
        session.execute(sa.text("UPDATE users SET role_id = 2 WHERE email = 'admin@example.com'"))
        
        session.commit()
        print("RBAC data seeded successfully!")
        
    except Exception as e:
        print(f"Error seeding RBAC data: {e}")
        session.rollback()
    finally:
        session.close()

def downgrade() -> None:
    op.drop_constraint('fk_users_role', 'users', type_='foreignkey')
    op.drop_column('users', 'role_id')
    op.add_column('users', sa.Column('role', sa.String(), nullable=True))
    op.drop_table('role_operations')
    op.drop_table('roles')
    op.drop_table('operations')