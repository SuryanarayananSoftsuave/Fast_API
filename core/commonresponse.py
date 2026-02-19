from pydantic import BaseModel
from typing import Any, Optional



class Pagination(BaseModel):
    page: Optional[int] = None
    page_size: Optional[int] = None
    total_pages: Optional[int] = None
    total_records: Optional[int] = None

    
class CommonResponse(BaseModel):
    status: Optional[str] = None
    status_message: Optional[str] = None
    data: Optional[Any] = None  
    pagination: Optional[Pagination] = None




