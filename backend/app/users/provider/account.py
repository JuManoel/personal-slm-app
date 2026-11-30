import asyncio
import hashlib
import hmac
from collections.abc import Mapping
from datetime import datetime
from typing import Protocol

import hvac
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from azure.core.exceptions import ResourceExistsError
from azure.storage.blob.aio import BlobServiceClient
from pymongo.errors import DuplicateKeyError

from app.users.interface.account import UsernameTaken
from app.users.models.account import Account, Session


class AccountDocuments(Protocol):
    async def insert_one(self, document: Mapping[str, str]) -> object: ...

    async def find_one(
        self, filt: Mapping[str, str]
    ) -> Mapping[str, object] | None: ...

    async def create_index(self, key: str, *, unique: bool, name: str) -> str: ...


class SessionDocuments(Protocol):
    async def insert_one(self, document: Mapping[str, object]) -> object: ...

    async def find_one(
        self, filt: Mapping[str, str]
    ) -> Mapping[str, object] | None: ...

    async def delete_one(self, filt: Mapping[str, str]) -> object: ...


class ScopeWriter(Protocol):
    async def write_secret(self, path: str, payload: Mapping[str, bool]) -> None: ...

    async def write_blob(self, name: str, body: bytes) -> None: ...


class MongoAccountRepository:
    def __init__(self, documents: AccountDocuments) -> None:
        self._documents = documents

    async def ensure_username_index(self) -> None:
        await self._documents.create_index(
            "username_key",
            unique=True,
            name="accounts_username_key_unique",
        )

    async def insert(self, account: Account) -> None:
        try:
            await self._documents.insert_one(
                {
                    "_id": account.id,
                    "username": account.username,
                    "username_key": account.username_key,
                    "password_hash": account.password_hash,
                    "birth_date": account.birth_date,
                }
            )
        except DuplicateKeyError:
            raise UsernameTaken from None

    async def find_by_username_key(self, username_key: str) -> Account | None:
        found = await self._documents.find_one({"username_key": username_key})
        if found is None:
            return None
        return _account_from_document(found)

    async def find_by_id(self, account_id: str) -> Account | None:
        found = await self._documents.find_one({"_id": account_id})
        if found is None:
            return None
        return _account_from_document(found)


class MongoSessionStore:
    def __init__(self, documents: SessionDocuments) -> None:
        self._documents = documents

    async def create(self, session: Session) -> None:
        await self._documents.insert_one(
            {
                "_id": session.id,
                "account_id": session.account_id,
                "created_at": session.created_at,
            }
        )

    async def get(self, session_id: str) -> Session | None:
        found = await self._documents.find_one({"_id": session_id})
        if found is None:
            return None
        created_at = found["created_at"]
        if not isinstance(created_at, datetime):
            return None
        return Session(
            id=str(found["_id"]),
            account_id=str(found["account_id"]),
            created_at=created_at,
        )

    async def delete(self, session_id: str) -> None:
        await self._documents.delete_one({"_id": session_id})


class Argon2Hasher:
    def __init__(self) -> None:
        self._hasher = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)

    async def hash(self, password: str) -> str:
        return await asyncio.to_thread(self._hasher.hash, password)

    async def verify(self, password: str, password_hash: str) -> bool:
        def check() -> bool:
            try:
                return bool(self._hasher.verify(password_hash, password))
            except VerifyMismatchError:
                return False

        return await asyncio.to_thread(check)


class HvacBlobWriter:
    def __init__(
        self,
        vault_addr: str,
        vault_token: str,
        blob_connection: str,
    ) -> None:
        self._vault_addr = vault_addr
        self._vault_token = vault_token
        self._blob_connection = blob_connection

    async def write_secret(self, path: str, payload: Mapping[str, bool]) -> None:
        await asyncio.to_thread(self._write_secret, path, dict(payload))

    async def write_blob(self, name: str, body: bytes) -> None:
        await self._write_blob(name, body)

    def _write_secret(self, path: str, payload: dict[str, bool]) -> None:
        client = hvac.Client(url=self._vault_addr, token=self._vault_token)
        client.secrets.kv.v2.create_or_update_secret(
            path=path,
            secret=payload,
            mount_point="secret",
        )

    async def _write_blob(self, name: str, body: bytes) -> None:
        service = BlobServiceClient.from_connection_string(self._blob_connection)
        try:
            container = service.get_container_client("accounts")
            try:
                await container.create_container()
            except ResourceExistsError:
                pass
            await container.upload_blob(name, body, overwrite=True)
        finally:
            await service.close()


class ScopeProvisioner:
    def __init__(self, pepper: str, writer: ScopeWriter) -> None:
        self._pepper = pepper
        self._writer = writer

    async def reserve(self, username: str, username_key: str) -> None:
        scope = scope_id(self._pepper, username_key)
        await self._writer.write_secret(f"accounts/{scope}/scope", {"ready": True})
        await self._writer.write_blob(f"{username}/.keep", b"")


def scope_id(pepper: str, username_key: str) -> str:
    return hmac.new(
        pepper.encode(),
        username_key.encode(),
        hashlib.sha256,
    ).hexdigest()


async def bootstrap_vault_token(vault_addr: str, bootstrap_token: str) -> str:
    return await asyncio.to_thread(_bootstrap_vault_token, vault_addr, bootstrap_token)


def _bootstrap_vault_token(vault_addr: str, bootstrap_token: str) -> str:
    client = hvac.Client(url=vault_addr, token=bootstrap_token)
    client.sys.create_or_update_policy(name="slm-accounts", policy=_ACCOUNTS_POLICY)
    created = client.auth.token.create(policies=["slm-accounts"], ttl="720h")
    token = created["auth"]["client_token"]
    if not isinstance(token, str) or token == "":
        raise RuntimeError("vault did not return a runtime token")
    return token


_ACCOUNTS_POLICY = """
path "secret/data/accounts/*" {
  capabilities = ["create", "update", "read"]
}
path "secret/metadata/accounts/*" {
  capabilities = ["read", "list"]
}
"""


def _account_from_document(document: Mapping[str, object]) -> Account:
    return Account(
        id=str(document["_id"]),
        username=str(document["username"]),
        username_key=str(document["username_key"]),
        password_hash=str(document["password_hash"]),
        birth_date=str(document["birth_date"]),
    )
