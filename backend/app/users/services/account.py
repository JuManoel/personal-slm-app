import unicodedata
from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from app.users.dtos.account import (
    CurrentAccount,
    LoginAccount,
    RegisterAccount,
    SignedInAccount,
)
from app.users.interface.account import (
    AccountRepository,
    PasswordHasher,
    ScopeProvisioner,
    SessionStore,
    UsernameTaken,
)
from app.users.models.account import Account, Session

FailureFields = dict[str, list[str]]


class AccountRejected(Exception):
    def __init__(self, code: str, fields: FailureFields | None = None) -> None:
        self.code = code
        self.fields = fields or {}


class AccountService:
    def __init__(
        self,
        accounts: AccountRepository,
        hasher: PasswordHasher,
        sessions: SessionStore,
        provisioner: ScopeProvisioner,
        dummy_hash: str,
        today: date | None = None,
    ) -> None:
        self._accounts = accounts
        self._hasher = hasher
        self._sessions = sessions
        self._provisioner = provisioner
        self._dummy_hash = dummy_hash
        self._today = today

    async def register(self, command: RegisterAccount) -> SignedInAccount:
        username, username_key, username_errors = check_username(command.username)
        fields: FailureFields = {}
        if username_errors:
            fields["username"] = username_errors
        password_errors = check_password(command.password)
        if password_errors:
            fields["password"] = password_errors
        birth_errors = check_birth_date(command.birth_date, self._current_day())
        if birth_errors:
            fields["birth_date"] = birth_errors
        if fields:
            raise AccountRejected("validation", fields)

        password_hash = await self._hasher.hash(command.password)
        account = Account(
            id=uuid4().hex,
            username=username,
            username_key=username_key,
            password_hash=password_hash,
            birth_date=command.birth_date,
        )
        try:
            await self._accounts.insert(account)
        except UsernameTaken:
            raise AccountRejected(
                "username_taken",
                {"username": ["username_taken"]},
            ) from None

        session = await self._open_session(account.id)
        try:
            await self._provisioner.reserve(account.username, account.username_key)
        except Exception:
            pass
        return SignedInAccount(username=account.username, session_id=session.id)

    async def login(self, command: LoginAccount) -> SignedInAccount:
        _, username_key, _ = check_username(command.username)
        account = None
        if username_key:
            account = await self._accounts.find_by_username_key(username_key)
        stored = account.password_hash if account is not None else self._dummy_hash
        matches = await self._hasher.verify(command.password, stored)
        if account is None or not matches:
            raise AccountRejected("invalid_credentials")
        session = await self._open_session(account.id)
        return SignedInAccount(username=account.username, session_id=session.id)

    async def current(self, session_id: str | None) -> CurrentAccount:
        session = None if session_id is None else await self._sessions.get(session_id)
        if session is None:
            raise AccountRejected("unauthenticated")
        account = await self._accounts.find_by_id(session.account_id)
        if account is None:
            raise AccountRejected("unauthenticated")
        return CurrentAccount(username=account.username)

    async def logout(self, session_id: str | None) -> None:
        if session_id is None:
            raise AccountRejected("unauthenticated")
        session = await self._sessions.get(session_id)
        if session is None:
            raise AccountRejected("unauthenticated")
        await self._sessions.delete(session.id)

    async def _open_session(self, account_id: str) -> Session:
        session = Session(
            id=uuid4().hex,
            account_id=account_id,
            created_at=datetime.now(UTC),
        )
        await self._sessions.create(session)
        return session

    def _current_day(self) -> date:
        if self._today is not None:
            return self._today
        return datetime.now(UTC).date()


def check_username(raw: str) -> tuple[str, str, list[str]]:
    trimmed = raw.strip()
    if trimmed == "":
        return "", "", ["empty"]
    errors: list[str] = []
    if len(trimmed) < 3:
        errors.append("too_short")
    if len(trimmed) > 32:
        errors.append("too_long")
    if any(not (character == "_" or character.isalnum()) for character in trimmed):
        errors.append("invalid_characters")
    username_key = unicodedata.normalize("NFKC", trimmed).casefold()
    return trimmed, username_key, errors


def check_password(password: str) -> list[str]:
    errors: list[str] = []
    if len(password) < 8:
        errors.append("too_short")
    if len(password) > 128:
        errors.append("too_long")
    if any(character.isspace() for character in password):
        errors.append("contains_whitespace")
    if not any(character.isupper() for character in password):
        errors.append("missing_uppercase")
    if not any(character.islower() for character in password):
        errors.append("missing_lowercase")
    if not any(character.isdigit() for character in password):
        errors.append("missing_digit")
    special = [
        character
        for character in password
        if not character.isalpha()
        and not character.isdigit()
        and not character.isspace()
    ]
    if not special:
        errors.append("missing_special")
    return errors


def check_birth_date(raw: str, today: date) -> list[str]:
    if raw.strip() == "":
        return ["required"]
    if len(raw) != 10 or raw[4] != "-" or raw[7] != "-":
        return ["invalid"]
    try:
        parsed = date.fromisoformat(raw)
    except ValueError:
        return ["invalid"]
    if parsed > today + timedelta(days=1):
        return ["in_the_future"]
    return []
