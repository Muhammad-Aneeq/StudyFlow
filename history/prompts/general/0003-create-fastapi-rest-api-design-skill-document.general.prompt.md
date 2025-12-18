---
id: 0003
title: Create FastAPI REST API Design Skill Document
stage: general
date: 2025-12-15
surface: agent
model: claude-sonnet-4-5
feature: none
branch: 001-studyflow-ai-companion
user: user
command: none
labels: ["documentation", "fastapi", "rest-api", "skill", "best-practices"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/fastapi-rest-api-design.md
tests:
  - none
---

## Prompt

Create a comprehensive skill document for designing and implementing FastAPI REST APIs following industry best practices and conventions.

The skill should cover:

**API Design Principles:**
- RESTful resource naming conventions (plural nouns, hierarchical structure)
- HTTP method usage (GET, POST, PUT, PATCH, DELETE) with proper semantics
- Status code selection (200, 201, 204, 400, 401, 403, 404, 422, 500) and when to use each
- Versioning strategies (URL-based /api/v1/, header-based, or media type versioning)
- Response format consistency (envelope vs. direct response, error response structure)
- Pagination patterns (offset-based, cursor-based) for list endpoints
- Filtering, sorting, and search query parameter conventions
- HATEOAS principles and when to include resource links

**FastAPI Implementation Patterns:**
- Router organization and modular endpoint structure
- Path operation function signatures with proper type hints
- Dependency injection for common dependencies (database sessions, current user, permissions)
- Request validation using Pydantic models with custom validators
- Response models with proper serialization and field exclusion
- Status code specification using status_code parameter
- Tags and documentation using OpenAPI metadata
- Error handling with HTTPException and custom exception handlers
- Background tasks for async operations that don't block responses
- Query parameters, path parameters, and request body best practices

**Authentication & Authorization:**
- Protecting endpoints with authentication dependencies
- Implementing role-based access control (RBAC) at endpoint level
- Using OAuth2PasswordBearer or custom authentication schemes
- Handling authentication errors with proper 401/403 responses
- Rate limiting on sensitive endpoints

**Request/Response Schema Design:**
- Separating request schemas from response schemas
- Create vs. Update schema patterns (all required vs. all optional)
- Nested resource handling (embedded vs. ID references)
- DateTime serialization formats (ISO 8601)
- Handling null values and optional fields
- Pagination response wrappers with metadata (total, page, per_page)

**Error Handling:**
- Consistent error response format across all endpoints
- Validation error responses (422) with field-level details
- Business logic error responses with meaningful error codes
- Generic error handler for unexpected exceptions
- Custom exception classes for domain-specific errors

**Performance Optimization:**
- Async route handlers when performing I/O operations
- Eager loading strategies to prevent N+1 queries
- Response caching headers (ETag, Cache-Control)
- Compression middleware configuration
- Request/response size limits

**Documentation Best Practices:**
- Descriptive endpoint summaries and descriptions
- Example request/response bodies in OpenAPI schema
- Parameter descriptions with constraints and examples
- Response documentation for different status codes
- Grouping endpoints with tags for better organization

**Common Endpoint Patterns:**
- CRUD operations for resources (List, Create, Read, Update, Delete)
- Batch operations (bulk create, bulk update)
- Search and filter endpoints
- Relationship management (adding/removing related resources)
- File upload and download endpoints
- Health check and readiness endpoints

**Security Considerations:**
- Input validation and sanitization
- SQL injection prevention through ORM usage
- CORS configuration for cross-origin requests
- CSRF protection
- Secrets management

**Common Pitfalls to Avoid:**
- Using GET requests for state-changing operations
- Inconsistent response formats across endpoints
- Missing input validation
- Exposing internal implementation details in responses
- Poor error messages that don't help API consumers
- Missing rate limiting on authentication endpoints
- Not using proper HTTP status codes
- Blocking operations in async route handlers

The skill should be structured as a reference guide that developers can consult when designing new API endpoints or reviewing existing ones. Include decision trees for common questions like "Which HTTP method should I use?" or "What status code should I return?"

Target audience: Developers building FastAPI backends who need practical, copy-paste-ready patterns that follow REST conventions and FastAPI best practices.

## Response snapshot

Created comprehensive FastAPI REST API Design & Implementation Guide at `.claude/skills/fastapi-rest-api-design.md`.

**Document Structure:**
1. **API Design Principles** - RESTful naming, HTTP methods, status codes, versioning strategies, response formats, pagination patterns, filtering/sorting, HATEOAS
2. **FastAPI Implementation Patterns** - Router organization, type-hinted signatures, dependency injection, Pydantic validation, response models, OpenAPI documentation, background tasks
3. **Request/Response Schema Design** - Schema separation, create vs update patterns, nested resources, datetime serialization, null handling, pagination wrappers
4. **Authentication & Authorization** - Endpoint protection, RBAC implementation, OAuth2, error handling, rate limiting
5. **Error Handling** - Consistent error formats, validation errors (422), business logic errors, generic handlers, custom exceptions
6. **Performance Optimization** - Async handlers, N+1 query prevention, caching strategies, compression, size limits
7. **Documentation Best Practices** - OpenAPI metadata, examples, parameter descriptions, response documentation, tag grouping
8. **Common Endpoint Patterns** - CRUD operations, batch operations, search/filter, relationship management, file uploads, health checks
9. **Security Considerations** - Input validation, SQL injection prevention, CORS, CSRF, secrets management
10. **Common Pitfalls to Avoid** - Anti-patterns with correct alternatives
11. **Decision Trees** - HTTP method selection, status code selection, pagination strategy, resource embedding
12. **Complete Examples** - 8 fully-implemented examples covering common scenarios

**Key Features:**
- 700+ lines of comprehensive reference material
- Copy-paste-ready code with full imports and type hints
- Real-world examples from StudyFlow domain
- Security best practices integrated throughout
- Performance optimization strategies
- Decision trees for common architectural questions
- Side-by-side ❌ wrong vs ✅ correct examples

**Examples Included:**
1. Simple CRUD endpoint (Task resource)
2. List endpoint with pagination, filtering, sorting
3. Nested resource endpoint (Task comments)
4. Advanced search with multiple filters
5. File upload with validation
6. Protected endpoint requiring authentication
7. Protected endpoint requiring specific roles/permissions
8. Background task endpoint (async processing)

The skill document serves as a complete reference guide for FastAPI REST API development, covering everything from basic principles to advanced patterns, security, and performance optimization.

## Outcome

- ✅ Impact: Created comprehensive 700+ line skill document covering all aspects of FastAPI REST API design and implementation following industry best practices
- 🧪 Tests: No tests needed (documentation artifact)
- 📁 Files: Created `.claude/skills/fastapi-rest-api-design.md`
- 🔁 Next prompts: Could create similar skill documents for other technical domains (database design, frontend patterns, testing strategies)
- 🧠 Reflection: The document successfully provides actionable, copy-paste-ready patterns with real-world examples. The inclusion of decision trees, anti-patterns, and complete working examples makes it highly practical for developers. The structure progresses logically from basic principles to advanced patterns.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A (documentation artifact)
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Could add GraphQL integration patterns, WebSocket endpoint patterns, or streaming response patterns in future iterations
