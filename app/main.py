from fastapi import FastAPI
from .database import Base, engine
from .router import user_router, auth_router

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI SQL Demo", version="1.0")

# Include routes
app.include_router(auth_router.router)
app.include_router(user_router.router)

@app.get("/")
def root():
    return {"message": "Welcome to FastAPI SQL Demo"}
