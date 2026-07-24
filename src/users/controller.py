from fastapi import HTTPException, Request, status
from src.users.dtos import UserSchema
from src.users.models import UserModel
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError
from src.utils.settings import settings
from datetime import datetime, timedelta, timezone


password_hash = PasswordHash.recommended()

def get_password_hash(password):
    return password_hash.hash(password)

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def register(body:UserSchema, db:Session):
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

        return new_user
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def login(request:Request, db:Session):
    is_user = (
        db.query(UserModel)
        .filter(
            or_(
                UserModel.username == request.username,
                UserModel.email == request.username
            )
        )
        .first()
    )
    if not is_user:
        raise HTTPException(401, detail="Unauthorized")

    if not verify_password(request.password, is_user.password):
        raise HTTPException(401, detail="Unauthorized")

    expire_time = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    print(expire_time - datetime.now(timezone.utc))
    token = jwt.encode({"_id": is_user.id, "exp": expire_time}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return {
        "access_token": token
    }


def get_me(request:Request, db:Session):
    token = request.headers.get('authorization')
    # print(token)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized access")

    try:
        token = token.split(" ")[-1]
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("_id")
        expire_time = int(payload.get("exp"))

        expire_datetime = datetime.fromtimestamp(expire_time, tz=timezone.utc)
        current_time = datetime.now(timezone.utc)
        duration = expire_datetime - current_time
        print( duration, expire_datetime, current_time)

        user = db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized access")

        return user
    except InvalidTokenError:
        # print("Token expired ", e)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized access")
