import datetime as dt
from typing import Optional
from pydantic import BaseModel

class UserCreate(BaseModel):
    firstname: str
    lastname: str
    email: str
    password: str

class UserRead(BaseModel):
    id: int
    first_name: Optional[str]
    last_name: Optional[str]
    is_admin: int
    created_at: dt.datetime
    updated_at: dt.datetime

    class Config:
        orm_mode = True

class UserLogin(BaseModel):
    email: str
    password: str