from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime
import uuid

class User(BaseModel):
    id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
  
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    username: Optional[str] = None
    personal_email: Optional[EmailStr] = None
    company_email: Optional[EmailStr] = None
    hashed_password: Optional[str] = None

    created_at: Optional[datetime] = None
    created_by: Optional[str] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True
        populate_by_name = True