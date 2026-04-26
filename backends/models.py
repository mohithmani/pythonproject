from typing import Optional
from pydantic import BaseModel, EmailStr
class SearchRequest(BaseModel):
    query: str
    user_id: Optional[str] = None
class AnalyseRequest(BaseModel):
    url: str
    query: Optional[str] = "scholarship details"
class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = ""
class RegisterRequest(BaseModel):
    name: str
    email: str          
    password: str
class LoginRequest(BaseModel):
    email: str
    password: str
class GoogleAuthRequest(BaseModel):
    token: str
