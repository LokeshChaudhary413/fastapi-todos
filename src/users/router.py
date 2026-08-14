from fastapi import APIRouter, Depends, status, Request, Response
from sqlalchemy.orm import Session
from src.users.dtos import UserSchema, UserResponseSchema, LoginRequestSchema, LoginResponseSchema
from src.users import controller
from src.users.models import UserModel
from src.utils.db import get_db
from src.utils.schemas import SuccessResponseSchema
from src.utils.helpers import is_authenticated

user_routes = APIRouter(tags=['Auth'],prefix="/api/auth")

@user_routes.post("/register", response_model=SuccessResponseSchema[LoginResponseSchema], status_code=status.HTTP_201_CREATED)
def register(body:UserSchema, request:Request, response:Response, db:Session=Depends(get_db)):
    return controller.register(body, request, response, db)

@user_routes.post("/login", response_model=SuccessResponseSchema[LoginResponseSchema], status_code=status.HTTP_200_OK)
def login(body:LoginRequestSchema, request:Request, response:Response, db:Session=Depends(get_db)):
    return controller.login(body, request, response, db)

@user_routes.get("/me", response_model=SuccessResponseSchema[UserResponseSchema])
def get_me(user:UserModel=Depends(is_authenticated)):
    return controller.get_me(user)

@user_routes.post("/logout", status_code=status.HTTP_200_OK)
def logout(request:Request, response:Response, user:UserModel=Depends(is_authenticated)):
    return controller.logout(request, response, user)
