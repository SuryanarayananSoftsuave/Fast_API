from pydantic import BaseModel, Field
from typing import Any, Optional

class CommonResponse(BaseModel):
    status: Optional[str] = Field(..., description="Status code")
    status_message: Optional[str] = Field(..., description="Message")
    data: Optional[Any] = Field(..., description="Data")    
    pagination: Optional[Pagination] = Field(..., description="Pagination")


class Pagination(BaseModel):
    page: int = Field(..., description="Page number")
    page_size: int = Field(..., description="Page size")
    total_pages: int = Field(..., description="Total pages")
    total_records: int = Field(..., description="Total records")


