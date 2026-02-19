
from fastapi.security import OAuth2PasswordBearer
from core.token_model import TokenModel, FirstLogin
from typing import Union
from core.commonresponse import CommonResponse
from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse
from core.authservices import AuthUtils
from datetime import datetime, timezone


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

oauth2schema = OAuth2PasswordBearer(tokenUrl="token")

@router.post("/login", response_model=Union[TokenModel, FirstLogin])
async def login( request: Request, form_data: OAuth2PasswordRequestForm = Depends()):
    try: 
        auth_service = AuthUtils(request)
        user = await auth_service.user_collection.find_one({"username": form_data.username})

        if not user:
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        
        if not auth_service.hasher.verify_password(form_data.password, user['hashed_password']):
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        
        tokens = await auth_service.create_tokens(user['_id'])
        login_model = FirstLogin(**tokens, created_at=datetime.now(timezone.utc), user_id=user['_id'])
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=CommonResponse(
                status="Success",
                status_message="Login successful",
                data=login_model
            ).model_dump()
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=CommonResponse(
                status="Failed",
                status_message=f"Something went wrong when login : {str(e)}"
            ).model_dump()
        )


@router.post("/refresh", response_model=TokenModel)
async def token_refresh(request: Request, token: str = Depends(oauth2schema)):
    try: 
        auth_service = AuthUtils(request)
        payload = auth_service.verify_refresh_token(token)
        user_id = payload.get("user_id")
        if user_id is None:
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        
        tokens = auth_service.create_tokens(user_id)
        token_model = TokenModel(**tokens, created_at=datetime.now(timezone.utc))
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=CommonResponse(
                status="Sucesss",
                status_message="Token refreshed successfully",
                data=token_model
            ).model_dump()
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=CommonResponse(
                status="Failed",
                status_message=f"Something went wrong when token refresh: {str(e)}"
            ).model_dump()
        )
