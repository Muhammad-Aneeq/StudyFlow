# StudyFlow Backend API

FastAPI-based backend for the StudyFlow student productivity platform with AI-powered task management, intelligent scheduling, and priority recommendations.

## Technology Stack

- **Framework**: FastAPI 0.115+
- **ORM**: SQLModel 0.0.22
- **Database**: PostgreSQL 16+ (via asyncpg)
- **Migrations**: Alembic 1.13+
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt (passlib)
- **Python**: 3.13+

## Features

- ✅ User authentication with JWT tokens (access + refresh)
- ✅ Task management with CRUD operations, filtering, sorting, pagination
- ✅ Course management with color coding
- ✅ AI Strategist - intelligent priority recommendations
- ✅ AI Timekeeper - optimized study schedule generation
- ✅ Activity Stream - full transparency into platform events
- ✅ Row-level security (users only access their own data)
- ✅ Comprehensive API documentation (OpenAPI/Swagger)

## Quick Start

### Prerequisites

- Python 3.13+
- PostgreSQL 16+
- pip or uv (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd StudyFlow/backend
   ```

2. **Set up virtual environment (if not using uv)**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   # Using uv (recommended)
   uv pip install -e ".[dev]"

   # Or using pip
   pip install -e ".[dev]"
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

### Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/studyflow

# JWT Secret (generate with: openssl rand -hex 32)
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost:3001"]

# Environment
ENVIRONMENT=development
```

### Database Setup

1. **Create PostgreSQL database**
   ```bash
   createdb studyflow
   ```

2. **Run migrations**
   ```bash
   alembic upgrade head
   ```

3. **Verify database**
   ```bash
   psql studyflow -c "\dt"
   # Should show: users, tasks, courses, ai_insights_strategist, ai_insights_timekeeper, activity_stream_entries
   ```

### Running the Server

**Development mode** (with auto-reload):
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Production mode**:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Server will be available at: **http://localhost:8000**

### API Documentation

Once the server is running, access interactive API docs:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - Create new user account
- `POST /login` - Login and receive JWT tokens
- `POST /logout` - Logout and invalidate tokens
- `POST /refresh` - Refresh access token using refresh token

### Users (`/api/v1/users`)
- `GET /me` - Get current authenticated user profile

### Tasks (`/api/v1/tasks`)
- `GET /` - List tasks (with filtering, sorting, pagination)
- `POST /` - Create new task
- `GET /{id}` - Get single task
- `PATCH /{id}` - Update task
- `DELETE /{id}` - Delete task
- `POST /{id}/complete` - Mark task as complete

### Courses (`/api/v1/courses`)
- `GET /` - List all user courses
- `POST /` - Create new course
- `GET /{id}` - Get single course
- `PATCH /{id}` - Update course
- `DELETE /{id}` - Delete course
- `GET /{id}/tasks` - Get all tasks for a course

### AI Agents (`/api/v1/ai`)
- `GET /strategist/insights` - Get latest priority recommendations
- `POST /strategist/analyze` - Trigger priority analysis
- `GET /timekeeper/insights` - Get latest study schedule
- `POST /timekeeper/schedule` - Generate new schedule

### Activity Stream (`/api/v1/activity`)
- `GET /` - Get recent activity (with filtering, pagination)

### Health Check
- `GET /health` - Database connection health check

## Development

### Running Tests

```bash
# Run all tests with coverage
pytest

# Run specific test file
pytest tests/unit/test_strategist_service.py

# Run with verbose output
pytest -v

# Run integration tests only
pytest tests/integration/

# Generate HTML coverage report
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

### Code Quality

```bash
# Format code
black app/ tests/

# Lint code
ruff check app/ tests/

# Type checking (if using mypy)
mypy app/
```

### Database Migrations

```bash
# Create new migration (auto-generated)
alembic revision --autogenerate -m "Description of changes"

# Create empty migration (manual)
alembic revision -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history

# Check current version
alembic current
```

## Security

- **JWT Authentication**: All protected endpoints require valid JWT access token
- **Password Hashing**: bcrypt with automatic salt generation
- **Row-Level Security**: Users can only access their own data
- **CORS**: Configured for allowed frontend origins only
- **Input Validation**: Pydantic schemas validate all request data
- **SQL Injection Protection**: SQLModel/SQLAlchemy ORM prevents SQL injection

## Troubleshooting

### Common Issues

**Database connection fails**:
- Verify PostgreSQL is running: `pg_isready`
- Check DATABASE_URL in .env
- Ensure database exists: `psql -l`

**Import errors**:
- Ensure you're in the backend/ directory
- Verify virtual environment is activated
- Reinstall dependencies: `pip install -e ".[dev]"`

**Migration errors**:
- Check alembic.ini has correct sqlalchemy.url
- Verify database schema: `psql studyflow -c "\dt"`
- Try downgrade and re-upgrade: `alembic downgrade base && alembic upgrade head`

**JWT token errors**:
- Verify SECRET_KEY is set in .env
- Check token expiration settings
- Ensure clock synchronization (JWT uses timestamps)

## Project Structure

See `docs/ARCHITECTURE.md` for detailed architecture documentation.

## License

[Your License Here]
