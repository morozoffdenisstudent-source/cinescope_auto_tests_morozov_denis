from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, ConfigDict


class Genre(BaseModel):
    name: str

class Movie(BaseModel):

    id: int
    name: str
    price: int
    description: str
    imageUrl: Optional[str] = None
    location: Literal["MSK", "SPB"]
    published: bool
    genreId: int
    genre: Genre
    createdAt: datetime
    rating: Optional[float] = Field(default=None, ge=0, le=5)






class MoviesResponse(BaseModel):
    movies: List[Movie]
    count: int
    page: int
    pageSize: int
    pageCount: int

