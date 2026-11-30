import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

from fastapi import FastAPI
from pymongo import AsyncMongoClient

from app.users.provider.account import (
    Argon2Hasher,
    HvacBlobWriter,
    MongoAccountRepository,
    MongoSessionStore,
    ScopeProvisioner,
    bootstrap_vault_token,
)
from app.users.services.account import AccountService


@dataclass
class AppResources:
    mongo: AsyncMongoClient
    service: AccountService

    async def close(self) -> None:
        await self.mongo.close()


async def build_resources() -> AppResources:
    mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/slm")
    database_name = os.environ.get("MONGO_DATABASE", "slm")
    mongo = AsyncMongoClient(mongo_uri)
    database = mongo[database_name]
    accounts = MongoAccountRepository(database["accounts"])
    sessions = MongoSessionStore(database["sessions"])
    await accounts.ensure_username_index()
    hasher = Argon2Hasher()
    dummy_hash = await hasher.hash("not-a-real-password")
    writer = HvacBlobWriter(
        vault_addr=os.environ.get("VAULT_ADDR", "http://127.0.0.1:8200"),
        vault_token=await _runtime_vault_token(),
        blob_connection=os.environ.get("AZURE_STORAGE_CONNECTION_STRING", ""),
    )
    service = AccountService(
        accounts=accounts,
        hasher=hasher,
        sessions=sessions,
        provisioner=ScopeProvisioner(
            pepper=os.environ.get("SCOPE_PEPPER", ""),
            writer=writer,
        ),
        dummy_hash=dummy_hash,
    )
    return AppResources(mongo=mongo, service=service)


async def _runtime_vault_token() -> str:
    existing = os.environ.get("VAULT_TOKEN", "")
    if existing != "":
        return existing
    bootstrap = os.environ.get("VAULT_BOOTSTRAP_TOKEN", "")
    if bootstrap == "":
        return ""
    address = os.environ.get("VAULT_ADDR", "http://127.0.0.1:8200")
    try:
        return await bootstrap_vault_token(address, bootstrap)
    except Exception:
        return ""


def cookie_secure_from_env() -> bool:
    return os.environ.get("COOKIE_SECURE", "false").lower() == "true"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    resources = await build_resources()
    app.state.account_service = resources.service
    app.state.cookie_secure = cookie_secure_from_env()
    app.state.resources = resources
    try:
        yield
    finally:
        await resources.close()
