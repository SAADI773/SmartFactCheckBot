
from pydantic import BaseModel, Field

from app.config import MIN_TEXT_LENGTH, MAX_TEXT_LENGTH


class NewsRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=MIN_TEXT_LENGTH,
        max_length=MAX_TEXT_LENGTH,
        description="News article text for fake news classification"
    )


class NewsResponse(BaseModel):
    prediction: str
    confidence: float
    explanation: str
    influential_tokens: list[str]
    explainability_method: str



from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    username: str = Field(
        ...,
        min_length=3,
        max_length=50
    )
    email: EmailStr
    password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )


class AuthResponse(BaseModel):
    message: str
    username: str
    email: EmailStr
