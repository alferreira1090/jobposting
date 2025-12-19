# Design Document: Internal Job Posting System

## Overview

The internal job posting system is a Django web application that facilitates internal mobility within an organization. The system allows managers to post job openings and enables employees to discover and apply for positions. Built on top of the existing Bosch template, the application will be containerized using Docker for consistent deployment across environments.

The system follows Django's Model-View-Template (MVT) architecture pattern and leverages Django's built-in authentication system. The application will be designed with a clean separation of concerns, utilizing Django's ORM for database operations and Django's form handling for user input validation.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Browser[Web Browser]
    end
    
    subgraph "Application Layer"
        Django[Django Web Application]
        Templates[Django Templates]
        Views[Django Views]
        Forms[Django Forms]
    end
    
    subgraph "Data Layer"
        Models[Django Models/ORM]
        Database[(SQLite/PostgreSQL)]
    end
    
    subgraph "Infrastructure"
        Docker[Docker Container]
        StaticFiles[Static Files Volume]
    end
    
    Browser --> Django
    Django --> Templates
    Django --> Views
    Views --> Forms
    Views --> Models
    Models --> Database
    Django --> Docker
    Docker --> StaticFiles
```

### Container Architecture

The application will be containerized using Docker with the following structure:

- **Base Image**: Python 3.11-slim for optimal size and security
- **Application Layer**: Django application with all dependencies
- **Static Files**: Served through Django's static file handling in development
- **Database**: SQLite for development, with PostgreSQL support for production
- **Port Mapping**: Container port 8000 mapped to host port 8000

## Components and Interfaces

### Core Models

#### Position Model
```python
class Position(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    department = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    status = models.CharField(max_length=10, choices=[('open', 'Open'), ('closed', 'Closed')])
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_positions')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### Candidate Model
```python
class Candidate(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    current_department = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
```

#### Application Model
```python
class Application(models.Model):
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    position = models.ForeignKey(Position, on_delete=models.CASCADE)
    applied_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('candidate', 'position')
```

### View Components

#### Manager Views
- **PositionListView**: Display all positions created by the manager
- **PositionCreateView**: Form for creating new positions
- **PositionUpdateView**: Form for updating existing positions
- **PositionDetailView**: View position details and applications
- **ApplicationListView**: View all applications for manager's positions

#### Candidate Views
- **CandidateRegistrationView**: Registration form for new candidates
- **PositionBrowseView**: Browse and filter available open positions
- **ApplicationCreateView**: Apply for a position
- **CandidateApplicationListView**: View candidate's own applications
- **ApplicationWithdrawView**: Withdraw an application

### Form Components

#### Position Forms
- **PositionForm**: Create and update positions with validation
- **PositionFilterForm**: Filter positions by department and location

#### Candidate Forms
- **CandidateRegistrationForm**: Register new candidates with email validation
- **ApplicationForm**: Simple form for position applications

### URL Structure

```
/positions/
├── browse/                 # Browse open positions (candidates)
├── create/                 # Create new position (managers)
├── <id>/                  # Position detail view
├── <id>/edit/             # Edit position (managers)
├── <id>/apply/            # Apply for position (candidates)
└── <id>/applications/     # View applications (managers)

/applications/
├── my/                    # Candidate's applications
└── <id>/withdraw/         # Withdraw application

/candidates/
├── register/              # Candidate registration
└── profile/               # View/edit candidate profile

/dashboard/
├── manager/               # Manager dashboard
└── candidate/             # Candidate dashboard
```

## Data Models

### Database Schema

```mermaid
erDiagram
    User ||--o{ Position : creates
    User ||--|| Candidate : extends
    Candidate ||--o{ Application : submits
    Position ||--o{ Application : receives
    
    User {
        int id PK
        string username
        string email
        string first_name
        string last_name
        boolean is_staff
        datetime date_joined
    }
    
    Position {
        int id PK
        string title
        text description
        string department
        string location
        string status
        int created_by FK
        datetime created_at
        datetime updated_at
    }
    
    Candidate {
        int id PK
        int user_id FK
        string name
        string email
        string current_department
        datetime created_at
    }
    
    Application {
        int id PK
        int candidate_id FK
        int position_id FK
        datetime applied_at
    }
```

### Model Relationships

- **User to Position**: One-to-Many (User can create multiple positions)
- **User to Candidate**: One-to-One (Each user can have one candidate profile)
- **Candidate to Application**: One-to-Many (Candidate can have multiple applications)
- **Position to Application**: One-to-Many (Position can receive multiple applications)
- **Candidate to Position**: Many-to-Many through Application (Candidates can apply to multiple positions)

## Containerization Strategy

### Dockerfile Structure

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput

# Expose port
EXPOSE 8000

# Run application
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

### Docker Compose Configuration

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - .:/app
      - static_volume:/app/staticfiles
    environment:
      - DEBUG=1
      - DJANGO_SETTINGS_MODULE=mysite.settings
    depends_on:
      - db

  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    environment:
      - POSTGRES_DB=jobposting
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres

volumes:
  postgres_data:
  static_volume:
```

## Authentication and Authorization

### User Roles

The system will use Django's built-in User model with custom role determination:

- **Manager**: Users with `is_staff=True` can create and manage positions
- **Candidate**: Regular users who can apply for positions
- **Superuser**: Full administrative access

### Permission System

- **Position Management**: Only managers can create, update, and close positions
- **Application Management**: Candidates can only manage their own applications
- **Data Access**: Users can only access their own data and relevant public information

### Authentication Flow

1. Users authenticate using Django's built-in authentication system
2. Role determination based on `is_staff` flag
3. View-level permissions using Django's `@login_required` and custom decorators
4. Template-level role-based content rendering

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Position Creation Validation
*For any* position creation attempt, the system should require description, department, and location fields, and reject creation if any are missing.
**Validates: Requirements 1.1**

### Property 2: Default Position Status
*For any* newly created position, the system should automatically set its status to "open".
**Validates: Requirements 1.2, 4.1**

### Property 3: Data Preservation During Updates
*For any* position or candidate profile update, the system should preserve all existing application records and their relationships.
**Validates: Requirements 1.3, 2.4, 4.5**

### Property 4: Closed Position Application Rejection
*For any* application attempt to a closed position, the system should reject the application and maintain the position's existing application count.
**Validates: Requirements 3.2, 4.4**

### Property 5: Manager Position Access Control
*For any* manager, the system should allow access only to positions they created and applications for those positions.
**Validates: Requirements 1.5, 7.1, 7.3**

### Property 6: Candidate Registration Validation
*For any* candidate registration attempt, the system should require name, email, and current department, and validate email format.
**Validates: Requirements 2.1, 2.2**

### Property 7: Email Uniqueness Constraint
*For any* registration attempt with an existing email address, the system should reject the registration.
**Validates: Requirements 2.3**

### Property 8: Successful Application Creation
*For any* candidate applying to an open position, the system should create an application record linking the candidate and position.
**Validates: Requirements 3.1, 3.5**

### Property 9: Multiple Applications Support
*For any* candidate, the system should allow applications to multiple different positions while preventing duplicate applications to the same position.
**Validates: Requirements 3.3, 3.4**

### Property 10: Position Status Transitions
*For any* position, changing status from open to closed should prevent new applications while maintaining existing ones.
**Validates: Requirements 1.4, 4.3**

### Property 11: Open Position Visibility
*For any* authenticated candidate, the system should display all open positions while hiding closed positions.
**Validates: Requirements 5.1, 5.3**

### Property 12: Position Information Display
*For any* position display, the system should include description, department, location, and application status for the viewing candidate.
**Validates: Requirements 5.2, 5.4**

### Property 13: Position Filtering
*For any* filter criteria (department or location), the system should return only positions matching those criteria.
**Validates: Requirements 5.5, 7.4**

### Property 14: Application Management
*For any* candidate's applications, the system should display position details, application dates, and allow withdrawal for open positions only.
**Validates: Requirements 6.1, 6.2, 6.4, 6.5**

### Property 15: Manager Dashboard Data
*For any* manager's positions, the system should display accurate application counts and candidate information.
**Validates: Requirements 7.2, 7.5**

### Property 16: Authentication Requirements
*For any* system endpoint, access should require valid authentication.
**Validates: Requirements 8.1**

### Property 17: Role-Based Authorization
*For any* user, the system should determine their role correctly and restrict access to appropriate functions based on that role.
**Validates: Requirements 8.2, 8.3, 8.4, 8.5**

## Error Handling

### Input Validation Errors
- **Invalid Email Format**: Return clear error message for malformed email addresses
- **Missing Required Fields**: Highlight missing fields in forms with specific error messages
- **Duplicate Applications**: Prevent duplicate applications with user-friendly error message
- **Duplicate Email Registration**: Clear error message when email already exists

### Authorization Errors
- **Unauthorized Access**: Redirect to login page for unauthenticated users
- **Insufficient Permissions**: Return 403 Forbidden for unauthorized actions
- **Cross-User Data Access**: Prevent access to other users' data with appropriate error handling

### Business Logic Errors
- **Closed Position Applications**: Clear error message when attempting to apply to closed positions
- **Invalid Status Transitions**: Prevent invalid position status changes
- **Application Withdrawal**: Clear error when attempting to withdraw from closed positions

### System Errors
- **Database Connection Issues**: Graceful degradation with user-friendly error pages
- **File Upload Errors**: Clear error messages for any file-related operations
- **Session Timeout**: Automatic redirect to login with session expiry message

## Testing Strategy

### Dual Testing Approach

The system will employ both unit testing and property-based testing to ensure comprehensive coverage:

**Unit Tests**: Verify specific examples, edge cases, and error conditions including:
- Form validation with specific invalid inputs
- Authentication and authorization edge cases
- Database constraint violations
- Template rendering with specific data sets

**Property Tests**: Verify universal properties across all inputs including:
- All correctness properties defined above
- Data integrity across operations
- Access control consistency
- Business rule enforcement

### Property-Based Testing Configuration

**Testing Framework**: Django's built-in testing framework with Hypothesis for property-based testing
**Test Configuration**: Minimum 100 iterations per property test
**Test Tagging**: Each property test tagged with format: **Feature: internal-job-posting, Property {number}: {property_text}**

### Test Coverage Requirements

- **Model Tests**: All model methods, constraints, and relationships
- **View Tests**: All view logic, permissions, and response handling  
- **Form Tests**: All form validation and error handling
- **Integration Tests**: End-to-end user workflows
- **Property Tests**: All 17 correctness properties implemented as automated tests

### Test Data Management

- **Fixtures**: Minimal test data for consistent testing
- **Factories**: Dynamic test data generation using factory_boy
- **Property Generators**: Smart generators for property-based tests that create valid test scenarios
- **Database Isolation**: Each test runs in isolated database transaction