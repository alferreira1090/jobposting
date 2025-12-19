from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def manager_required(view_func):
    """
    Decorator that requires the user to be authenticated and have manager role (is_staff=True).
    Raises PermissionDenied (403) if user is not a manager.
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            # Add helpful message for better user experience
            if hasattr(request.user, 'candidate'):
                raise PermissionDenied("This page is for managers only. You are logged in as a candidate.")
            else:
                raise PermissionDenied("You must be a manager to access this page. Please contact your administrator if you believe this is an error.")
        return view_func(request, *args, **kwargs)
    return wrapper


def candidate_required(view_func):
    """
    Decorator that requires the user to be authenticated and have candidate role.
    A candidate is a regular user (not staff) with a Candidate profile.
    Raises PermissionDenied (403) if user is a manager or doesn't have a candidate profile.
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.is_staff:
            raise PermissionDenied("This page is for candidates only. You are logged in as a manager.")
        
        # Check if user has a candidate profile
        if not hasattr(request.user, 'candidate'):
            # Redirect to candidate registration instead of showing 403
            messages.info(request, "Please complete your candidate registration to access this page.")
            return redirect('jobposting:candidate_register')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def authenticated_user_required(view_func):
    """
    Decorator that requires the user to be authenticated.
    This is a wrapper around Django's login_required for consistency.
    """
    return login_required(view_func)


def is_manager(user):
    """
    Helper function to determine if a user is a manager.
    Returns True if user is authenticated and has is_staff=True.
    """
    return user.is_authenticated and user.is_staff


def is_candidate(user):
    """
    Helper function to determine if a user is a candidate.
    Returns True if user is authenticated, not staff, and has a candidate profile.
    """
    return user.is_authenticated and not user.is_staff and hasattr(user, 'candidate')


def get_user_role(user):
    """
    Helper function to determine user role.
    Returns 'manager', 'candidate', or None.
    """
    if not user.is_authenticated:
        return None
    
    if user.is_staff:
        return 'manager'
    
    if hasattr(user, 'candidate'):
        return 'candidate'
    
    return None