from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from .. import schemas, crud, database, auth

router = APIRouter(prefix='/user', tags=['Users'])

@router.get('/', response_model=list[schemas.UserResponses])
def list_user(current_user=Depends(auth.get_current_user),db: Session = Depends(database.get_DB)):
    return crud.get_users(db)

@router.post('/create', response_model=schemas.UserResponses, status_code=status.HTTP_201_CREATED)
def add_user(user: schemas.UserCreate, db: Session = Depends(database.get_DB)):
    found_user = db.query(crud.models.User).filter(crud.models.User.email == user.email).first()

    if found_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Email already registered')
    
    return crud.create_user(db, user)

@router.delete('/delete/{user_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(database.get_DB)):
    deleted = crud.delete_user(db, user_id)

    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='User not found')
    
    return None
