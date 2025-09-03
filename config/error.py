from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.http import HttpRequest, HttpResponse

from django_ratelimit.decorators import ratelimit
# import sentry_sdk
from .utils import logger


ERROR_CONFIG = {
    400: {
        'title': 'Bad Request',
        'message': 'The server could not understand your request. Please check your input and try again.',
        'log_level': 'info',
    },
    403: {
        'title': 'Permission Denied',
        'message': 'You do not have permission to access this page. Please log in or contact support.',
        'log_level': 'info',
    },
    404: {
        'title': 'Page Not Found',
        'message': 'The page you are looking for does not exist. Try returning to the homepage.',
        'log_level': 'info',
    },
    500: {
        'title': 'Server Error',
        'message': 'An unexpected error occurred. Our team has been notified, and we’re working to fix it.',
        'log_level': 'error',
    },
    'csrf': {
        'title': 'CSRF Verification Failed',
        'message': 'Your session has expired or the request was invalid. Please try again.',
        'log_level': 'warning',
    },
}

@ratelimit(key='ip', rate='10/m', method='ALL', block=True)
def handle_error(request: HttpRequest, error_code: int, exception=None, reason='') -> HttpResponse:
    """
    Unified handler for HTTP errors and CSRF failures.

    Args:
        request: The incoming HTTP request.
        error_code: The HTTP status code (400, 403, 404, 500, or 'csrf' for CSRF failures).
        exception: The exception that triggered the error (if any).
        reason: The reason for CSRF failure (if applicable).

    Returns:
        HttpResponse: Rendered error page with appropriate status code.
    """
    # if error_code == 500 and exception:
    #     sentry_sdk.capture_exception(exception)
    config = ERROR_CONFIG.get(error_code, ERROR_CONFIG[500])
    is_csrf = error_code == 'csrf'

    # Log the error
    log_message = (
        f"{config['title']} (Code: {error_code}) on {request.path} "
        f"for user {request.user.email if request.user.is_authenticated else 'anonymous'}"
    )
    if exception:
        log_message += f" | Exception: {str(exception)}"
    if is_csrf:
        log_message += f" | Reason: {reason}"

    log_func = getattr(logger, config['log_level'])
    log_func(log_message)

    # Prepare context
    context = {
        'error_code': error_code,
        'error_title': config['title'],
        'error_message': config['message'],
        'is_authenticated': request.user.is_authenticated,
        'show_debug': settings.DEBUG and exception and not is_csrf,
        'debug_info': str(exception) if settings.DEBUG and exception else '',
    }

    # Add message for user feedback
    messages.add_message(
        request,
        messages.ERROR if error_code != 'csrf' else messages.WARNING,
        config['message'],
        extra_tags='danger' if error_code != 'csrf' else 'warning'
    )

    # Handle CSRF-specific redirection
    if is_csrf and request.method == 'POST':
        referer = request.META.get('HTTP_REFERER')
        if referer:
            return redirect(referer)

    return render(request, 'error/error.html', context, status=400 if is_csrf else error_code)

def custom_400(request, exception=None):
    return handle_error(request, 400, exception)

def custom_403(request, exception=None):
    return handle_error(request, 403, exception)

def custom_404(request, exception=None):
    return handle_error(request, 404, exception)

def custom_500(request, exception=None):
    return handle_error(request, 500, exception)

def csrf_failure(request, reason=''):
    return handle_error(request, 'csrf', reason=reason)

handler400 = custom_400
handler403 = custom_403
handler404 = custom_404
handler500 = custom_500