from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from src.users.models import UserModel
from sqlalchemy.orm import Session
from src.utils.db import get_db
from datetime import datetime, timedelta, timezone
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from src.utils.settings import settings

IST = timezone(timedelta(hours=5, minutes=30))

PUBLIC_PATHS = {
    "/api/auth/login",
    "/api/auth/register",
    "/docs",
    "/redoc",
    "/openapi.json",
}

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        method = request.method
        
        if path in PUBLIC_PATHS or method == "OPTIONS":
            return await call_next(request)
        
        x_client = request.headers.get("X-Client", "").lower()
        token = None
        
        if x_client == "web":
            token = request.cookies.get("access_token")
        elif x_client == "mobile":
            auth_header = request.headers.get("authorization", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
        
        if not token:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"status": "error", "message": "Not authenticated", "data": None},
            )
        
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            user_id = payload.get("_id")
            expire_time = int(payload.get("exp"))

            expire_datetime = datetime.fromtimestamp(expire_time, tz=IST)
            current_time = datetime.now(IST)

            if expire_datetime < current_time:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"status": "error", "message": "Token expired", "data": None},
                )

            db = next(get_db())
            try:
                user = db.query(UserModel).filter(UserModel.id == user_id).first()
            finally:
                db.close()
            
            if not user:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"status": "error", "message": "User not found", "data": None},
                )

            request.state.user = user
        except (InvalidTokenError, ExpiredSignatureError):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"status": "error", "message": "Invalid or expired token", "data": None},
            )
        except Exception:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"status": "error", "message": "Unauthorized access", "data": None},
            )
        
        return await call_next(request)


def create_access_token(user_id: int) -> str:
    expire_time = datetime.now(IST) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "_id": user_id,
        "exp": expire_time,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def is_authenticated(request: Request):
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return user
