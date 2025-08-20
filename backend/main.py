from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, date
from typing import List, Optional
import shutil
import os
import uuid

import models, schemas, auth
from database import get_db, engine
from permissions import check_permission

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Expense Reimbursement System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.post("/test-expense")
async def test_expense(
    amount: float = Form(...),
    category: str = Form(...),
    date: str = Form(...),
    description: str = Form(""),
    bill_image: Optional[UploadFile] = File(None)
):
    return {
        "amount": amount,
        "category": category,
        "date": date,
        "description": description,
        "has_image": bill_image is not None
    }

@app.post("/register", response_model=schemas.User)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Get default user role (id=1)
    user_role = db.query(models.Role).filter(models.Role.name == "user").first()
    
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        name=user.name, 
        email=user.email, 
        password=hashed_password,
        role_id=user_role.id if user_role else None
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/login", response_model=schemas.Token)
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user or not auth.verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = auth.create_access_token(data={"sub": db_user.email})
    return {"access_token": access_token, "token_type": "bearer"}

from datetime import datetime, date

from datetime import datetime, date

from fastapi import Form
from datetime import datetime, date
from typing import Optional

@app.post("/expenses", response_model=schemas.Expense)
async def create_expense(
    amount: str = Form(...),
    category: str = Form(...),
    date: str = Form(...),  # <-- force str input
    description: Optional[str] = Form(""),
    bill_image: Optional[UploadFile] = File(None),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    # Convert amount to float
    try:
        amount_float = float(amount)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid amount format")

    # Parse date manually
    try:
        if "-" in date:
            parsed_date = datetime.strptime(date, "%Y-%m-%d")
        elif "/" in date:
            parsed_date = datetime.strptime(date, "%d/%m/%Y")
        else:
            raise ValueError("Unsupported date format")
    except Exception:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid date format: {date}. Expected YYYY-MM-DD or DD/MM/YYYY",
        )

    # Handle file upload
    image_path = None
    if bill_image and bill_image.filename:
        file_extension = bill_image.filename.split(".")[-1]
        filename = f"{uuid.uuid4()}.{file_extension}"
        image_path = f"uploads/{filename}"
        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(bill_image.file, buffer)

    # Create expense
    db_expense = models.Expense(
        user_id=current_user.id,
        amount=amount_float,
        category=category,
        date=parsed_date,   # store as datetime in DB
        description=description or "",
        bill_image=image_path,
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense




def parse_date_param(date_str: Optional[str]) -> Optional[datetime]:
    if not date_str or not date_str.strip():
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None

@app.get("/expenses", response_model=List[schemas.Expense])
def get_expenses(
    category: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(models.Expense).filter(models.Expense.user_id == current_user.id)
    
    if category and category.strip():
        query = query.filter(models.Expense.category == category)
    
    start_dt = parse_date_param(start_date)
    if start_dt:
        query = query.filter(models.Expense.date >= start_dt)
    
    end_dt = parse_date_param(end_date)
    if end_dt:
        query = query.filter(models.Expense.date <= end_dt)
    
    return query.all()

@app.put("/expenses/{expense_id}", response_model=schemas.Expense)
def update_expense(
    expense_id: int,
    expense: schemas.ExpenseUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    db_expense = db.query(models.Expense).filter(
        models.Expense.id == expense_id,
        models.Expense.user_id == current_user.id
    ).first()
    
    if not db_expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    for field, value in expense.dict(exclude_unset=True).items():
        if field == "date" and value:
            # Convert string date to datetime
            try:
                if "-" in value:
                    value = datetime.strptime(value, "%Y-%m-%d")
                elif "/" in value:
                    value = datetime.strptime(value, "%d/%m/%Y")
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid date format: {value}")
        setattr(db_expense, field, value)
    
    db.commit()
    db.refresh(db_expense)
    return db_expense

@app.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    db_expense = db.query(models.Expense).filter(
        models.Expense.id == expense_id,
        models.Expense.user_id == current_user.id
    ).first()
    
    if not db_expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    db.delete(db_expense)
    db.commit()
    return {"message": "Expense deleted"}

@app.get("/expenses/summary", response_model=List[schemas.MonthlySummary])
def get_monthly_summary(
    month: int = Query(...),
    year: int = Query(...),
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    summary = db.query(
        models.Expense.category,
        func.sum(models.Expense.amount).label("total")
    ).filter(
        models.Expense.user_id == current_user.id,
        extract('month', models.Expense.date) == month,
        extract('year', models.Expense.date) == year
    ).group_by(models.Expense.category).all()
    
    return [{"category": item.category, "total": item.total} for item in summary]

@app.get("/admin/expenses", response_model=List[schemas.Expense])
def get_all_expenses(
    current_user: models.User = Depends(check_permission("view_all_expenses")),
    db: Session = Depends(get_db)
):
    return db.query(models.Expense).all()

@app.get("/users", response_model=List[schemas.UserWithRole])
def get_users(
    current_user: models.User = Depends(check_permission("manage_users")),
    db: Session = Depends(get_db)
):
    return db.query(models.User).all()

@app.put("/users/{user_id}", response_model=schemas.UserWithRole)
def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    current_user: models.User = Depends(check_permission("manage_users")),
    db: Session = Depends(get_db)
):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    for field, value in user_update.dict(exclude_unset=True).items():
        if field == "email" and value != db_user.email:
            # Check if email already exists
            existing_user = db.query(models.User).filter(models.User.email == value).first()
            if existing_user:
                raise HTTPException(status_code=400, detail="Email already exists")
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user

@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    current_user: models.User = Depends(check_permission("manage_users")),
    db: Session = Depends(get_db)
):
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(db_user)
    db.commit()
    return {"message": "User deleted successfully"}

@app.get("/roles", response_model=List[schemas.Role])
def get_roles(
    current_user: models.User = Depends(check_permission("manage_users")),
    db: Session = Depends(get_db)
):
    return db.query(models.Role).all()

@app.get("/profile", response_model=schemas.UserWithRole)
def get_profile(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Refresh user with role data
    user_with_role = db.query(models.User).filter(models.User.id == current_user.id).first()
    return user_with_role

@app.put("/profile", response_model=schemas.UserWithRole)
def update_profile(
    profile_update: schemas.UserUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Users can only update their name and email, not role
    allowed_fields = {"name", "email"}
    update_data = {k: v for k, v in profile_update.dict(exclude_unset=True).items() if k in allowed_fields}
    
    if "email" in update_data and update_data["email"] != current_user.email:
        existing_user = db.query(models.User).filter(models.User.email == update_data["email"]).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already exists")
    
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    return current_user

@app.put("/profile/password")
def update_password(
    password_update: schemas.PasswordUpdate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    if not auth.verify_password(password_update.current_password, current_user.password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    
    current_user.password = auth.get_password_hash(password_update.new_password)
    db.commit()
    return {"message": "Password updated successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)