from collections.abc import Mapping
from datetime import UTC, date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from pymongo.errors import DuplicateKeyError

from app.users.dtos.account import LoginAccount, RegisterAccount
from app.users.interface.account import UsernameTaken
from app.users.models.account import Account, Session
from app.users.provider.account import (
    MongoAccountRepository,
    MongoSessionStore,
    ScopeProvisioner,
    scope_id,
)
from app.users.routes.account import create_app
from app.users.services.account import AccountRejected, AccountService

TODAY = date(2026, 11, 30)
VALID = RegisterAccount(
    username="Ana",
    password="Abcdef1!",
    birth_date="1990-01-01",
)


class FakeHasher:
    def __init__(self) -> None:
        self.verified: list[tuple[str, str]] = []

    async def hash(self, password: str) -> str:
        return f"hash:{password}"

    async def verify(self, password: str, password_hash: str) -> bool:
        self.verified.append((password, password_hash))
        return password_hash == f"hash:{password}"


class FakeAccounts:
    def __init__(self) -> None:
        self.accounts: list[Account] = []

    async def insert(self, account: Account) -> None:
        if any(item.username_key == account.username_key for item in self.accounts):
            raise UsernameTaken
        self.accounts.append(account)

    async def find_by_username_key(self, username_key: str) -> Account | None:
        for account in self.accounts:
            if account.username_key == username_key:
                return account
        return None

    async def find_by_id(self, account_id: str) -> Account | None:
        for account in self.accounts:
            if account.id == account_id:
                return account
        return None


class FakeSessions:
    def __init__(self) -> None:
        self.sessions: dict[str, Session] = {}

    async def create(self, session: Session) -> None:
        self.sessions[session.id] = session

    async def get(self, session_id: str) -> Session | None:
        return self.sessions.get(session_id)

    async def delete(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)


class FakeProvisioner:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.calls: list[tuple[str, str]] = []

    async def reserve(self, username: str, username_key: str) -> None:
        self.calls.append((username, username_key))
        if self.fail:
            raise RuntimeError("vault down")


class MemoryAccountDocuments:
    def __init__(self) -> None:
        self.docs: list[dict[str, str]] = []
        self.index_name = ""

    async def insert_one(self, document: Mapping[str, str]) -> object:
        if any(
            item.get("username_key") == document.get("username_key")
            for item in self.docs
        ):
            raise DuplicateKeyError("duplicate username")
        self.docs.append(dict(document))
        return None

    async def find_one(self, filt: Mapping[str, str]) -> Mapping[str, object] | None:
        for document in self.docs:
            if all(document.get(key) == value for key, value in filt.items()):
                return document
        return None

    async def create_index(self, key: str, *, unique: bool, name: str) -> str:
        self.index_name = name
        return name


class MemorySessionDocuments:
    def __init__(self) -> None:
        self.docs: list[dict[str, object]] = []

    async def insert_one(self, document: Mapping[str, object]) -> object:
        self.docs.append(dict(document))
        return None

    async def find_one(self, filt: Mapping[str, str]) -> Mapping[str, object] | None:
        for document in self.docs:
            if all(document.get(key) == value for key, value in filt.items()):
                return document
        return None

    async def delete_one(self, filt: Mapping[str, str]) -> object:
        self.docs = [
            document
            for document in self.docs
            if not all(document.get(key) == value for key, value in filt.items())
        ]
        return None


class RecordingWriter:
    def __init__(self) -> None:
        self.secret_path = ""
        self.secret_body: dict[str, bool] = {}
        self.blob_name = ""
        self.blob_body = b"unused"

    async def write_secret(self, path: str, payload: Mapping[str, bool]) -> None:
        self.secret_path = path
        self.secret_body = dict(payload)

    async def write_blob(self, name: str, body: bytes) -> None:
        self.blob_name = name
        self.blob_body = body


def make_service(
    provisioner: FakeProvisioner | None = None,
) -> tuple[AccountService, FakeAccounts, FakeHasher, FakeSessions, FakeProvisioner]:
    accounts = FakeAccounts()
    hasher = FakeHasher()
    sessions = FakeSessions()
    scopes = provisioner or FakeProvisioner()
    service = AccountService(
        accounts=accounts,
        hasher=hasher,
        sessions=sessions,
        provisioner=scopes,
        dummy_hash="hash:dummy",
        today=TODAY,
    )
    return service, accounts, hasher, sessions, scopes


async def test_register_stores_hash_and_opens_session() -> None:
    service, accounts, _, sessions, scopes = make_service()
    signed_in = await service.register(VALID)
    stored = accounts.accounts[0]
    assert stored.password_hash == "hash:Abcdef1!"
    assert stored.password_hash != VALID.password
    assert stored.username == "Ana"
    assert stored.username_key == "ana"
    assert signed_in.username == "Ana"
    assert signed_in.session_id in sessions.sessions
    assert scopes.calls == [("Ana", "ana")]


@pytest.mark.parametrize(
    ("password", "code"),
    [
        ("Abcdefg!", "missing_digit"),
        ("abcdef1!", "missing_uppercase"),
        ("ABCDEF1!", "missing_lowercase"),
        ("Abcdefg1", "missing_special"),
        ("Ab1!", "too_short"),
        ("Abcdef1! ", "contains_whitespace"),
    ],
)
async def test_register_rejects_password(password: str, code: str) -> None:
    service, accounts, _, _, _ = make_service()
    command = VALID.model_copy(update={"password": password})
    with pytest.raises(AccountRejected) as caught:
        await service.register(command)
    assert caught.value.fields["password"] == [code]
    assert accounts.accounts == []


async def test_register_rejects_birth_date() -> None:
    service, _, _, _, _ = make_service()
    future = (TODAY + timedelta(days=2)).isoformat()
    with pytest.raises(AccountRejected) as missing:
        await service.register(VALID.model_copy(update={"birth_date": ""}))
    assert missing.value.fields["birth_date"] == ["required"]
    with pytest.raises(AccountRejected) as invalid:
        await service.register(VALID.model_copy(update={"birth_date": "1990-02-31"}))
    assert invalid.value.fields["birth_date"] == ["invalid"]
    with pytest.raises(AccountRejected) as ahead:
        await service.register(VALID.model_copy(update={"birth_date": future}))
    assert ahead.value.fields["birth_date"] == ["in_the_future"]
    accepted = await service.register(
        VALID.model_copy(update={"username": "Hoy", "birth_date": TODAY.isoformat()})
    )
    assert accepted.username == "Hoy"


async def test_username_collision_ignores_case_and_outer_spaces() -> None:
    service, accounts, _, _, _ = make_service()
    await service.register(VALID)
    with pytest.raises(AccountRejected) as taken:
        await service.register(VALID.model_copy(update={"username": " ana "}))
    assert taken.value.code == "username_taken"
    assert len(accounts.accounts) == 1
    jose = await service.register(VALID.model_copy(update={"username": "José"}))
    jose_plain = await service.register(VALID.model_copy(update={"username": "Jose"}))
    assert jose.username == "José"
    assert jose_plain.username == "Jose"


async def test_login_returns_stored_username() -> None:
    service, _, _, sessions, _ = make_service()
    created = await service.register(VALID)
    signed_in = await service.login(
        LoginAccount(username="ana", password=VALID.password)
    )
    assert signed_in.username == "Ana"
    assert signed_in.session_id != created.session_id
    assert signed_in.session_id in sessions.sessions


async def test_login_hides_whether_the_account_exists() -> None:
    service, _, hasher, _, _ = make_service()
    await service.register(VALID)
    with pytest.raises(AccountRejected) as wrong:
        await service.login(LoginAccount(username="Ana", password="Abcdef2!"))
    with pytest.raises(AccountRejected) as missing:
        await service.login(LoginAccount(username="Nadie", password="Abcdef1!"))
    assert wrong.value.code == missing.value.code == "invalid_credentials"
    assert any(password_hash == "hash:dummy" for _, password_hash in hasher.verified)


async def test_logout_then_current_is_unauthenticated() -> None:
    service, _, _, _, _ = make_service()
    signed_in = await service.register(VALID)
    current = await service.current(signed_in.session_id)
    assert current.model_dump() == {"username": "Ana"}
    await service.logout(signed_in.session_id)
    with pytest.raises(AccountRejected) as gone:
        await service.current(signed_in.session_id)
    assert gone.value.code == "unauthenticated"
    with pytest.raises(AccountRejected) as again:
        await service.logout(signed_in.session_id)
    assert again.value.code == "unauthenticated"


async def test_register_succeeds_when_scope_reservation_fails() -> None:
    service, _, _, sessions, scopes = make_service(FakeProvisioner(fail=True))
    signed_in = await service.register(VALID)
    assert signed_in.username == "Ana"
    assert signed_in.session_id in sessions.sessions
    assert scopes.calls == [("Ana", "ana")]


async def test_scope_marker_hides_the_username() -> None:
    writer = RecordingWriter()
    provisioner = ScopeProvisioner(pepper="pepper", writer=writer)
    await provisioner.reserve("Ana", "ana")
    assert writer.secret_path == f"accounts/{scope_id('pepper', 'ana')}/scope"
    assert "Ana" not in writer.secret_path
    assert "ana" not in writer.secret_path
    assert writer.secret_body == {"ready": True}
    assert writer.blob_name == "Ana/.keep"
    assert writer.blob_body == b""


async def test_repository_rejects_duplicate_username_key() -> None:
    documents = MemoryAccountDocuments()
    repository = MongoAccountRepository(documents)
    await repository.ensure_username_index()
    account = Account(
        id="1",
        username="Ana",
        username_key="ana",
        password_hash="hash",
        birth_date="1990-01-01",
    )
    await repository.insert(account)
    with pytest.raises(UsernameTaken):
        await repository.insert(account.model_copy(update={"id": "2"}))
    found = await repository.find_by_username_key("ana")
    assert found is not None
    assert found.username == "Ana"
    assert documents.index_name == "accounts_username_key_unique"


async def test_session_store_round_trip() -> None:
    store = MongoSessionStore(MemorySessionDocuments())
    session = Session(id="s1", account_id="a1", created_at=datetime.now(UTC))
    await store.create(session)
    loaded = await store.get("s1")
    assert loaded == session
    await store.delete("s1")
    assert await store.get("s1") is None


def test_http_register_login_and_logout() -> None:
    service, _, _, _, _ = make_service()
    client = TestClient(create_app(service))
    created = client.post(
        "/api/accounts",
        json={
            "username": " Ana ",
            "password": "Abcdef1!",
            "birth_date": "1990-01-01",
        },
    )
    assert created.status_code == 201
    assert created.json() == {"username": "Ana"}
    assert "slm_session" in created.cookies
    assert "max-age" not in created.headers["set-cookie"].lower()

    duplicate = client.post(
        "/api/accounts",
        json={"username": "ana", "password": "Abcdef1!", "birth_date": "1990-01-01"},
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["code"] == "username_taken"

    invalid = client.post(
        "/api/accounts",
        json={"username": "Ana", "password": "Abcdefg!", "birth_date": "1990-01-01"},
    )
    assert invalid.status_code == 422
    assert invalid.json()["fields"]["password"] == ["missing_digit"]

    client.cookies.clear()
    logged_in = client.post(
        "/api/sessions",
        json={"username": "ana", "password": "Abcdef1!"},
    )
    assert logged_in.status_code == 200
    assert logged_in.json() == {"username": "Ana"}
    current = client.get("/api/sessions/current")
    assert current.json() == {"username": "Ana"}
    assert "password_hash" not in current.text
    assert "birth_date" not in current.text
    logged_out = client.delete("/api/sessions/current")
    assert logged_out.status_code == 204
    assert client.get("/api/sessions/current").status_code == 401
    assert client.delete("/api/sessions/current").status_code == 401
