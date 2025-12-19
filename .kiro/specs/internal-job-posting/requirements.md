# Requirements Document

## Introduction

An internal job posting system that allows managers to post position openings and enables internal employees to apply for these positions. The system manages the complete lifecycle of job postings from creation to closure, facilitating internal mobility within the organization.

## Glossary

- **System**: The internal job posting web application
- **Manager**: An employee with permissions to create and manage job postings
- **Candidate**: An internal employee who can view and apply to job postings
- **Position**: A job opening posted by a manager
- **Application**: A candidate's submission for a specific position
- **Department**: An organizational unit within the company
- **Location**: The physical or remote work location for a position

## Requirements

### Requirement 1: Position Management

**User Story:** As a manager, I want to create and manage job postings, so that I can attract internal candidates for open positions.

#### Acceptance Criteria

1. WHEN a manager creates a position, THE System SHALL require a description, department, and location
2. WHEN a position is created, THE System SHALL set its initial status to "open"
3. WHEN a manager updates a position, THE System SHALL preserve all existing applications
4. WHEN a manager closes a position, THE System SHALL prevent new applications while preserving existing ones
5. THE System SHALL allow managers to view all applications for their positions

### Requirement 2: Candidate Registration and Profile

**User Story:** As an internal employee, I want to register as a candidate with minimal information, so that I can apply for internal positions.

#### Acceptance Criteria

1. WHEN a candidate registers, THE System SHALL require name, email, and current department
2. WHEN a candidate provides an email, THE System SHALL validate it follows standard email format
3. THE System SHALL prevent duplicate registrations using the same email address
4. WHEN a candidate updates their profile, THE System SHALL preserve their application history

### Requirement 3: Position Application Process

**User Story:** As a candidate, I want to apply for multiple positions, so that I can explore different opportunities within the organization.

#### Acceptance Criteria

1. WHEN a candidate applies to an open position, THE System SHALL create an application record
2. WHEN a candidate applies to a closed position, THE System SHALL reject the application
3. THE System SHALL allow candidates to apply to multiple different positions
4. THE System SHALL prevent duplicate applications from the same candidate to the same position
5. WHEN an application is submitted, THE System SHALL associate it with the candidate and position

### Requirement 4: Position Lifecycle Management

**User Story:** As a manager, I want to control the lifecycle of positions, so that I can manage when applications are accepted.

#### Acceptance Criteria

1. WHEN a position is created, THE System SHALL set its status to "open"
2. WHILE a position is open, THE System SHALL accept new applications from candidates
3. WHEN a manager closes a position, THE System SHALL change its status to "closed"
4. WHILE a position is closed, THE System SHALL reject new applications
5. THE System SHALL maintain all application data regardless of position status

### Requirement 5: Position Discovery

**User Story:** As a candidate, I want to browse available positions, so that I can find opportunities that match my interests.

#### Acceptance Criteria

1. THE System SHALL display all open positions to authenticated candidates
2. WHEN displaying positions, THE System SHALL show description, department, and location
3. THE System SHALL hide closed positions from the candidate view
4. WHEN a candidate views a position, THE System SHALL indicate if they have already applied
5. THE System SHALL allow candidates to filter positions by department and location

### Requirement 6: Application Tracking

**User Story:** As a candidate, I want to track my applications, so that I can monitor my application status.

#### Acceptance Criteria

1. THE System SHALL display all applications submitted by a candidate
2. WHEN displaying applications, THE System SHALL show position details and application date
3. THE System SHALL indicate the current status of each position (open/closed)
4. THE System SHALL allow candidates to withdraw applications for open positions
5. WHEN a candidate withdraws an application, THE System SHALL remove it from the system

### Requirement 7: Manager Dashboard

**User Story:** As a manager, I want to view and manage applications for my positions, so that I can evaluate candidates effectively.

#### Acceptance Criteria

1. THE System SHALL display all positions created by a manager
2. WHEN displaying positions, THE System SHALL show the number of applications received
3. THE System SHALL allow managers to view detailed candidate information for applicants
4. THE System SHALL allow managers to filter applications by position
5. THE System SHALL display application dates and candidate department information

### Requirement 8: Authentication and Authorization

**User Story:** As a system administrator, I want to ensure proper access control, so that only authorized users can access appropriate features.

#### Acceptance Criteria

1. THE System SHALL require authentication for all user actions
2. WHEN a user logs in, THE System SHALL determine their role (manager or candidate)
3. THE System SHALL restrict position creation and management to managers only
4. THE System SHALL allow all authenticated users to view open positions
5. THE System SHALL ensure users can only modify their own data