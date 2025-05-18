from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Generic, TypeVar

T = TypeVar('T')

class StandardResponse(BaseModel, Generic[T]):
    """
    Standard response format for all API responses
    """
    data: Optional[T] = None
    message: str
    success: bool
