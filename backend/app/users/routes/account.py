from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Request, Response
from fastapi.responses import JSONResponse

from app.users.mappers.account import to_login_account, to_register_account
from app.users.schemas.account import (
    AccountResponse,
    ErrorBody,
    LoginRequest,
    RegisterRequest,
)
from app.users.services.account import AccountRejected, AccountService

SESSION_COOKIE = "slm_session"

router = APIRouter(prefix="/api")


def get_account_service(request: Request) -> AccountService:
    service = request.app.state.account_service
    if not isinstance(service, AccountService):
        raise RuntimeError("account service is not configured")
    return service


def status_for(code: str) -> int:
    if code == "validation":
        return 422
    if code == "username_taken":
        return 409
    if code == "invalid_credentials" or code == "unauthenticated":
        return 401
    raise RuntimeError(code)


def rejected_response(error: AccountRejected) -> JSONResponse:
    body = ErrorBody(code=error.code, fields=error.fields)
    return JSONResponse(status_code=status_for(error.code), content=body.model_dump())


def apply_session_cookie(response: Response, session_id: str, secure: bool) -> None:
    response.set_cookie(
        key=SESSION_COOKIE,
        value=session_id,
        httponly=True,
        secure=secure,
        samesite="lax",
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(key=SESSION_COOKIE, path="/")


@router.post("/accounts", status_code=201)
async def register_account(
    body: RegisterRequest,
    request: Request,
    response: Response,
    service: Annotated[AccountService, Depends(get_account_service)],
) -> AccountResponse:
    signed_in = await service.register(to_register_account(body))
    apply_session_cookie(
        response,
        signed_in.session_id,
        request.app.state.cookie_secure,
    )
    return AccountResponse(username=signed_in.username)


@router.post("/sessions")
async def login_account(
    body: LoginRequest,
    request: Request,
    response: Response,
    service: Annotated[AccountService, Depends(get_account_service)],
) -> AccountResponse:
    signed_in = await service.login(to_login_account(body))
    apply_session_cookie(
        response,
        signed_in.session_id,
        request.app.state.cookie_secure,
    )
    return AccountResponse(username=signed_in.username)


@router.get("/sessions/current")
async def current_account(
    request: Request,
    service: Annotated[AccountService, Depends(get_account_service)],
) -> AccountResponse:
    current = await service.current(request.cookies.get(SESSION_COOKIE))
    return AccountResponse(username=current.username)


@router.delete("/sessions/current", status_code=204)
async def logout_account(
    request: Request,
    response: Response,
    service: Annotated[AccountService, Depends(get_account_service)],
) -> Response:
    await service.logout(request.cookies.get(SESSION_COOKIE))
    clear_session_cookie(response)
    return Response(status_code=204)


async def handle_rejected(_request: Request, error: AccountRejected) -> JSONResponse:
    return rejected_response(error)


def create_app(service: AccountService, *, cookie_secure: bool = False) -> FastAPI:
    app = FastAPI()
    app.state.account_service = service
    app.state.cookie_secure = cookie_secure
    app.include_router(router)
    app.add_exception_handler(AccountRejected, handle_rejected)
    return app
