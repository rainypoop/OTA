from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.api.controllers.auth import authenticate_user, create_access_token
from src.api.dependencies.database_session import get_db
from src.api.dependencies.requires_api_key import get_api_key
from src.api.schema.auth import Token
from src.api.schema.user import UserIn
from src.core.exceptions import InvalidUserCredentials, UserDeletedError, UserNotRegisteredError
from src.core.utils import get_api_error_docs

auth_router = APIRouter(tags=['Auth'])


@auth_router.post(
    '/login',
    response_model=Token,
    dependencies=[Depends(get_api_key)],
    responses={
        **get_api_error_docs(InvalidUserCredentials),
        **get_api_error_docs(UserNotRegisteredError),
        **get_api_error_docs(UserDeletedError)

    }
)
def login(user: UserIn, session: Session = Depends(get_db)):
    user = authenticate_user(session, user.username, user.password)
    access_token = create_access_token(user.username)
    return Token(jwt=access_token)


# @auth_router.post(
#     '/verify_token',
#     response_model=UserOut,
#     responses={
#         **get_api_error_docs(InvalidToken),
#     }
# )
# def verify(jwt: TokenData = Depends(requires_access_token)):
#     return UserOut(username=jwt.sub)
