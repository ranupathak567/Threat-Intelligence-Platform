from pydantic import BaseModel


class IOCCreate(BaseModel):
    type: str
    value: str
    severity: str
    source: str


class UserCreate(BaseModel):
    username: str
    email: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
