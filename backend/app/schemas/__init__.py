"""
Base Pydantic response schemas for API responses.

Provides standardized response formats for success and error cases.
"""

from typing import Any, Optional

from pydantic import BaseModel, Field


class SuccessResponse(BaseModel):
    """
    Standard success response schema.

    Used for successful API operations that return data or confirmation messages.
    """

    message: str = Field(..., description="Success message describing the operation")
    data: Optional[Any] = Field(None, description="Optional response data payload")

    model_config = {"json_schema_extra": {"examples": [{"message": "Operation successful", "data": {"id": "123", "status": "completed"}}]}}


class ErrorResponse(BaseModel):
    """
    Standard error response schema.

    Used for error responses with optional detailed error information.
    """

    detail: str = Field(..., description="Error message describing what went wrong")
    error_code: Optional[str] = Field(None, description="Optional machine-readable error code")
    errors: Optional[list[dict[str, Any]]] = Field(
        None, description="Optional list of detailed validation errors"
    )

    model_config = {"json_schema_extra": {"examples": [{"detail": "Resource not found", "error_code": "NOT_FOUND"}]}}


class MessageResponse(BaseModel):
    """
    Simple message-only response schema.

    Used for operations that only need to return a status message.
    """

    message: str = Field(..., description="Response message")

    model_config = {"json_schema_extra": {"examples": [{"message": "Operation completed successfully"}]}}


# Import AI Insight schemas
from app.schemas.ai_insight import (
    PriorityFactors,
    PriorityRecommendation,
    StrategistAnalyzeRequest,
    StrategistInsightResponse,
    StrategistInsightCreate,
)


__all__ = [
    "SuccessResponse",
    "ErrorResponse",
    "MessageResponse",
    "PriorityFactors",
    "PriorityRecommendation",
    "StrategistAnalyzeRequest",
    "StrategistInsightResponse",
    "StrategistInsightCreate",
]
