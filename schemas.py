from pydantic import BaseModel, Field, EmailStr
from pydantic import ConfigDict
from uuid import UUID

class User(BaseModel):
    username: str = Field(min_length=4, max_length=20)
    email: EmailStr = Field(max_length=100)

class CreateUser(User):
    password: str = Field(min_length=12, max_length=50)

class CreateUserResponse(User):
    model_config = ConfigDict(from_attributes=True)
    user_id: UUID

class UseLogin(BaseModel):
    email: EmailStr = Field(max_length=100)
    password: str = Field(min_length=12, max_length=50)

class LoginToken(BaseModel):
    user: CreateUserResponse
    token: str

class SongResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    song_url: str
    thumbnail_url: str
    artist: str
    song_name: str
    hex_code: str
    user_id: UUID
