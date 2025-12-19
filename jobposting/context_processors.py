from .decorators import is_manager, is_candidate, get_user_role


def user_role_context(request):
    """
    Context processor that adds user role information to all templates.
    Adds the following variables to template context:
    - is_manager: Boolean indicating if user is a manager
    - is_candidate: Boolean indicating if user is a candidate
    - user_role: String indicating user role ('manager', 'candidate', or None)
    """
    if request.user.is_authenticated:
        return {
            'is_manager': is_manager(request.user),
            'is_candidate': is_candidate(request.user),
            'user_role': get_user_role(request.user),
        }
    else:
        return {
            'is_manager': False,
            'is_candidate': False,
            'user_role': None,
        }