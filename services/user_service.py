from pymongo.common import alias
from core.authservices import Hasher
from core.auth_utils import get_current_user
from fastapi import Request, Depends, status
from fastapi.responses import JSONResponse
from core.commonresponse import CommonResponse
from models.user import User
from utils.user_utils import UserUtils
from models.user import User
from datetime import datetime, timezone
from fastapi.encoders import jsonable_encoder


class UserService():
    def __init__(self, request: Request):
        self.user_collection = request.app.mongodb['users']
        self.user_utils = UserUtils(request)
        self.hasher = Hasher()

    async def create_user(self, 
                        user_obj: User, current_user: User = Depends(get_current_user)):
        try:
            is_valid = await self.user_utils.validate_new_user(user_obj)
            if not is_valid:
                return is_valid
            
            user_obj.created_at = datetime.now(timezone.utc)
            # user_obj.created_by = current_user.id 
            user_obj.hashed_password = self.hasher.hash_password(user_obj.hashed_password)
            
            result = await self.user_collection.insert_one(user_obj.model_dump(by_alias=True))
            if result.inserted_id:
                return JSONResponse(
                    status_code=status.HTTP_201_CREATED, 
                    content=CommonResponse(
                        status="Success",
                        status_message="User created successfully"
                    ).model_dump()
                )
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                content=CommonResponse(
                    status="Failed",
                    status_message="Something went wrong when creating user"
                ).model_dump()
            )

        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                content=CommonResponse(
                    status="Failed",
                    status_message=f"Something went wrong when creating user: {str(e)}"
                ).model_dump()
            )

    async def get_all_users(self, UserObj: User = Depends(get_current_user)):
        try:
            users = await self.user_collection.find()
            return JSONResponse(
                status_code=status.HTTP_200_OK, 
                content=CommonResponse(
                    status="Success",
                    status_message="Users fetched successfully",
                    data=jsonable_encoder(users)
                ).model_dump()
            )
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                content=CommonResponse(
                    status="Failed",
                    status_message=f"Something went wrong when fetching users: {str(e)}"
                ).model_dump()
            )

    async def get_user_by_id(self, user_id: str, UserObj: User = Depends(get_current_user)):
        try:
            user = await self.user_collection.find_one({"_id": user_id})
            if user:
                return JSONResponse(
                    status_code=status.HTTP_200_OK, 
                    content=CommonResponse(
                        status="Success",
                        status_message="User fetched successfully",
                        data=jsonable_encoder(user)
                    ).model_dump()
                )
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND, 
                content=CommonResponse(
                    status="Failed",
                    status_message="User not found"
                ).model_dump()
            )
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                content=CommonResponse(
                    status="Failed",
                    status_message=f"Something went wrong when fetching user: {str(e)}"
                ).model_dump()
            )

    async def update_user(self, user_id: str, user_obj: User, UserObj: User = Depends(get_current_user)):
        try:
            user = await self.user_collection.find_one({"_id": user_id})
            if not user:
                return JSONResponse(
                    status_code=status.HTTP_404_NOT_FOUND, 
                    content=CommonResponse(
                        status="Failed",
                        status_message="User not found"
                    ).model_dump()
                )
            
            if user_obj.first_name:
                user["first_name"] = user_obj.first_name
            if user_obj.last_name:
                user["last_name"] = user_obj.last_name
            if user_obj.username:
                user["username"] = user_obj.username
            if user_obj.personal_email:
                user["personal_email"] = user_obj.personal_email
            if user_obj.company_email:
                user["company_email"] = user_obj.company_email
            
            result = await self.user_collection.update_one({"_id": user_id}, {"$set": user_obj.model_dump(exclude_unset=True)})

            if result.modified_count:
                return JSONResponse(
                    status_code=status.HTTP_200_OK, 
                    content=CommonResponse(
                        status="Success",
                        status_message="User updated successfully"
                    ).model_dump()
                )
            
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                content=CommonResponse(
                    status="Failed",
                    status_message="Something went wrong when updating user"
                ).model_dump()
            )
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                content=CommonResponse(
                    status="Failed",
                    status_message=f"Something went wrong when updating user: {str(e)}"
                ).model_dump()
            )

    async def delete_user_by_id(self, user_id: str, UserObj: User = Depends(get_current_user)):
        try:
            user = await self.user_collection.find_one({"_id": user_id})
            if not user:
                return JSONResponse(
                    status_code=status.HTTP_404_NOT_FOUND, 
                    content=CommonResponse(
                        status="Failed",
                        status_message="User not found"
                    ).model_dump()
                )
            
            result = await self.user_collection.delete_one({"_id": user_id})
            
            if result.deleted_count:
                return JSONResponse(
                    status_code=status.HTTP_200_OK, 
                    content=CommonResponse(
                        status="Success",
                        status_message="User deleted successfully"
                    ).model_dump()
                )
            
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                content=CommonResponse(
                    status="Failed",
                    status_message="Something went wrong when deleting user"
                ).model_dump()
            )
        except Exception as e:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                content=CommonResponse(
                    status="Failed",
                    status_message=f"Something went wrong when deleting user: {str(e)}"
                ).model_dump()
            )


    