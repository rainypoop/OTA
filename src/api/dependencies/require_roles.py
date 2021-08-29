from typing import List

from fastapi import Depends

from src.api.dependencies.requires_access_token import requires_access_token
from src.api.schema.auth import TokenData
from src.core.exceptions import InvalidRole


class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, token_data: TokenData = Depends(requires_access_token)):
        if token_data.role not in self.allowed_roles:
            raise InvalidRole
