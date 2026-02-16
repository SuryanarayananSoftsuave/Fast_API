
from core.token_model import TokenModel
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

@router.post("/login", response_model=TokenModel)
async def login( request: Request, form_data: OAuth2PasswordRequestForm = Depends()):
    try: 
        auth_service = AuthUtils(request)
        user = auth_service.user_collection.find_one({"username": form_data.username})

        if not user:
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        
        if not auth_service.hasher.verify_password(form_data.password, user['password']):
            return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication credentials")
        
        tokens = auth_service.create_tokens(user['_id'])
        token_model = TokenModel(**tokens, created_at=datetime.now(timezone.utc))
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=CommonResponse(
                status="200",
                status_message="Login successful",
                data=token_model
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


@router.post("/refresh", response_model=TokenModel)
async def refresh_token(request: Request, token: str = Depends(oauth2schema)):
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
                status="200",
                status_message="Refresh token successful",
                data=token_model
            ).model_dump()
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=CommonResponse(
                status="500",
                status_message=f"Something went wrong when refresh token : {str(e)}"
            ).model_dump()
        )
