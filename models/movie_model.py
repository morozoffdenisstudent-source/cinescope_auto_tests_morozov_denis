from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel

class Genre(BaseModel):
    name: str

class Movie(BaseModel):
    id: int
    name: str
    description: str
    genreId: int
    imageUrl: Optional[str] = None
    price: int
    rating: float
    location: Literal["MSK", "SPB"]
    published: bool
    createdAt: datetime
    genre: Genre

class MoviesResponse(BaseModel):
    movies: List[Movie]
    count: int
    page: int
    pageSize: int
    pageCount: int

