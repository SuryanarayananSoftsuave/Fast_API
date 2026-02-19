from core.authservices import AuthUtils
from fastapi import Depends, Request
from fastapi.exceptions import HTTPException
from fastapi.security import OAuth2PasswordBearer
from fastapi import status

oauth2schema = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(request: Request, token: str = Depends(oauth2schema)):
    try: 
        auth_service = AuthUtils(request)
        payload = await auth_service.verify_access_token(token)
        user_id = payload.get("user_id")
        if user_id is None:
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        
        user = auth_service.user_collection.find_one({"_id": user_id})
        if not user:
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        
        return user
    except Exception as e:
        return HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Something went wrong when get current user: {str(e)}")
        


class PermissionChecker():
    def __init__(self, permissions: list[str]):
        self.permissions = permissions
    
    def __call__(self, user = Depends(get_current_user) ):
        if not user:
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        
        if not set(self.permissions).issubset(set(user['permissions'])):
            return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        
        return user
