
from fastapi import Request, HTTPException, status, Depends
from src.utils.settings import settings
from sqlalchemy.orm import Session
from src.users.models import UserModel
from src.utils.settings import settings
from datetime import datetime, timedelta, timezone
import jwt
from jwt.exceptions import InvalidTokenError
from src.utils.db import get_db



def is_authenticated(request:Request, db:Session=Depends(get_db)):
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
        print(f"User Id: {user_id} and Session Active Time: {duration}")

        user = db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized access")

        return user
    except InvalidTokenError:
        # print("Token expired ", e)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized access")
