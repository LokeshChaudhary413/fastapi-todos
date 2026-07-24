
from pydantic import BaseModel

class UserSchema(BaseModel):
    first_name: str
    last_name: str
    username: str
    email : str
    password: str
    confirm_password: str
    is_active : bool=True


class UserResponseSchema(BaseModel):
    id: int
    first_name: str
    last_name: str
    username: str
    email : str
    is_active : bool

class LoginSchema(BaseModel):
    username: str
    password: str