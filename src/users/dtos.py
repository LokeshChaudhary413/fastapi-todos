from pydantic import BaseModel, ConfigDict, Field, EmailStr, model_validator

class UserSchema(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=50)
    last_name: str = Field(..., min_length=2, max_length=50)
    username: str = Field(..., min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(..., min_length=8)
    confirm_password: str = Field(..., min_length=8)
    is_active: bool = True

    @model_validator(mode="after")
    def validate_password(self):
        if self.password != self.confirm_password:
            raise ValueError("Password and confirm password do not match")

        return self


class UserResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    first_name: str
    last_name: str
    username: str
    email : str
    is_active: bool

class LoginResponseSchema(BaseModel):
    # status: bool
    access_token: str
    token_type: str
    expires_in: int
    user: UserResponseSchema

class LoginRequestSchema(BaseModel):
    username: str
    password: str
