class ShopException(Exception):
    code = 50000
    status_code = 500
    message = "Internal Server Error"

    def __init__(self, message=None):
        if message:
            self.message = message
        super().__init__(self.message)


class ValidationError(ShopException):
    code = 40001
    status_code = 400
    message = "Validation Error"


class AuthenticationError(ShopException):
    code = 40101
    status_code = 401
    message = "Authentication Failed"


class PermissionDeniedError(ShopException):
    code = 40301
    status_code = 403
    message = "Permission Denied"


class NotFoundError(ShopException):
    code = 40401
    status_code = 404
    message = "Resource Not Found"


class BusinessError(ShopException):
    code = 42201
    status_code = 422
    message = "Business Error"


class DatabaseError(ShopException):
    code = 50001
    status_code = 500
    message = "Database Error"


class InternalError(ShopException):
    code = 50002
    status_code = 500
    message = "Internal Error"
