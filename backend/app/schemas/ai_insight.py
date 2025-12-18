"""
Pydantic schemas for AI Insight requests and responses.

Defines request/response models for The Strategist AI agent endpoints.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class PriorityFactors(BaseModel):
    """
    Individual factor scores contributing to priority calculation.

    Represents the breakdown of how priority score was calculated.
    """

    urgency: float = Field(
        ge=0.0,
        le=1.0,
        description="Urgency score based on days until due date (0.0-1.0)"
    )
    importance: float = Field(
        ge=0.0,
        le=1.0,
        description="Importance score based on user-defined importance (0.0-1.0)"
    )
    difficulty: float = Field(
        ge=0.0,
        le=1.0,
        description="Difficulty score based on estimated time (0.0-1.0)"
    )
    workload: float = Field(
        ge=0.0,
        le=1.0,
        description="Workload distribution score for course balance (0.0-1.0)"
    )

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "urgency": 0.9,
                "importance": 1.0,
                "difficulty": 0.8,
                "workload": 1.0
            }
        }


class PriorityRecommendation(BaseModel):
    """
    Single task priority recommendation from The Strategist.

    Contains task details, current vs recommended priority, total score,
    and factor breakdown explaining the recommendation.
    """

    task_id: UUID = Field(description="Task UUID")
    task_title: str = Field(max_length=200, description="Task title")
    current_priority: str = Field(
        description="Current task priority (LOW/MEDIUM/HIGH)"
    )
    recommended_priority: str = Field(
        description="AI-recommended priority (LOW/MEDIUM/HIGH)"
    )
    score: float = Field(
        ge=0.0,
        le=1.0,
        description="Total priority score (0.0-1.0)"
    )
    factors: PriorityFactors = Field(
        description="Breakdown of factors contributing to score"
    )

    @field_validator("current_priority", "recommended_priority")
    @classmethod
    def validate_priority_enum(cls, v: str) -> str:
        """Validate priority is a valid enum value."""
        valid_priorities = ["LOW", "MEDIUM", "HIGH"]
        if v not in valid_priorities:
            raise ValueError(f"Priority must be one of: {', '.join(valid_priorities)}")
        return v

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "task_id": "123e4567-e89b-12d3-a456-426614174001",
                "task_title": "Complete assignment 3",
                "current_priority": "MEDIUM",
                "recommended_priority": "HIGH",
                "score": 0.87,
                "factors": {
                    "urgency": 0.9,
                    "importance": 1.0,
                    "difficulty": 0.8,
                    "workload": 1.0
                }
            }
        }


class StrategistAnalyzeRequest(BaseModel):
    """
    Request schema for triggering Strategist analysis.

    Allows optional force_refresh to bypass cached insights.
    """

    force_refresh: bool = Field(
        default=False,
        description="Force new analysis even if valid cached insight exists"
    )

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "force_refresh": False
            }
        }


class StrategistInsightResponse(BaseModel):
    """
    Response schema for Strategist AI insights.

    Contains priority recommendations, reasoning, confidence score,
    and metadata about when insight was created and when it expires.
    """

    id: UUID = Field(description="Insight UUID")
    recommendations: list[PriorityRecommendation] = Field(
        description="Ordered list of task priority recommendations"
    )
    reasoning: str = Field(
        min_length=1,
        description="Text explanation of prioritization logic"
    )
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        default=1.0,
        description="Confidence in recommendations (0.0-1.0, currently always 1.0)"
    )
    created_at: datetime = Field(
        description="When insight was generated (UTC)"
    )
    expires_at: datetime = Field(
        description="When insight expires (UTC, 24 hours after creation)"
    )

    class Config:
        """Pydantic configuration."""
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "recommendations": [
                    {
                        "task_id": "123e4567-e89b-12d3-a456-426614174001",
                        "task_title": "Complete assignment 3",
                        "current_priority": "MEDIUM",
                        "recommended_priority": "HIGH",
                        "score": 0.87,
                        "factors": {
                            "urgency": 0.9,
                            "importance": 1.0,
                            "difficulty": 0.8,
                            "workload": 1.0
                        }
                    }
                ],
                "reasoning": "Focus on 'Complete assignment 3' first due to its imminent deadline (due in 2 days) and high importance rating. This task requires significant effort (4 hours estimated) and is in your most loaded course.",
                "confidence_score": 1.0,
                "created_at": "2025-12-16T10:00:00Z",
                "expires_at": "2025-12-17T10:00:00Z"
            }
        }


class StrategistInsightCreate(BaseModel):
    """
    Internal schema for creating Strategist insights in database.

    Used by service layer when storing insights.
    """

    user_id: UUID
    recommended_priority: dict
    reasoning: str
    affected_task_ids: list[UUID]

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "recommended_priority": {
                    "recommendations": [
                        {
                            "task_id": "123e4567-e89b-12d3-a456-426614174001",
                            "task_title": "Complete assignment 3",
                            "current_priority": "MEDIUM",
                            "recommended_priority": "HIGH",
                            "score": 0.87,
                            "factors": {
                                "urgency": 0.9,
                                "importance": 1.0,
                                "difficulty": 0.8,
                                "workload": 1.0
                            }
                        }
                    ]
                },
                "reasoning": "Focus on 'Complete assignment 3' first.",
                "affected_task_ids": ["123e4567-e89b-12d3-a456-426614174001"]
            }
        }


# ============================================================================
# Timekeeper Schemas
# ============================================================================


class ScheduleBlock(BaseModel):
    """
    Single schedule block (study session or break).

    Represents a time block in The Timekeeper's generated schedule,
    including task details, timing, duration, and reasoning.
    """

    task_id: Optional[UUID] = Field(
        default=None,
        description="Task UUID (None for breaks)"
    )
    task_title: str = Field(
        max_length=200,
        description="Task title or 'Break' for break blocks"
    )
    start_time: datetime = Field(
        description="Block start time (UTC)"
    )
    end_time: datetime = Field(
        description="Block end time (UTC)"
    )
    duration_minutes: int = Field(
        ge=1,
        description="Block duration in minutes"
    )
    block_type: str = Field(
        description="Block type: 'study' or 'break'"
    )
    reasoning: str = Field(
        min_length=1,
        description="Explanation for why block was scheduled at this time"
    )

    @field_validator("block_type")
    @classmethod
    def validate_block_type(cls, v: str) -> str:
        """Validate block_type is either 'study' or 'break'."""
        valid_types = ["study", "break"]
        if v not in valid_types:
            raise ValueError(f"Block type must be one of: {', '.join(valid_types)}")
        return v

    @field_validator("end_time")
    @classmethod
    def validate_end_after_start(cls, v: datetime, info) -> datetime:
        """Validate end_time is after start_time."""
        if 'start_time' in info.data and v <= info.data['start_time']:
            raise ValueError("end_time must be after start_time")
        return v

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "task_id": "123e4567-e89b-12d3-a456-426614174001",
                "task_title": "Complete Physics Assignment",
                "start_time": "2025-12-17T09:00:00Z",
                "end_time": "2025-12-17T11:00:00Z",
                "duration_minutes": 120,
                "block_type": "study",
                "reasoning": "Scheduled early to tackle most urgent task when focus is highest"
            }
        }


class TimekeeperGenerateRequest(BaseModel):
    """
    Request schema for generating study schedule.

    Allows customization of schedule parameters.
    All fields are optional with sensible defaults.
    """

    start_date: Optional[datetime] = Field(
        default=None,
        description="Schedule start date (defaults to now, UTC)"
    )
    end_date: Optional[datetime] = Field(
        default=None,
        description="Schedule end date (defaults to now + 7 days, UTC)"
    )
    working_hours_start: Optional[int] = Field(
        default=9,
        ge=0,
        le=23,
        description="Daily working hours start (0-23, defaults to 9am)"
    )
    working_hours_end: Optional[int] = Field(
        default=21,
        ge=1,
        le=24,
        description="Daily working hours end (1-24, defaults to 9pm)"
    )
    max_daily_hours: Optional[int] = Field(
        default=8,
        ge=1,
        le=16,
        description="Maximum study hours per day (1-16, defaults to 8)"
    )
    force_refresh: bool = Field(
        default=False,
        description="Force new schedule even if valid cached schedule exists"
    )

    @field_validator("working_hours_end")
    @classmethod
    def validate_working_hours_range(cls, v: int, info) -> int:
        """Validate working hours end is after start."""
        if 'working_hours_start' in info.data and v <= info.data['working_hours_start']:
            raise ValueError("working_hours_end must be greater than working_hours_start")
        return v

    @field_validator("end_date")
    @classmethod
    def validate_end_date_after_start(cls, v: Optional[datetime], info) -> Optional[datetime]:
        """Validate end_date is after start_date."""
        if v is not None and 'start_date' in info.data and info.data['start_date'] is not None:
            if v <= info.data['start_date']:
                raise ValueError("end_date must be after start_date")
        return v

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "start_date": "2025-12-17T00:00:00Z",
                "end_date": "2025-12-24T23:59:59Z",
                "working_hours_start": 9,
                "working_hours_end": 21,
                "max_daily_hours": 8,
                "force_refresh": False
            }
        }


class TimekeeperInsightResponse(BaseModel):
    """
    Response schema for Timekeeper AI insights.

    Contains generated schedule blocks, reasoning, statistics,
    and metadata about when schedule was created and when it expires.
    """

    id: UUID = Field(description="Insight UUID")
    schedule_blocks: list[ScheduleBlock] = Field(
        description="Ordered list of schedule blocks (study sessions and breaks)"
    )
    reasoning: str = Field(
        min_length=1,
        description="Text explanation of scheduling strategy and recommendations"
    )
    created_at: datetime = Field(
        description="When schedule was generated (UTC)"
    )
    expires_at: datetime = Field(
        description="When schedule expires (UTC, 24 hours after creation)"
    )
    total_study_hours: float = Field(
        ge=0.0,
        description="Total study time in hours (excludes breaks)"
    )
    total_tasks_scheduled: int = Field(
        ge=0,
        description="Number of unique tasks scheduled"
    )

    class Config:
        """Pydantic configuration."""
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "schedule_blocks": [
                    {
                        "task_id": "123e4567-e89b-12d3-a456-426614174001",
                        "task_title": "Complete Physics Assignment",
                        "start_time": "2025-12-17T09:00:00Z",
                        "end_time": "2025-12-17T11:00:00Z",
                        "duration_minutes": 120,
                        "block_type": "study",
                        "reasoning": "Scheduled early to tackle most urgent task when focus is highest"
                    },
                    {
                        "task_id": None,
                        "task_title": "Break",
                        "start_time": "2025-12-17T11:00:00Z",
                        "end_time": "2025-12-17T11:15:00Z",
                        "duration_minutes": 15,
                        "block_type": "break",
                        "reasoning": "15-minute break for mental recovery"
                    }
                ],
                "reasoning": "Generated a 5-day study schedule for 8 tasks. Your most urgent task 'Physics Assignment' is scheduled tomorrow morning. Tasks are distributed evenly to avoid cramming, with regular breaks included. You have 12 hours of focused study time planned.",
                "created_at": "2025-12-16T10:00:00Z",
                "expires_at": "2025-12-17T10:00:00Z",
                "total_study_hours": 12.0,
                "total_tasks_scheduled": 8
            }
        }
