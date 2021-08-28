from fastapi import Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.api.controllers.auth import decode_access_token
from src.api.schema.auth import TokenData
from src.core.exceptions import InvalidAuthenticationScheme, InvalidToken, InvalidAuthorization

jwt_bearer = HTTPBearer(scheme_name='AccessToken', auto_error=False)


def requires_access_token(credentials: HTTPAuthorizationCredentials = Security(jwt_bearer)) -> TokenData:
    if credentials:
        if not credentials.scheme == "Bearer":
            raise InvalidAuthenticationScheme

        if token_data := decode_access_token(credentials.credentials):
            return token_data

        raise InvalidToken
    else:
        raise InvalidAuthorization
