from pydantic import BaseModel, Field
from typing import List, Optional

# ============================================
# Schemas for individual data models
# ============================================

class PostBase(BaseModel):
    external_id: str
    title: str
    description: Optional[str] = None
    project_code: Optional[str] = None

class Post(PostBase):
    id: int

    class Config:
        orm_mode = True


class UserBase(BaseModel):
    username: str
    external_id: str

class User(UserBase):
    id: int

    class Config:
        orm_mode = True


# ============================================
# Schemas for API Responses
# ============================================

class FeedResponse(BaseModel):
    """
    This is the main response model for the /feed endpoint.
    It defines the structure of the JSON that will be sent back.
    """
    username: str
    recommendations: List[Post] = Field(..., description="A list of recommended post objects for the user")

