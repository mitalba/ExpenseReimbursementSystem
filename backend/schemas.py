from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

class UserBase(BaseModel):
    name: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(UserBase):
    id: int
    role_id: Optional[int] = None
    
    class Config:
        from_attributes = True

class ExpenseBase(BaseModel):
    amount: float
    category: str
    date: datetime
    description: Optional[str] = None

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(BaseModel):
    amount: Optional[float] = None
    category: Optional[str] = None
    date: Optional[str] = None
    description: Optional[str] = None

class Expense(ExpenseBase):
    id: int
    user_id: int
    bill_image: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class MonthlySummary(BaseModel):
    category: str
    total: float

class Operation(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    
    class Config:
        from_attributes = True

class Role(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    operations: List[Operation] = []
    
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role_id: Optional[int] = None

class UserWithRole(UserBase):
    id: int
    role_id: Optional[int] = None
    role: Optional[Role] = None
    
    class Config:
        from_attributes = True

class PasswordUpdate(BaseModel):
    current_password: str
    new_password: str