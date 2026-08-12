import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.http import Http404
from django.core.exceptions import ValidationError, PermissionDenied

logger = logging.getLogger('apps')


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns consistent error envelopes:
    { success: false, errors: [...], message: str, code: str }
    """
    # Call DRF's default handler first
    response = exception_handler(exc, context)

    view = context.get('view', None)
    request = context.get('request', None)

    if response is not None:
        errors = []

        # Normalise DRF validation errors
        if hasattr(response, 'data'):
            data = response.data
            if isinstance(data, dict):
                for field, messages in data.items():
                    if isinstance(messages, list):
                        for msg in messages:
                            errors.append({'field': field, 'message': str(msg)})
                    else:
                        errors.append({'field': field, 'message': str(messages)})
            elif isinstance(data, list):
                for msg in data:
                    errors.append({'field': 'non_field_errors', 'message': str(msg)})
            else:
                errors.append({'field': 'detail', 'message': str(data)})

        response.data = {
            'success': False,
            'message': _get_error_message(exc),
            'code': _get_error_code(exc, response.status_code),
            'errors': errors,
        }

        # Log 5xx errors
        if response.status_code >= 500:
            logger.error(
                f"Server error: {exc}",
                exc_info=True,
                extra={'view': str(view), 'method': getattr(request, 'method', 'UNKNOWN')}
            )
        elif response.status_code >= 400:
            logger.warning(
                f"Client error {response.status_code}: {exc}",
                extra={'view': str(view), 'method': getattr(request, 'method', 'UNKNOWN')}
            )

        return response

    # Handle unhandled exceptions
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return Response({
        'success': False,
        'message': 'An unexpected error occurred. Please try again later.',
        'code': 'INTERNAL_SERVER_ERROR',
        'errors': [],
    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def _get_error_message(exc):
    from rest_framework.exceptions import (
        AuthenticationFailed, NotAuthenticated, PermissionDenied,
        NotFound, ValidationError, Throttled, MethodNotAllowed
    )
    if isinstance(exc, NotAuthenticated):
        return 'Authentication credentials were not provided.'
    if isinstance(exc, AuthenticationFailed):
        return 'Invalid authentication credentials.'
    if isinstance(exc, PermissionDenied):
        return 'You do not have permission to perform this action.'
    if isinstance(exc, NotFound):
        return 'The requested resource was not found.'
    if isinstance(exc, ValidationError):
        return 'Validation failed. Please check the submitted data.'
    if isinstance(exc, Throttled):
        return f'Request was throttled. Try again in {exc.wait} seconds.'
    if isinstance(exc, MethodNotAllowed):
        return f'Method not allowed.'
    return 'An error occurred while processing your request.'


def _get_error_code(exc, status_code):
    codes = {
        400: 'BAD_REQUEST',
        401: 'UNAUTHORIZED',
        403: 'FORBIDDEN',
        404: 'NOT_FOUND',
        405: 'METHOD_NOT_ALLOWED',
        409: 'CONFLICT',
        429: 'TOO_MANY_REQUESTS',
        500: 'INTERNAL_SERVER_ERROR',
    }
    return codes.get(status_code, f'HTTP_{status_code}')
