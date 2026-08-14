from fastapi import HTTPException, Request, status, Response
from src.users.dtos import UserSchema, LoginRequestSchema, LoginResponseSchema, UserResponseSchema
from src.users.models import UserModel
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pwdlib import PasswordHash
from src.utils.settings import settings
from src.utils.schemas import SuccessResponseSchema
from src.utils.helpers import create_access_token

password_hash = PasswordHash.recommended()

def get_password_hash(password):
    return password_hash.hash(password)

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def register(body:UserSchema, request: Request, response: Response, db:Session):
    try: 
        is_user = db.query(UserModel).filter(UserModel.email == body.email).first()
        if is_user:
            raise HTTPException(422, detail="Email is already taken")

        is_user = db.query(UserModel).filter(UserModel.username == body.username).first()
        if is_user:
            raise HTTPException(422, detail="Username already taken")

        if body.password != body.confirm_password:
            raise HTTPException(422, detail="Password miss match")

        hash_password = get_password_hash(body.password)

        new_user = UserModel(
            first_name =  body.first_name,
            last_name = body.last_name,
            username = body.username,
            email  = body.email,
            password = hash_password,
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        token = create_access_token(new_user.id)
        max_age = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        
        x_client = request.headers.get("x-client", "").lower()
        if x_client == "web":
            response.set_cookie(
                key="access_token",
                value=token,
                httponly=True,
                secure=False,
                samesite="lax",
                max_age=max_age
            )

        return SuccessResponseSchema[LoginResponseSchema](
            message="User registered successfully",
            data=LoginResponseSchema(
                access_token=token,
                token_type="bearer",
                expires_in=max_age,
                user=UserResponseSchema(
                    id=new_user.id,
                    first_name=new_user.first_name,
                    last_name=new_user.last_name,
                    username=new_user.username,
                    email=new_user.email,
                    is_active=new_user.is_active,
                )
            )
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def login(body: LoginRequestSchema, request: Request, response: Response, db: Session):
    try:
        is_user = (
            db.query(UserModel)
            .filter(
                or_(
                    UserModel.username == body.username,
                    UserModel.email == body.username
                )
            )
            .first()
        )
        if not is_user:
            raise HTTPException(401, detail="Unauthorized")

        if not verify_password(body.password, is_user.password):
            raise HTTPException(401, detail="Unauthorized")

        token = create_access_token(is_user.id)
        max_age = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        
        x_client = request.headers.get("x-client", "").lower()
        if x_client == "web":
            response.set_cookie(
                key="access_token",
                value=token,
                httponly=True,
                secure=False,
                samesite="lax",
                max_age=max_age
            )

        return SuccessResponseSchema[LoginResponseSchema](
            message="Login successful",
            data=LoginResponseSchema(
                access_token=token,
                token_type="bearer",
                expires_in=max_age,
                user=UserResponseSchema(
                    id=is_user.id,
                    first_name=is_user.first_name,
                    last_name=is_user.last_name,
                    username=is_user.username,
                    email=is_user.email,
                    is_active=is_user.is_active,
                )
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")


def get_me(user:UserModel):
    return SuccessResponseSchema[UserResponseSchema](
        message="User fetched successfully",
        data=UserResponseSchema(
            id=user.id,
            first_name=user.first_name,
            last_name=user.last_name,
            username=user.username,
            email=user.email,
            is_active=user.is_active,
        )
    )

def logout(request: Request, response: Response, user: UserModel):
    x_client = request.headers.get("X-Client", "").lower()
    if x_client == "web":
        response.set_cookie(
            key="access_token",
            value="",
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=0
        )
    return SuccessResponseSchema[None](
        message="Logged out successfully",
        data=None
    )

