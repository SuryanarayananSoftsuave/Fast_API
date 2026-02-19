from fastapi import Request, status
from fastapi.responses import JSONResponse
from core.commonresponse import CommonResponse
from models.user import User

class UserUtils():
    def __init__(self, request: Request):
        self.user_collection = request.app.mongodb['users']
    
    async def validate_new_user(self, user_obj: User):
        if not user_obj.username:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=CommonResponse(
                    status="Failed",
                    status_message="Username is required"
                ).model_dump()
            )
        if not user_obj.company_email:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=CommonResponse(
                    status="Failed",
                    status_message="Company email is required"
                ).model_dump()
            )
        if not user_obj.hashed_password:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=CommonResponse(
                    status="Failed",
                    status_message="Hashed password is required"
                ).model_dump()
            )
        if not user_obj.first_name:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=CommonResponse(
                    status="Failed",
                    status_message="First name is required"
                ).model_dump()
            )
        if not user_obj.last_name:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=CommonResponse(
                    status="Failed",
                    status_message="Last name is required"
                ).model_dump()
            )
        return True