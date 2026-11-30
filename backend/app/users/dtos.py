from pydantic import BaseModel


class RegisterAccount(BaseModel):
    username: str
    password: str
    birth_date: str


class LoginAccount(BaseModel):
    username: str
    password: str


class SignedInAccount(BaseModel):
    username: str
    session_id: str


class CurrentAccount(BaseModel):
    username: str
