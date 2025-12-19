from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib import messages
from django.views.generic import CreateView, UpdateView, ListView, DetailView
from django.urls import reverse_lazy
from django.http import HttpResponseRedirect
from django.core.exceptions import PermissionDenied
from .forms import CandidateRegistrationForm, PositionForm, PositionFilterForm, ApplicationForm
from .models import Candidate, Position, Application
from .decorators import candidate_required, manager_required
from .mixins import CandidateRequiredMixin, ManagerRequiredMixin


class CandidateRegistrationView(CreateView):
    """View for candidate registration."""
    model = Candidate
    form_class = CandidateRegistrationForm
    template_name = 'jobposting/candidate_registration.html'
    success_url = reverse_lazy('jobposting:candidate_dashboard')
    
    def dispatch(self, request, *args, **kwargs):
        """Redirect authenticated users to appropriate dashboard."""
        if request.user.is_authenticated:
            if request.user.is_staff:
                # Redirect managers to manager dashboard
                messages.info(request, 'You are already logged in as a manager.')
                return redirect('jobposting:manager_dashboard')
            elif hasattr(request.user, 'candidate'):
                # Redirect existing candidates to their dashboard
                messages.info(request, 'You are already registered and logged in.')
                return redirect('jobposting:candidate_dashboard')
        
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        """Handle successful form submission."""
        try:
            candidate = form.save()
            # Log in the newly registered user
            login(self.request, candidate.user)
            messages.success(self.request, 'Registration successful! Welcome to the job posting system.')
            return super().form_valid(form)
        except Exception as e:
            messages.error(self.request, 'An error occurred during registration. Please try again or contact support.')
            return self.form_invalid(form)
    
    def form_invalid(self, form):
        """Handle form validation errors."""
        # Extract specific error messages for better user feedback
        error_messages = []
        
        for field, errors in form.errors.items():
            if field == '__all__':
                error_messages.extend(errors)
            else:
                field_obj = form.fields.get(field)
                if field_obj and hasattr(field_obj, 'label') and field_obj.label:
                    field_label = field_obj.label
                else:
                    field_label = field.replace('_', ' ').title()
                for error in errors:
                    error_messages.append(f"{field_label}: {error}")
        
        if error_messages:
            for error in error_messages:
                messages.error(self.request, error)
        else:
            messages.error(self.request, 'Registration failed. Please correct the errors below and try again.')
        
        return super().form_invalid(form)


@candidate_required
def candidate_dashboard_placeholder(request):
    """Placeholder view for candidate dashboard - will be implemented in later tasks."""
    return render(request, 'jobposting/candidate_dashboard_placeholder.html')


@manager_required
def manager_dashboard(request):
    """Manager dashboard showing positions with application counts and recent activity."""
    # Get manager's positions with application counts
    positions = Position.objects.filter(created_by=request.user).prefetch_related('application_set__candidate')
    
    # Calculate statistics
    total_positions = positions.count()
    open_positions = positions.filter(status='open').count()
    closed_positions = positions.filter(status='closed').count()
    total_applications = Application.objects.filter(position__created_by=request.user).count()
    
    # Get recent applications (last 10)
    recent_applications = Application.objects.filter(
        position__created_by=request.user
    ).select_related('candidate', 'position').order_by('-applied_at')[:10]
    
    # Get positions with application counts for dashboard table
    positions_with_counts = []
    for position in positions:
        application_count = position.application_set.count()
        positions_with_counts.append({
            'position': position,
            'application_count': application_count
        })
    
    # Sort by application count descending, then by created date
    positions_with_counts.sort(key=lambda x: (-x['application_count'], -x['position'].created_at.timestamp()))
    
    context = {
        'total_positions': total_positions,
        'open_positions': open_positions,
        'closed_positions': closed_positions,
        'total_applications': total_applications,
        'positions_with_counts': positions_with_counts,
        'recent_applications': recent_applications,
    }
    
    return render(request, 'jobposting/manager_dashboard.html', context)


class PositionListView(ManagerRequiredMixin, ListView):
    """View for managers to list all their positions."""
    model = Position
    template_name = 'jobposting/position_list.html'
    context_object_name = 'positions'
    paginate_by = 10
    
    def get_queryset(self):
        """Return only positions created by the current manager."""
        return Position.objects.filter(created_by=self.request.user)
    
    def get_context_data(self, **kwargs):
        """Add additional context data."""
        context = super().get_context_data(**kwargs)
        context['total_positions'] = self.get_queryset().count()
        context['open_positions'] = self.get_queryset().filter(status='open').count()
        context['closed_positions'] = self.get_queryset().filter(status='closed').count()
        return context


class PositionCreateView(ManagerRequiredMixin, CreateView):
    """View for managers to create new positions."""
    model = Position
    form_class = PositionForm
    template_name = 'jobposting/position_form.html'
    success_url = reverse_lazy('jobposting:position_list')
    
    def form_valid(self, form):
        """Set the created_by field to the current user."""
        form.instance.created_by = self.request.user
        messages.success(self.request, f'Position "{form.instance.title}" has been created successfully.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        """Handle form validation errors."""
        # Extract specific error messages for better user feedback
        error_messages = []
        
        for field, errors in form.errors.items():
            if field == '__all__':
                error_messages.extend(errors)
            else:
                field_obj = form.fields.get(field)
                if field_obj and hasattr(field_obj, 'label') and field_obj.label:
                    field_label = field_obj.label
                else:
                    field_label = field.replace('_', ' ').title()
                for error in errors:
                    error_messages.append(f"{field_label}: {error}")
        
        if error_messages:
            for error in error_messages:
                messages.error(self.request, error)
        else:
            messages.error(self.request, 'Failed to create position. Please correct the errors below and try again.')
        
        return super().form_invalid(form)
    
    def get_context_data(self, **kwargs):
        """Add additional context data."""
        context = super().get_context_data(**kwargs)
        context['form_title'] = 'Create New Position'
        context['submit_text'] = 'Create Position'
        return context


class PositionUpdateView(ManagerRequiredMixin, UpdateView):
    """View for managers to update their positions."""
    model = Position
    form_class = PositionForm
    template_name = 'jobposting/position_form.html'
    success_url = reverse_lazy('jobposting:position_list')
    
    def get_queryset(self):
        """Ensure managers can only update their own positions."""
        return Position.objects.filter(created_by=self.request.user)
    
    def form_valid(self, form):
        """Handle successful form submission."""
        messages.success(self.request, f'Position "{form.instance.title}" has been updated successfully.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        """Handle form validation errors."""
        # Extract specific error messages for better user feedback
        error_messages = []
        
        for field, errors in form.errors.items():
            if field == '__all__':
                error_messages.extend(errors)
            else:
                field_obj = form.fields.get(field)
                if field_obj and hasattr(field_obj, 'label') and field_obj.label:
                    field_label = field_obj.label
                else:
                    field_label = field.replace('_', ' ').title()
                for error in errors:
                    error_messages.append(f"{field_label}: {error}")
        
        if error_messages:
            for error in error_messages:
                messages.error(self.request, error)
        else:
            messages.error(self.request, 'Failed to update position. Please correct the errors below and try again.')
        
        return super().form_invalid(form)
    
    def get_context_data(self, **kwargs):
        """Add additional context data."""
        context = super().get_context_data(**kwargs)
        context['form_title'] = f'Edit Position: {self.object.title}'
        context['submit_text'] = 'Update Position'
        return context


@manager_required
def position_close(request, pk):
    """View for managers to close their positions."""
    try:
        position = get_object_or_404(Position, pk=pk, created_by=request.user)
    except:
        messages.error(request, 'The position you are trying to close could not be found or you do not have permission to modify it.')
        return HttpResponseRedirect(reverse_lazy('jobposting:position_list'))
    
    if position.status == 'closed':
        messages.warning(request, f'Position "{position.title}" is already closed.')
    else:
        try:
            position.status = 'closed'
            position.save()
            application_count = position.application_set.count()
            messages.success(
                request, 
                f'Position "{position.title}" has been closed successfully. No new applications will be accepted. '
                f'Existing applications ({application_count}) have been preserved.'
            )
        except Exception as e:
            messages.error(request, f'An error occurred while closing position "{position.title}". Please try again or contact support.')
    
    return HttpResponseRedirect(reverse_lazy('jobposting:position_list'))


@manager_required
def position_reopen(request, pk):
    """View for managers to reopen their closed positions."""
    try:
        position = get_object_or_404(Position, pk=pk, created_by=request.user)
    except:
        messages.error(request, 'The position you are trying to reopen could not be found or you do not have permission to modify it.')
        return HttpResponseRedirect(reverse_lazy('jobposting:position_list'))
    
    if position.status == 'open':
        messages.warning(request, f'Position "{position.title}" is already open and accepting applications.')
    else:
        try:
            position.status = 'open'
            position.save()
            messages.success(
                request, 
                f'Position "{position.title}" has been reopened successfully. Applications are now being accepted again.'
            )
        except Exception as e:
            messages.error(request, f'An error occurred while reopening position "{position.title}". Please try again or contact support.')
    
    return HttpResponseRedirect(reverse_lazy('jobposting:position_list'))


class PositionBrowseView(CandidateRequiredMixin, ListView):
    """View for candidates to browse and filter open positions."""
    model = Position
    template_name = 'jobposting/position_browse.html'
    context_object_name = 'positions'
    paginate_by = 10
    
    def get_queryset(self):
        """Return only open positions, optionally filtered by department and location."""
        queryset = Position.objects.filter(status='open').order_by('-created_at')
        
        # Get filter parameters from GET request
        department = self.request.GET.get('department', '').strip()
        location = self.request.GET.get('location', '').strip()
        
        # Apply filters if provided
        if department:
            queryset = queryset.filter(department__icontains=department)
        
        if location:
            queryset = queryset.filter(location__icontains=location)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        """Add filter form and application status to context."""
        context = super().get_context_data(**kwargs)
        
        # Add filter form with current values
        initial_data = {
            'department': self.request.GET.get('department', ''),
            'location': self.request.GET.get('location', ''),
        }
        context['filter_form'] = PositionFilterForm(initial=initial_data)
        
        # Get candidate's applications to show application status
        candidate = self.request.user.candidate
        applied_position_ids = Application.objects.filter(
            candidate=candidate
        ).values_list('position_id', flat=True)
        context['applied_position_ids'] = list(applied_position_ids)
        
        # Add summary statistics
        context['total_open_positions'] = Position.objects.filter(status='open').count()
        context['filtered_count'] = self.get_queryset().count()
        
        return context


class ApplicationCreateView(CandidateRequiredMixin, CreateView):
    """View for candidates to apply for positions."""
    model = Application
    form_class = ApplicationForm
    template_name = 'jobposting/application_form.html'
    
    def dispatch(self, request, *args, **kwargs):
        """Get the position and validate it exists."""
        try:
            self.position = get_object_or_404(Position, pk=kwargs['position_pk'])
        except:
            messages.error(request, 'The position you are trying to apply for could not be found.')
            return redirect('jobposting:position_browse')
        return super().dispatch(request, *args, **kwargs)
    
    def get_form_kwargs(self):
        """Pass candidate and position to the form."""
        kwargs = super().get_form_kwargs()
        kwargs['candidate'] = self.request.user.candidate
        kwargs['position'] = self.position
        return kwargs
    
    def form_valid(self, form):
        """Handle successful application submission."""
        try:
            result = super().form_valid(form)
            messages.success(
                self.request, 
                f'Your application for "{self.position.title}" has been submitted successfully!'
            )
            return result
        except Exception as e:
            messages.error(self.request, 'An error occurred while submitting your application. Please try again or contact support.')
            return self.form_invalid(form)
    
    def form_invalid(self, form):
        """Handle form validation errors."""
        # Extract specific error messages for better user feedback
        error_messages = []
        
        for field, errors in form.errors.items():
            if field == '__all__':
                error_messages.extend(errors)
            else:
                for error in errors:
                    error_messages.append(error)
        
        if error_messages:
            for error in error_messages:
                messages.error(self.request, error)
        else:
            messages.error(self.request, 'Unable to submit application. Please try again.')
        
        return super().form_invalid(form)
    
    def get_success_url(self):
        """Redirect to position browse page after successful application."""
        return reverse_lazy('jobposting:position_browse')
    
    def get_context_data(self, **kwargs):
        """Add position to context."""
        context = super().get_context_data(**kwargs)
        context['position'] = self.position
        return context


class CandidateApplicationListView(CandidateRequiredMixin, ListView):
    """View for candidates to see their applications."""
    model = Application
    template_name = 'jobposting/candidate_applications.html'
    context_object_name = 'applications'
    paginate_by = 10
    
    def get_queryset(self):
        """Return only applications for the current candidate."""
        return Application.objects.filter(
            candidate=self.request.user.candidate
        ).select_related('position').order_by('-applied_at')
    
    def get_context_data(self, **kwargs):
        """Add summary statistics to context."""
        context = super().get_context_data(**kwargs)
        candidate = self.request.user.candidate
        
        context['total_applications'] = Application.objects.filter(candidate=candidate).count()
        context['open_position_applications'] = Application.objects.filter(
            candidate=candidate, 
            position__status='open'
        ).count()
        context['closed_position_applications'] = Application.objects.filter(
            candidate=candidate, 
            position__status='closed'
        ).count()
        
        return context


@candidate_required
def application_withdraw(request, pk):
    """View for candidates to withdraw their applications."""
    try:
        application = get_object_or_404(
            Application, 
            pk=pk, 
            candidate=request.user.candidate
        )
    except:
        messages.error(
            request, 
            'The application you are trying to withdraw could not be found. It may have already been withdrawn or removed.'
        )
        return HttpResponseRedirect(reverse_lazy('jobposting:candidate_applications'))
    
    # Check if position is still open
    if application.position.status != 'open':
        messages.error(
            request, 
            f'Cannot withdraw application for "{application.position.title}" because the position is closed. Closed positions do not allow application changes.'
        )
    else:
        try:
            position_title = application.position.title
            application.delete()
            messages.success(
                request, 
                f'Your application for "{position_title}" has been withdrawn successfully. You can apply again if the position remains open.'
            )
        except Exception as e:
            messages.error(
                request,
                f'An error occurred while withdrawing your application for "{application.position.title}". Please try again or contact support.'
            )
    
    return HttpResponseRedirect(reverse_lazy('jobposting:candidate_applications'))


class ManagerApplicationListView(ManagerRequiredMixin, ListView):
    """View for managers to see all applications for their positions."""
    model = Application
    template_name = 'jobposting/manager_applications.html'
    context_object_name = 'applications'
    paginate_by = 20
    
    def get_queryset(self):
        """Return applications for manager's positions, optionally filtered by position, department, or date range."""
        queryset = Application.objects.filter(
            position__created_by=self.request.user
        ).select_related('candidate', 'position').order_by('-applied_at')
        
        # Filter by position if specified
        position_id = self.request.GET.get('position')
        if position_id:
            try:
                position_id = int(position_id)
                queryset = queryset.filter(position_id=position_id)
            except (ValueError, TypeError):
                pass  # Invalid position ID, ignore filter
        
        # Filter by department if specified
        department = self.request.GET.get('department', '').strip()
        if department:
            queryset = queryset.filter(candidate__current_department__icontains=department)
        
        # Filter by position status if specified
        position_status = self.request.GET.get('position_status')
        if position_status in ['open', 'closed']:
            queryset = queryset.filter(position__status=position_status)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        """Add filter form and statistics to context."""
        context = super().get_context_data(**kwargs)
        
        # Get manager's positions for filter dropdown
        manager_positions = Position.objects.filter(
            created_by=self.request.user
        ).order_by('title')
        
        # Get unique departments from candidates who applied to manager's positions
        candidate_departments = Application.objects.filter(
            position__created_by=self.request.user
        ).values_list('candidate__current_department', flat=True).distinct().order_by('candidate__current_department')
        
        context['manager_positions'] = manager_positions
        context['candidate_departments'] = [dept for dept in candidate_departments if dept]
        context['selected_position_id'] = self.request.GET.get('position', '')
        context['selected_department'] = self.request.GET.get('department', '')
        context['selected_position_status'] = self.request.GET.get('position_status', '')
        
        # Add statistics
        total_applications = Application.objects.filter(
            position__created_by=self.request.user
        ).count()
        
        filtered_count = self.get_queryset().count()
        
        context['total_applications'] = total_applications
        context['filtered_count'] = filtered_count
        
        return context


class ApplicationDetailView(ManagerRequiredMixin, DetailView):
    """View for managers to see detailed candidate information for a specific application."""
    model = Application
    template_name = 'jobposting/application_detail.html'
    context_object_name = 'application'
    
    def get_object(self):
        """Get the application, ensuring it belongs to the manager."""
        try:
            application = get_object_or_404(
                Application.objects.select_related('candidate', 'position'),
                pk=self.kwargs['pk'],
                position__created_by=self.request.user
            )
            return application
        except:
            raise PermissionDenied("You can only view applications for positions you created.")
    
    def get(self, request, *args, **kwargs):
        """Handle GET request."""
        try:
            self.object = self.get_object()
            context = self.get_context_data(object=self.object)
            return self.render_to_response(context)
        except PermissionDenied:
            raise
        except Exception as e:
            messages.error(request, "The application you are trying to view could not be found.")
            return redirect('jobposting:manager_applications')
    
    def get_context_data(self, **kwargs):
        """Add application details to context."""
        context = super().get_context_data(**kwargs)
        context['application'] = self.object
        
        # Get other applications by the same candidate for this manager's positions only
        other_applications = Application.objects.filter(
            candidate=self.object.candidate,
            position__created_by=self.request.user
        ).exclude(pk=self.object.pk).select_related('position').order_by('-applied_at')
        
        context['other_applications'] = other_applications
        
        return context


class PositionApplicationsView(ManagerRequiredMixin, ListView):
    """View for managers to see all applications for a specific position."""
    model = Application
    template_name = 'jobposting/position_applications.html'
    context_object_name = 'applications'
    paginate_by = 20
    
    def get_position(self):
        """Get the position, ensuring it belongs to the manager."""
        try:
            return get_object_or_404(
                Position,
                pk=self.kwargs['position_pk'],
                created_by=self.request.user
            )
        except:
            raise PermissionDenied("You can only view applications for positions you created.")
    
    def get_queryset(self):
        """Return applications for the specific position."""
        try:
            self.position = self.get_position()
            return Application.objects.filter(
                position=self.position
            ).select_related('candidate').order_by('-applied_at')
        except PermissionDenied:
            raise
        except Exception as e:
            messages.error(self.request, "The position you are trying to view could not be found.")
            return Application.objects.none()
    
    def get_context_data(self, **kwargs):
        """Add position and statistics to context."""
        context = super().get_context_data(**kwargs)
        if hasattr(self, 'position'):
            context['position'] = self.position
            context['application_count'] = self.get_queryset().count()
        else:
            context['position'] = None
            context['application_count'] = 0
        
        return context
