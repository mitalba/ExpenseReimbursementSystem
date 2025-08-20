# Expense Reimbursement System

A complete expense management system built with FastAPI backend and React frontend.

## Features

### User Authentication
- User registration and login
- JWT token-based authentication

### Expense Management
- Add expenses with optional bill image upload
- Edit and delete expenses
- List expenses with filters (category, date range)
- Monthly expense summary with category-wise totals

### Frontend Pages
- Login & Register pages
- Add Expense form with image upload
- Expense list with edit/delete actions
- Dashboard with category-wise pie chart

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL, Alembic
- **Frontend**: React, Chart.js, Axios
- **Database**: PostgreSQL with Alembic migrations

## Setup Instructions

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Generate a secure SECRET_KEY:
```bash
# Using Python
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Or using OpenSSL
openssl rand -hex 32
```

4. Configure environment variables in `.env`:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=expense_db
DB_USER=your_db_username
DB_PASSWORD=your_db_password
SECRET_KEY=your-generated-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

5. Run database migrations (includes automatic seeding):
```bash
alembic upgrade head
```

6. Start the server:
```bash
python main.py
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

## Database Schema

### Users Table
- id (Primary Key)
- name
- email (Unique)
- password (Hashed)
- role

### Expenses Table
- id (Primary Key)
- user_id (Foreign Key)
- amount
- category
- date
- description
- bill_image
- created_at

## API Endpoints

- `POST /register` - User registration
- `POST /login` - User login
- `POST /expenses` - Create expense
- `GET /expenses` - Get expenses with filters
- `PUT /expenses/{id}` - Update expense
- `DELETE /expenses/{id}` - Delete expense
- `GET /expenses/summary` - Monthly summary

## Sample Users (from seeder)

- john@example.com / password123
- jane@example.com / password123
- admin@example.com / admin123

## Usage

1. Register a new account or use sample credentials
2. Login to access the dashboard
3. Add expenses using the form
4. View and manage expenses in the expense list
5. Check monthly summaries in the dashboard