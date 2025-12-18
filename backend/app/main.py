"""
FastAPI application entry point for StudyFlow backend.

Configures CORS, middleware, exception handlers, and API routers.
"""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.schemas import ErrorResponse, MessageResponse

# Create FastAPI application instance
app = FastAPI(
    title="StudyFlow API",
    description="Backend API for StudyFlow - AI-powered task management for students",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # Frontend origins (localhost:3000 in dev)
    allow_credentials=True,  # Allow cookies for HTTP-only JWT tokens
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],  # Allow all headers including Authorization
    expose_headers=["*"],  # Expose all response headers to frontend
)


# Global Exception Handlers


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handle Pydantic validation errors (422 Unprocessable Entity).

    Returns structured error response with validation error details.

    Args:
        request: FastAPI request object
        exc: Validation error exception

    Returns:
        JSONResponse with 422 status and validation error details
    """
    errors = []
    for error in exc.errors():
        errors.append(
            {
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            }
        )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error in request data",
            "error_code": "VALIDATION_ERROR",
            "errors": errors,
        },
    )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handle 404 Not Found errors.

    Returns generic error message to prevent information leakage.

    Args:
        request: FastAPI request object
        exc: Exception that triggered 404

    Returns:
        JSONResponse with 404 status
    """
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "Resource not found", "error_code": "NOT_FOUND"},
    )


@app.exception_handler(403)
async def forbidden_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handle 403 Forbidden errors.

    Returns error message for unauthorized access attempts.

    Args:
        request: FastAPI request object
        exc: Exception that triggered 403

    Returns:
        JSONResponse with 403 status
    """
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={
            "detail": "Access forbidden. You do not have permission to access this resource.",
            "error_code": "FORBIDDEN",
        },
    )


@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handle 500 Internal Server Error.

    Logs error details and returns generic error message to prevent information leakage.

    Args:
        request: FastAPI request object
        exc: Exception that triggered 500

    Returns:
        JSONResponse with 500 status
    """
    # TODO: Add proper logging here
    # logger.error(f"Internal server error: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error. Please try again later.",
            "error_code": "INTERNAL_ERROR",
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Catch-all exception handler for unhandled exceptions.

    Prevents server crashes and returns generic error message.

    Args:
        request: FastAPI request object
        exc: Unhandled exception

    Returns:
        JSONResponse with 500 status
    """
    # TODO: Add proper logging here
    # logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected error occurred. Please try again later.",
            "error_code": "UNEXPECTED_ERROR",
        },
    )


# Health Check Endpoint


@app.get(
    "/health",
    response_model=MessageResponse,
    tags=["Health"],
    summary="Health check endpoint",
    description="Returns API health status. Used for monitoring and load balancer checks.",
)
async def health_check() -> MessageResponse:
    """
    Health check endpoint.

    Returns:
        MessageResponse indicating API is healthy
    """
    return MessageResponse(message="OK")


# API v1 Router Registration
from app.routers import auth, users, tasks, courses, ai_agents, activity

# Authentication & Users
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["Users"])

# Core Features
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["Tasks"])
app.include_router(courses.router, prefix="/api/v1/courses", tags=["Courses"])

# AI Agents
app.include_router(ai_agents.router, prefix="/api/v1/ai", tags=["AI Agents"])

# Activity Stream
app.include_router(activity.router, prefix="/api/v1/activity", tags=["Activity Stream"])


# Application Lifecycle Events


@app.on_event("startup")
async def startup_event():
    """
    Application startup event handler.

    Initialize resources, connections, and services.
    """
    # TODO: Add startup logic here
    # - Initialize database connection pool
    # - Load ML models for AI agents
    # - Start background tasks
    pass


@app.on_event("shutdown")
async def shutdown_event():
    """
    Application shutdown event handler.

    Cleanup resources and connections gracefully.
    """
    # TODO: Add shutdown logic here
    # - Close database connections
    # - Stop background tasks
    # - Flush logs
    pass


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,  # Auto-reload in development
        log_level=settings.LOG_LEVEL.lower(),
    )
