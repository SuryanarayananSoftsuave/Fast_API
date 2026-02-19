from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional

class TokenModel(BaseModel):
    access_token: Optional[str] = Field(...)
    token_type: Optional[str] = Field(...)
    created_at: Optional[datetime] = Field(...)

class FirstLogin(BaseModel):
    access_token: Optional[str] = Field(...)
    refresh_token: Optional[str] = Field(...)
    created_at: Optional[datetime] = Field(...)
    user_id: Optional[str] = Field(...)
    