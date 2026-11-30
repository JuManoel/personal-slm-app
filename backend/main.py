from fastapi import FastAPI

from app.di import lifespan
from app.users.routes.account import handle_rejected, router
from app.users.services.account import AccountRejected

app = FastAPI(title="backend", lifespan=lifespan)
app.include_router(router)
app.add_exception_handler(AccountRejected, handle_rejected)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Hello from backend!"}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
