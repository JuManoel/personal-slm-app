from pydantic import BaseModel


class RegisterRequest(BaseModel):
    username: str
    password: str
    birth_date: str


class LoginRequest(BaseModel):
    username: str
    password: str


class AccountResponse(BaseModel):
    username: str


class ErrorBody(BaseModel):
    code: str
    fields: dict[str, list[str]] = {}
