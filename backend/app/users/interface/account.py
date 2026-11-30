from typing import Protocol

from app.users.models.account import Account, Session


class UsernameTaken(Exception):
    pass


class AccountRepository(Protocol):
    async def insert(self, account: Account) -> None: ...

    async def find_by_username_key(self, username_key: str) -> Account | None: ...

    async def find_by_id(self, account_id: str) -> Account | None: ...


class PasswordHasher(Protocol):
    async def hash(self, password: str) -> str: ...

    async def verify(self, password: str, password_hash: str) -> bool: ...


class SessionStore(Protocol):
    async def create(self, session: Session) -> None: ...

    async def get(self, session_id: str) -> Session | None: ...

    async def delete(self, session_id: str) -> None: ...


class ScopeProvisioner(Protocol):
    async def reserve(self, username: str, username_key: str) -> None: ...
