from core.auth_utils import get_current_user
from fastapi import Depends
from services.user_service import UserService
from models.user import User
from fastapi import APIRouter, Request

router = APIRouter(
    prefix="/user",
    tags=["User"]
)

@router.post("/create-user")
async def create_user(request: Request, user_obj: User, current_user: User = Depends(get_current_user)):
    service = UserService(request)
    return await service.create_user(user_obj)

@router.get("/get-all-users")
def get_all_users(request: Request, current_user: User = Depends(get_current_user)):
    service = UserService(request)
    return service.get_all_users()

@router.get("/get-user-by-id/{user_id}")
def get_user_by_id(request: Request, user_id: str, current_user: User = Depends(get_current_user)):
    service = UserService(request)
    return service.get_user_by_id(user_id)

@router.put("/update-user/{user_id}")
def update_user(request: Request, user_id: str, user_obj: User, current_user: User = Depends(get_current_user)):
    service = UserService(request)
    return service.update_user(user_id, user_obj)

@router.delete("/delete-user/{user_id}")
def delete_user_by_id(request: Request, user_id: str, current_user: User = Depends(get_current_user)):
    service = UserService(request)
    return service.delete_user_by_id(user_id)


        


        