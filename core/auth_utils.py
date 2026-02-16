from fastapi import Depends
from fastapi.exceptions import HTTPException
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime, timezone
from jwt import JWTError
from core.authservices import TokenService
from fastapi import status

oauth2schema = OAuth2PasswordBearer(tokenUrl="token")


class PermissionChecker():
    def __init__(self, permissions: list[str]):
        self.permissions = permissions
    
    def __call__(self, user: ):
        


