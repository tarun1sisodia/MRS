from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MovieBase(BaseModel):
    title: str
    genre: str
    overview: Optional[str] = None
    release_year: Optional[int] = None
    rating: Optional[float] = None
    poster_path: Optional[str] = None


class MovieCreate(MovieBase):
    id: int


class MovieResponse(MovieBase):
    id: int

    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    id: str


class UserResponse(BaseModel):
    id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class FeedbackCreate(BaseModel):
    user_id: str = Field(..., min_length=1, max_length=100)
    movie_id: int = Field(..., gt=0)
    reaction: str = Field(..., pattern="^(like|neutral|dislike)$")


class FeedbackResponse(BaseModel):
    id: int
    user_id: str
    movie_id: int
    reaction: str
    timestamp: datetime

    model_config = {"from_attributes": True}


class RecommendationResponse(BaseModel):
    movies: List[MovieResponse]
    based_on: List[str]


class MoviesListResponse(BaseModel):
    movies: List[MovieResponse]
    total: int
