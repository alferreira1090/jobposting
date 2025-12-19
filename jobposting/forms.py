from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Candidate, Position, Application


class CandidateRegistrationForm(forms.ModelForm):
    """Form for candidate registration with email validation and uniqueness checking."""
    
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )
    
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm Password'
        })
    )
    
    class Meta:
        model = Candidate
        fields = ['name', 'email', 'current_department']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Full Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email Address'
            }),
            'current_department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Current Department'
            }),
        }
    
    def clean_username(self):
        """Validate username uniqueness."""
        username = self.cleaned_data.get('username')
        if not username:
            raise ValidationError('Username is required.')
        
        username = username.strip()
        if len(username) < 3:
            raise ValidationError('Username must be at least 3 characters long.')
        
        if User.objects.filter(username=username).exists():
            raise ValidationError('This username is already taken. Please choose a different username.')
        return username
    
    def clean_email(self):
        """Validate email format and uniqueness."""
        email = self.cleaned_data.get('email')
        if not email:
            raise ValidationError('Email address is required.')
        
        email = email.strip().lower()
        
        # Check for duplicate email in Candidate model
        if Candidate.objects.filter(email=email).exists():
            raise ValidationError('An account with this email address already exists. Please use a different email or contact support if this is your email.')
        
        # Also check User model to prevent conflicts
        if User.objects.filter(email=email).exists():
            raise ValidationError('An account with this email address already exists. Please use a different email or contact support if this is your email.')
        
        return email
    
    def clean_password(self):
        """Validate password strength."""
        password = self.cleaned_data.get('password')
        if not password:
            raise ValidationError('Password is required.')
        
        if len(password) < 8:
            raise ValidationError('Password must be at least 8 characters long.')
        
        return password
    
    def clean(self):
        """Validate password confirmation and overall form consistency."""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        name = cleaned_data.get('name')
        current_department = cleaned_data.get('current_department')
        
        # Validate password confirmation
        if password and password_confirm:
            if password != password_confirm:
                raise ValidationError({
                    'password_confirm': 'Passwords do not match. Please ensure both password fields are identical.'
                })
        
        # Validate required fields with better error messages
        if name:
            name = name.strip()
            if len(name) < 2:
                raise ValidationError({
                    'name': 'Please enter your full name (at least 2 characters).'
                })
            cleaned_data['name'] = name
        
        if current_department:
            current_department = current_department.strip()
            if len(current_department) < 2:
                raise ValidationError({
                    'current_department': 'Please enter a valid department name (at least 2 characters).'
                })
            cleaned_data['current_department'] = current_department
        
        return cleaned_data
    
    def save(self, commit=True):
        """Create User and Candidate instances."""
        if commit:
            # Create User instance
            user = User.objects.create_user(
                username=self.cleaned_data['username'],
                email=self.cleaned_data['email'],
                password=self.cleaned_data['password']
            )
            
            # Create Candidate instance
            candidate = super().save(commit=False)
            candidate.user = user
            candidate.save()
            
            return candidate
        else:
            return super().save(commit=False)


class PositionForm(forms.ModelForm):
    """Form for creating and updating positions with validation."""
    
    class Meta:
        model = Position
        fields = ['title', 'description', 'department', 'location']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Position Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Position Description',
                'rows': 5
            }),
            'department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Department'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Location'
            }),
        }
    
    def clean_title(self):
        """Validate title is not empty after stripping whitespace."""
        title = self.cleaned_data.get('title', '').strip()
        if not title:
            raise ValidationError('Position title is required. Please provide a clear, descriptive title for this position.')
        
        if len(title) < 3:
            raise ValidationError('Position title must be at least 3 characters long.')
        
        if len(title) > 200:
            raise ValidationError('Position title cannot exceed 200 characters.')
        
        return title
    
    def clean_description(self):
        """Validate description is not empty after stripping whitespace."""
        description = self.cleaned_data.get('description', '').strip()
        if not description:
            raise ValidationError('Position description is required. Please provide detailed information about the role, responsibilities, and requirements.')
        
        if len(description) < 20:
            raise ValidationError('Position description must be at least 20 characters long to provide meaningful information.')
        
        return description
    
    def clean_department(self):
        """Validate department is not empty after stripping whitespace."""
        department = self.cleaned_data.get('department', '').strip()
        if not department:
            raise ValidationError('Department is required. Please specify which department this position belongs to.')
        
        if len(department) < 2:
            raise ValidationError('Department name must be at least 2 characters long.')
        
        if len(department) > 100:
            raise ValidationError('Department name cannot exceed 100 characters.')
        
        return department
    
    def clean_location(self):
        """Validate location is not empty after stripping whitespace."""
        location = self.cleaned_data.get('location', '').strip()
        if not location:
            raise ValidationError('Location is required. Please specify where this position is based (e.g., "Remote", "New York Office", "Hybrid").')
        
        if len(location) < 2:
            raise ValidationError('Location must be at least 2 characters long.')
        
        if len(location) > 100:
            raise ValidationError('Location cannot exceed 100 characters.')
        
        return location


class PositionFilterForm(forms.Form):
    """Form for filtering positions by department and location."""
    
    department = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Filter by department'
        })
    )
    
    location = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Filter by location'
        })
    )
    
    def __init__(self, *args, **kwargs):
        """Initialize form with dynamic choices from existing positions."""
        super().__init__(*args, **kwargs)
        
        # Get unique departments and locations from open positions
        from .models import Position
        departments = Position.objects.filter(status='open').values_list('department', flat=True).distinct().order_by('department')
        locations = Position.objects.filter(status='open').values_list('location', flat=True).distinct().order_by('location')
        
        # Add empty choice for "All"
        department_choices = [('', 'All Departments')] + [(dept, dept) for dept in departments if dept]
        location_choices = [('', 'All Locations')] + [(loc, loc) for loc in locations if loc]
        
        # Update widgets to use select dropdowns
        self.fields['department'].widget = forms.Select(
            choices=department_choices,
            attrs={'class': 'form-control'}
        )
        self.fields['location'].widget = forms.Select(
            choices=location_choices,
            attrs={'class': 'form-control'}
        )


class ApplicationForm(forms.ModelForm):
    """Form for candidates to apply for positions."""
    
    class Meta:
        model = Application
        fields = []  # No additional fields needed - candidate and position are set in the view
    
    def __init__(self, *args, **kwargs):
        self.candidate = kwargs.pop('candidate', None)
        self.position = kwargs.pop('position', None)
        super().__init__(*args, **kwargs)
    
    def clean(self):
        """Validate application constraints."""
        cleaned_data = super().clean()
        
        if not self.candidate:
            raise ValidationError('Unable to identify your candidate profile. Please ensure you are logged in with a valid candidate account.')
        
        if not self.position:
            raise ValidationError('The position you are trying to apply for could not be found. Please try again or contact support.')
        
        # Check if position is open
        if self.position.status != 'open':
            if self.position.status == 'closed':
                raise ValidationError(f'Sorry, the position "{self.position.title}" is no longer accepting applications. The position has been closed.')
            else:
                raise ValidationError(f'Applications cannot be submitted for this position at this time. Position status: {self.position.get_status_display()}.')
        
        # Check for duplicate application
        if Application.objects.filter(candidate=self.candidate, position=self.position).exists():
            raise ValidationError(f'You have already submitted an application for "{self.position.title}". You can view your applications in your dashboard.')
        
        return cleaned_data
    
    def save(self, commit=True):
        """Create application with candidate and position."""
        application = super().save(commit=False)
        application.candidate = self.candidate
        application.position = self.position
        
        if commit:
            application.save()
        
        return application