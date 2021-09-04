from fastapi import status


class APIError(Exception):
    """
    General Error for the API
    """
    msg: str
    status_code: int = 400

    def __init__(self, msg: str):
        self.msg = msg

    def __str__(self):
        return self.msg


class UsernameTakenError(APIError):
    status_code = status.HTTP_409_CONFLICT
    msg = f"Username is already taken."

    def __init__(self):
        pass


class InvalidAPIKey(APIError):
    status_code = status.HTTP_401_UNAUTHORIZED
    msg = "Invalid API Key."

    def __init__(self):
        pass


class InvalidUserCredentials(APIError):
    status_code = status.HTTP_401_UNAUTHORIZED
    msg = "Username or password is incorrect."

    def __init__(self):
        pass


class UserNotRegisteredError(APIError):
    status_code = status.HTTP_404_NOT_FOUND
    msg = f"User account does not exist."

    def __init__(self):
        pass


class UserDeletedError(APIError):
    status_code = status.HTTP_410_GONE
    msg = f"User account has been deleted."

    def __init__(self):
        pass


class ResourceDuplicateError(APIError):
    status_code = status.HTTP_409_CONFLICT
    msg = f"The specified resource is already existing."

    def __init__(self):
        pass


class ResourceDeletedError(APIError):
    status_code = status.HTTP_410_GONE
    msg = f"The specified resource has been deleted."

    def __init__(self):
        pass


class ResourceNotFoundError(APIError):
    status_code = status.HTTP_404_NOT_FOUND
    msg = f"The specified resource is not found."

    def __init__(self):
        pass


class InvalidAuthenticationScheme(APIError):
    status_code = status.HTTP_403_FORBIDDEN
    msg = f"Invalid authentication scheme."

    def __init__(self):
        pass


class InvalidAuthorization(APIError):
    status_code = status.HTTP_403_FORBIDDEN
    msg = f"Invalid authorization code."

    def __init__(self):
        pass


class InvalidToken(APIError):
    status_code = status.HTTP_403_FORBIDDEN
    msg = f"Invalid token."

    def __init__(self):
        pass


class ExpiredToken(APIError):
    status_code = status.HTTP_403_FORBIDDEN
    msg = f"Expired token."

    def __init__(self):
        pass


class InvalidRole(APIError):
    status_code = status.HTTP_403_FORBIDDEN
    msg = f"User role is not allowed."

    def __init__(self):
        pass


class MessageNotFound(APIError):
    status_code = status.HTTP_404_NOT_FOUND
    msg = f"The message details does not exist."

    def __init__(self):
        pass


class MessageIDConflict(APIError):
    status_code = status.HTTP_409_CONFLICT
    msg = f"The message cannot be created due to key constraints."

    def __init__(self):
        pass


class MessageOwnershipError(APIError):
    status_code = status.HTTP_403_FORBIDDEN
    msg = f"The message is already owned by another user."

    def __init__(self):
        pass


class MessageAlreadyConfirmed(APIError):
    status_code = status.HTTP_409_CONFLICT
    msg = f"The message has been confirmed already."

    def __init__(self):
        pass


class MessageConfirmationError(APIError):
    status_code = status.HTTP_400_BAD_REQUEST
    msg = f"The message cannot be confirmed."

    def __init__(self):
        pass


class MessagePhoneNumberNotFound(APIError):
    status_code = status.HTTP_404_NOT_FOUND
    msg = f"The phone number/s to confirm is/are not part of the database."

    def __init__(self):
        pass


class MessagePhoneNumberInvalid(APIError):
    status_code = status.HTTP_406_NOT_ACCEPTABLE
    msg = f"The phone number/s to confirm is/are invalid."

    def __init__(self):
        pass


class NothingToSend(APIError):
    status_code = status.HTTP_204_NO_CONTENT
    msg = f"There is no message to send."

    def __init__(self):
        pass
