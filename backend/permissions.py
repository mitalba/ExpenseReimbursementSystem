from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session
import models
from auth import get_current_user
from database import get_db

def check_permission(operation_name: str):
    def permission_checker(
        current_user: models.User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        if not current_user.role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User has no role assigned"
            )
        
        # Check if user's role has the required operation
        user_operations = [op.name for op in current_user.role.operations]
        
        if operation_name not in user_operations:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions for operation: {operation_name}"
            )
        
        return current_user
    
    return permission_checker