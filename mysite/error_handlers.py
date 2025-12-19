"""
Custom error handlers for the Django application.
"""

from django.shortcuts import render
from django.http import HttpResponseNotFound, HttpResponseServerError, HttpResponseForbidden
from django.contrib import messages
import logging

logger = logging.getLogger(__name__)


def handler403(request, exception=None):
    """
    Custom 403 error handler for permission denied errors.
    """
    logger.warning(f"403 Forbidden: {request.path} - User: {request.user} - Exception: {exception}")
    
    # Add a user-friendly message
    if hasattr(request, '_messages'):
        if request.user.is_authenticated:
            if request.user.is_staff:
                messages.error(request, 'You do not have permission to access this page. This page may be for candidates only.')
            elif hasattr(request.user, 'candidate'):
                messages.error(request, 'You do not have permission to access this page. This page may be for managers only.')
            else:
                messages.error(request, 'You need to complete your profile setup to access this page.')
        else:
            messages.error(request, 'You need to log in to access this page.')
    
    return HttpResponseForbidden(render(request, 'errors/403.html', {
        'exception': exception,
        'request_path': request.path,
    }))


def handler404(request, exception=None):
    """
    Custom 404 error handler for page not found errors.
    """
    logger.warning(f"404 Not Found: {request.path} - User: {request.user}")
    
    # Add a user-friendly message
    if hasattr(request, '_messages'):
        messages.error(request, 'The page you are looking for could not be found.')
    
    return HttpResponseNotFound(render(request, 'errors/404.html', {
        'exception': exception,
        'request_path': request.path,
    }))


def handler500(request):
    """
    Custom 500 error handler for server errors.
    """
    logger.error(f"500 Server Error: {request.path} - User: {request.user}")
    
    return HttpResponseServerError(render(request, 'errors/500.html', {
        'request_path': request.path,
    }))


def csrf_failure(request, reason=""):
    """
    Custom CSRF failure handler.
    """
    logger.warning(f"CSRF Failure: {request.path} - User: {request.user} - Reason: {reason}")
    
    # Add a user-friendly message
    if hasattr(request, '_messages'):
        messages.error(request, 'Security verification failed. Please try again.')
    
    return HttpResponseForbidden(render(request, 'errors/403.html', {
        'exception': f'CSRF verification failed: {reason}',
        'request_path': request.path,
        'csrf_error': True,
    }))