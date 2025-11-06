"""Custom exception classes for the application"""

class AppException(Exception):
    """Base application exception"""
    def __init__(self, message, status_code=500, error_code=None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or 'INTERNAL_ERROR'
        super().__init__(self.message)

class ValidationError(AppException):
    """Raised when validation fails"""
    def __init__(self, message, field=None):
        self.field = field
        super().__init__(message, 400, 'VALIDATION_ERROR')

class NotFoundError(AppException):
    """Raised when resource is not found"""
    def __init__(self, resource_type, resource_id):
        message = f'{resource_type} with id {resource_id} not found'
        super().__init__(message, 404, 'NOT_FOUND')

class DuplicateError(AppException):
    """Raised when trying to create a duplicate resource"""
    def __init__(self, message):
        super().__init__(message, 409, 'DUPLICATE_RESOURCE')

class UnauthorizedError(AppException):
    """Raised when user is not authorized"""
    def __init__(self, message='Unauthorized access'):
        super().__init__(message, 401, 'UNAUTHORIZED')

class ForbiddenError(AppException):
    """Raised when user doesn't have permission"""
    def __init__(self, message='Access forbidden'):
        super().__init__(message, 403, 'FORBIDDEN')
