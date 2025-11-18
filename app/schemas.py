from pydantic import BaseModel, EmailStr

class UserBase(BaseModel):
    name: str
    email: EmailStr
    city: str | None = None


class UserCreate(UserBase):
    # you can add other fields here like passwords
    # password: str
    # right now i dont have any, so i'm not adding anything here
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponses(UserBase):
    id: int

    class Config: 
        orm_mode = True