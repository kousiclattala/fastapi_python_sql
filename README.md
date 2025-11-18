# 🚀 FastAPI + SQLAlchemy Project — Full Explanation

This document explains each file and how all pieces fit together in a **FastAPI** project that uses **SQLAlchemy** as the ORM and **Pydantic** for data validation.

---

## 🗂️ Project Structure

```
fastapi_sql_project/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   └── routers/
│       └── user_router.py
│
└── .env
```

---

## ⚙️ 1. `config.py`

### Purpose

Handles **environment variables** such as database URLs and other configuration values.

### Code

```python
from pydantic import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str

    class Config:
        env_file = ".env"

settings = Settings()
```

### Explanation

- `BaseSettings` automatically loads values from the `.env` file.
- The `.env` file might look like:
  ```
  DATABASE_URL=sqlite:///./test.db
  ENVIRONMENT=development
  ```
- Access environment variables easily:
  ```python
  from .config import settings
  print(settings.DATABASE_URL)
  ```

---

## 🗃️ 2. `database.py`

### Purpose

Sets up **SQLAlchemy engine**, **session**, and **base class** for ORM models.

### Code

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import settings

SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency for FastAPI routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### Explanation

- **`create_engine`** — connects to the database.
- **`SessionLocal`** — creates a new DB session for each request.
- **`Base`** — used to define models.
- **`get_db()`** — dependency that opens a session for each request and closes it after.

---

## 👥 3. `models.py`

### Purpose

Defines **SQLAlchemy ORM models** (how your tables look in the database).

### Code

```python
from sqlalchemy import Column, Integer, String
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    city = Column(String)
```

### Explanation

- This defines a database table named `users`.
- Columns:
  - `id` — primary key, unique for each record.
  - `name` — user’s name (required).
  - `email` — must be unique and not empty.
  - `city` — optional field.
- When you run:
  ```python
  Base.metadata.create_all(bind=engine)
  ```
  it creates a table in your DB.

---

## 📦 4. `schemas.py`

### Purpose

Defines **Pydantic models** for data validation and API responses.

### Code

```python
from pydantic import BaseModel, EmailStr

class UserBase(BaseModel):
    name: str
    email: EmailStr
    city: str | None = None

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int

    class Config:
        orm_mode = True
```

### Explanation

- `UserBase`: shared fields for both create and response.
- `UserCreate`: input model for user creation.
- `UserResponse`: output model (includes `id`).
- `orm_mode = True`: lets Pydantic convert SQLAlchemy models → JSON.

---

## 🧰 5. `crud.py`

### Purpose

Implements all **database operations** (Create, Read, Delete, etc.).

### Code

```python
from sqlalchemy.orm import Session
from . import models, schemas

def get_users(db: Session):
    return db.query(models.User).all()

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(name=user.name, email=user.email, city=user.city)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
    return user
```

### Explanation

- **`get_users()`** → returns all users.
- **`get_user()`** → returns one user by ID.
- **`create_user()`** → adds a new user to the DB.
- **`delete_user()`** → removes a user by ID.
- `db.commit()` saves changes permanently.
- `db.refresh()` reloads the record with generated fields (like `id`).

---

## 🌐 6. `routers/user_router.py`

### Purpose

Defines **API endpoints** for user operations using FastAPI’s routing system.

### Code

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import schemas, crud, database

router = APIRouter(prefix="/user", tags=["Users"])

@router.get("/", response_model=list[schemas.UserResponse])
def list_users(db: Session = Depends(database.get_db)):
    return crud.get_users(db)

@router.post("/create", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    existing = db.query(crud.models.User).filter(crud.models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db, user)

@router.delete("/delete/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(database.get_db)):
    deleted = crud.delete_user(db, user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")
    return None
```

### Explanation

#### 🔹 `@router.get("/")`

- URL: `/user/`
- Returns all users.
- Uses the `UserResponse` schema for output.

#### 🔹 `@router.post("/create")`

- URL: `/user/create/`
- Creates a new user.
- Validates input with `UserCreate`.
- Checks for existing email before saving.
- Returns a `201 Created` response.

#### 🔹 `@router.delete("/delete/{user_id}")`

- URL: `/user/delete/{user_id}`
- Deletes the user by ID.
- Returns `204 No Content` on success or `404 Not Found` if missing.

---

## 🏁 7. `main.py`

### Purpose

The **entry point** of your FastAPI app.

### Code

```python
from fastapi import FastAPI
from .routers import user_router
from .database import Base, engine

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Management API")

# Include the user router
app.include_router(user_router.router)
```

### Explanation

- `Base.metadata.create_all()` → creates tables (only for dev; use Alembic for production).
- Registers the `/users` router.
- Run the app using:
  ```bash
  uvicorn app.main:app --reload
  ```

---

## 🧾 Example API Usage

### Create a User

**POST** `/users/`

```json
{
  "name": "Alice",
  "email": "alice@gmail.com",
  "city": "Berlin"
}
```

**Response (201):**

```json
{
  "id": 1,
  "name": "Alice",
  "email": "alice@gmail.com",
  "city": "Berlin"
}
```

---

### Get All Users

**GET** `/users/`

**Response:**

```json
[
  {
    "id": 1,
    "name": "Alice",
    "email": "alice@gmail.com",
    "city": "Berlin"
  }
]
```

---

### Delete a User

**DELETE** `/users/1`

**Response:**

```
204 No Content
```

---

## ✅ Summary

| Layer         | File             | Purpose                                 |
| ------------- | ---------------- | --------------------------------------- |
| Configuration | `config.py`      | Reads `.env` for database connection    |
| Database      | `database.py`    | Creates engine, session, and Base class |
| Models        | `models.py`      | Defines DB table structure              |
| Schemas       | `schemas.py`     | Validates request and response data     |
| CRUD          | `crud.py`        | Handles database operations             |
| Router        | `user_router.py` | Defines HTTP endpoints                  |
| Entry Point   | `main.py`        | Launches FastAPI app                    |

---

## 🧠 Notes for Production

- Use **Alembic** for migrations instead of `create_all()`.
- Add proper error handling and logging.
- Use async DB libraries (like `asyncpg` with SQLAlchemy 2.0) for scalability.
- Secure sensitive data using environment variables.

---

💡 **Congratulations!**  
You now understand every moving part of a modern FastAPI + SQLAlchemy project — from environment setup to request handling and database communication.
