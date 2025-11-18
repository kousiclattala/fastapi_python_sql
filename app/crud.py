from sqlalchemy.orm import Session
from . import models, schemas, auth

def get_users(db: Session):
    users = db.query(models.User).all() # querying from the DB and adding flag all to get all users

    return users

def get_user(db: Session, user_id: int):
    # querying from DB and filtering the first matching user_id
    user = db.query(models.User).filter(models.User.id == user_id).first() 
    

    return user

def create_user(db: Session, user: schemas.UserCreate):
    hash_pwd = auth.hash_password(user.password)
    db_user = models.User(name=user.name, email=user.email, password=hash_pwd , city=user.city)
    db.add(db_user) # telling to insert this row in DB
    db.commit() # persist all pending changes to DB
    db.refresh(db_user) # reloading the object from DB, so that auto-generated fields like id will be populated

    return db_user

def delete_user(db: Session, user_id: int):
    # querying from DB and filtering the first matching user_id
    user = db.query(models.User).filter(models.User.id == user_id).first()

    # if user exists deleting and updating the pending changes to DB
    if user:
        db.delete(user)
        db.commit()

    return user