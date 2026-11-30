from datetime import datetime

from pydantic import BaseModel


class Account(BaseModel):
    id: str
    username: str
    username_key: str
    password_hash: str
    birth_date: str


class Session(BaseModel):
    id: str
    account_id: str
    created_at: datetime
