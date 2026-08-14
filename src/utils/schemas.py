from typing import Generic, TypeVar, Optional, List, Any
from pydantic import BaseModel

T = TypeVar('T')

class SuccessResponseSchema(BaseModel, Generic[T]):
    status: bool = True
    message: str
    data: Optional[T] = None
    meta: Optional[MetaSchema] = None

class ErrorResponseSchema(BaseModel):
    status: str = "error"
    message: str
    errors: Optional[List[dict]] = None

class PaginatedResponseSchema(BaseModel, Generic[T]):
    status: str = "success"
    message: str
    data: List[T]
    meta: MetaSchema

class MetaSchema(BaseModel):
    page: int
    limit: int
    total: int
    pages: int
