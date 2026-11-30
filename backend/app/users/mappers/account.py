from app.users.dtos.account import LoginAccount, RegisterAccount
from app.users.schemas.account import LoginRequest, RegisterRequest


def to_register_account(body: RegisterRequest) -> RegisterAccount:
    return RegisterAccount(
        username=body.username,
        password=body.password,
        birth_date=body.birth_date,
    )


def to_login_account(body: LoginRequest) -> LoginAccount:
    return LoginAccount(username=body.username, password=body.password)
