from fastapi import APIRouter, Depends, status, Request
from sqlalchemy.orm import Session
from src.users.dtos import UserSchema, UserResponseSchema, LoginSchema
from src.users import controller
from src.utils.db import get_db


user_routes = APIRouter(prefix="/auth")

@user_routes.post("/register", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
def register(body:UserSchema, db:Session=Depends(get_db)):
    return controller.register(body, db)

@user_routes.post("/login")
def login(body:LoginSchema, db:Session=Depends(get_db)):
    return controller.login(body, db)

@user_routes.get("/me", response_model=UserResponseSchema)
def get_me(request:Request, db:Session=Depends(get_db)):
    return controller.get_me(request, db)
