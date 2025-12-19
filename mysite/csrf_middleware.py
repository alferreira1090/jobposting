"""
Custom CSRF middleware for better error handling.
"""

from django.middleware.csrf import CsrfViewMiddleware
from django.contrib import messages
from django.shortcuts import render
from django.http import HttpResponseForbidden
import logging

logger = logging.getLogger(__name__)


class CustomCsrfViewMiddleware(CsrfViewMiddleware):
    """
    Custom CSRF middleware that provides better error messages and handling.
    """
    
    def _reject(self, request, reason):
        """
        Override the default CSRF rejection to provide better user feedback.
        """
        logger.warning(f"CSRF rejection: {reason} for {request.path} - User: {request.user}")
        
        # Add user-friendly message
        if hasattr(request, '_messages'):
            if reason == "CSRF cookie not set.":
                messages.error(request, 'Security verification failed. Please refresh the page and try again.')
            elif reason == "CSRF token missing or incorrect.":
                messages.error(request, 'Security verification failed. Please refresh the page and try again.')
            else:
                messages.error(request, 'Security verification failed. Please try again.')
        
        # Return custom 403 page
        return HttpResponseForbidden(render(request, 'errors/403.html', {
            'exception': f'CSRF verification failed: {reason}',
            'request_path': request.path,
            'csrf_error': True,
        }))