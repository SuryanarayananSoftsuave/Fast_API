from core.token_model import TokenModel
from fastapi import Depends, Request, status
from fastapi.responses import JSONResponse
from fastapi import HTTPException

from jose import jwt
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose.exceptions import JWTError
from passlib.context import CryptContext

from datetime import datetime, timedelta, timezone
from .commonresponse import CommonResponse

oauth2schema = OAuth2PasswordBearer(tokenUrl="token")


SECRET_KEY = "Testing Fastapi"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE = 30
REFRESH_TOKEN_EXPIRE = 12


class Hasher():
    def __init__(self):
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def hash_password(self, password: str) -> str:
        return self.pwd_context.hash(password)

    def verify_password(self, password: str, hashed_password: str) -> bool:
        return self.pwd_context.verify(password, hashed_password)


class TokenService():
    def __init__(self):
        self.hasher = Hasher()
    
    def create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE)
        to_encode.update({
            "exp": expire,
            "type": "access"
        })
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    def create_refresh_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(hours=REFRESH_TOKEN_EXPIRE)
        to_encode.update({
            "exp": expire,
            "type": "refresh"
        })
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)



class AuthUtils():
    def __init__(self, request: Request):
        self.hasher = Hasher()
        self.token_service = TokenService()
        self.user_collection = request.app.mongodb['users']
    
    def create_tokens(self, user_id: str) -> dict:
        access_token = self.token_service.create_access_token({"user_id": user_id})
        refresh_token = self.token_service.create_refresh_token({"user_id": user_id})
        return {"access_token": access_token, "refresh_token": refresh_token}

    def verify_access_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            token_type = payload.get("type")
            if token_type != "access":
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
            user_id: str = payload.get("user_id")
            if user_id is None:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
            return payload
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Something went wrong when verifying access token : {str(e)}")

    def verify_refresh_token(self, token: str) -> dict:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            token_type = payload.get("type")
            if token_type != "refresh":
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
            user_id: str = payload.get("user_id")
            if user_id is None:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
            return payload
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Something went wrong when verifying refresh token : {str(e)}")




    




async def authenticate_user(self, token: str = Depends(oauth2schema)):
    payload = self.verify_access_token(token)
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")

    user = await self.user_collection.find_one({"_id": user_id})

    if not user:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=CommonResponse(
                status="401",
                status_message="Invalid authentication credentials"
            ).model_dump()
        )
    return user_id


def login(self, form_data: OAuth2PasswordRequestForm = Depends()):
    try: 
        user = self.user_collection.find_one({"username": form_data.username})

        if not user:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content=CommonResponse(
                    status="401",
                    status_message="Invalid authentication credentials"
                ).model_dump()
            )
        
        if not self.hasher.verify_password(form_data.password, user['password']):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content=CommonResponse(
                    status="401",
                    status_message="Invalid authentication credentials"
                ).model_dump()
            )
        
        tokens = self.create_tokens(user['_id'])
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=CommonResponse(
                status="200",
                status_message="Login successful",
                data=tokens
            ).model_dump()
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=CommonResponse(
                status="500",
                status_message=f"Something went wrong when login : {str(e)}"
            ).model_dump()
        )