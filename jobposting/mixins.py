from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy


class ManagerRequiredMixin(LoginRequiredMixin):
    """
    Mixin that requires the user to be authenticated and have manager role (is_staff=True).
    Raises PermissionDenied (403) if user is not a manager.
    """
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        if not request.user.is_staff:
            # Add helpful message for better user experience
            if hasattr(request.user, 'candidate'):
                raise PermissionDenied("This page is for managers only. You are logged in as a candidate.")
            else:
                raise PermissionDenied("You must be a manager to access this page. Please contact your administrator if you believe this is an error.")
        
        return super().dispatch(request, *args, **kwargs)


class CandidateRequiredMixin(LoginRequiredMixin):
    """
    Mixin that requires the user to be authenticated and have candidate role.
    A candidate is a regular user (not staff) with a Candidate profile.
    Raises PermissionDenied (403) if user is a manager or doesn't have a candidate profile.
    """
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        if request.user.is_staff:
            raise PermissionDenied("This page is for candidates only. You are logged in as a manager.")
        
        # Check if user has a candidate profile
        if not hasattr(request.user, 'candidate'):
            # Redirect to candidate registration instead of showing 403
            messages.info(request, "Please complete your candidate registration to access this page.")
            return redirect('jobposting:candidate_register')
        
        return super().dispatch(request, *args, **kwargs)


class AuthenticatedUserRequiredMixin(LoginRequiredMixin):
    """
    Mixin that requires the user to be authenticated.
    This is a wrapper around Django's LoginRequiredMixin for consistency.
    """
    pass