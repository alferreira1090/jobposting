# Docker Setup for Internal Job Posting System

This document describes the containerization setup for the Django-based internal job posting system.

## Files Created

- `Dockerfile` - Container definition for the Django application
- `docker-compose.yml` - Multi-service setup with web app and PostgreSQL database
- `.dockerignore` - Files to exclude from Docker build context
- `requirements.txt` - Updated with containerization dependencies
- `test_container_setup.py` - Validation script for Docker configuration

## Configuration Changes

### Django Settings (`mysite/settings.py`)
- Added support for `DATABASE_URL` environment variable
- Updated static files configuration for containerized deployment
- Added `dj-database-url` for database URL parsing

### Requirements
- Added `dj-database-url==2.1.0` for database URL parsing
- Added `psycopg2-binary==2.9.9` for PostgreSQL support
- Added `gunicorn==21.2.0` for production WSGI server

## Usage

### Development with Docker Compose
```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up --build -d

# Stop services
docker-compose down
```

### Development without Docker
```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start development server
python manage.py runserver 0.0.0.0:8000
```

### Testing the Setup
```bash
# Run validation tests
python test_container_setup.py
```

## Services

### Web Application
- **Port**: 8000
- **Environment**: Development mode with DEBUG=1
- **Database**: SQLite by default, PostgreSQL when using docker-compose

### PostgreSQL Database (Docker Compose only)
- **Port**: 5432
- **Database**: jobposting
- **Username**: postgres
- **Password**: postgres

## Environment Variables

- `DEBUG` - Set to 1 for development mode
- `DJANGO_SETTINGS_MODULE` - Django settings module (default: mysite.settings)
- `DATABASE_URL` - Database connection URL (optional, defaults to SQLite)

## Notes

- The application runs on `http://localhost:8000` when containerized
- Static files are collected automatically during container build
- PostgreSQL data is persisted in a Docker volume
- The setup supports both SQLite (development) and PostgreSQL (production)