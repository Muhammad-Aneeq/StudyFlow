"""
AI Agents router for The Strategist and The Timekeeper endpoints.

Provides REST API endpoints for AI-powered task analysis and recommendations.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.task import Task
from app.models.ai_insight_strategist import AIInsightStrategist
from app.models.user import User
from app.schemas.ai_insight import (
    ScheduleBlock,
    TimekeeperGenerateRequest,
    TimekeeperInsightResponse,
    StrategistAnalyzeRequest,
    StrategistInsightResponse,
    PriorityRecommendation,
    PriorityFactors,
)
from app.services.strategist import StrategistService
from app.services.timekeeper import TimekeeperService

router = APIRouter()


@router.get(
    "/strategist/insights",
    response_model=StrategistInsightResponse,
    summary="Get latest Strategist insights",
    description="Retrieves the most recent non-expired priority recommendations from The Strategist AI agent.",
    responses={
        200: {
            "description": "Latest valid insight found",
            "model": StrategistInsightResponse,
        },
        404: {
            "description": "No valid insights found (all expired or none exist)",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "No valid Strategist insights found. Trigger analysis to generate recommendations.",
                        "error_code": "INSIGHT_NOT_FOUND",
                    }
                }
            },
        },
        401: {
            "description": "User not authenticated",
        },
    },
)
async def get_strategist_insights(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StrategistInsightResponse:
    """
    Get latest non-expired Strategist insights for current user.

    Returns cached priority recommendations if a valid (non-expired) insight exists.
    Insights expire after 24 hours to ensure recommendations stay current.

    If no valid insights exist, returns 404 prompting user to trigger analysis.

    Args:
        current_user: Authenticated user from JWT token
        db: Database session

    Returns:
        StrategistInsightResponse with priority recommendations

    Raises:
        HTTPException 404: No valid insights found
    """
    user_id = current_user.id

    # Get latest valid insight from service
    service = StrategistService()
    insight = await service.get_latest_valid_insight(db, user_id)

    if not insight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No valid Strategist insights found. Trigger analysis to generate recommendations.",
        )

    # Parse recommendations from JSONB
    recommendations_data = insight.recommended_priority.get("recommendations", [])
    recommendations = [
        PriorityRecommendation(
            task_id=rec["task_id"],
            task_title=rec["task_title"],
            current_priority=rec["current_priority"],
            recommended_priority=rec["recommended_priority"],
            score=rec["score"],
            factors=PriorityFactors(**rec["factors"]),
        )
        for rec in recommendations_data
    ]

    return StrategistInsightResponse(
        id=insight.id,
        recommendations=recommendations,
        reasoning=insight.reasoning,
        confidence_score=1.0,
        created_at=insight.created_at,
        expires_at=insight.expires_at,
    )


@router.post(
    "/strategist/analyze",
    response_model=StrategistInsightResponse,
    status_code=status.HTTP_200_OK,
    summary="Trigger Strategist analysis",
    description="Analyzes user's tasks and generates fresh priority recommendations from The Strategist AI agent.",
    responses={
        200: {
            "description": "Analysis completed successfully",
            "model": StrategistInsightResponse,
        },
        401: {
            "description": "User not authenticated",
        },
    },
)
async def analyze_tasks(
    request: Optional[StrategistAnalyzeRequest] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> StrategistInsightResponse:
    """
    Trigger manual Strategist analysis of user's tasks.

    Fetches all incomplete tasks for the current user, runs priority analysis,
    and generates fresh recommendations. Results are cached for 24 hours.

    If force_refresh=False (default) and a valid cached insight exists,
    returns the cached insight instead of recalculating.

    Args:
        request: Optional request body with force_refresh flag
        current_user: Authenticated user from JWT token
        db: Database session

    Returns:
        StrategistInsightResponse with fresh priority recommendations
    """
    user_id = current_user.id
    force_refresh = request.force_refresh if request else False

    # Check for existing valid insight if not forcing refresh
    if not force_refresh:
        service = StrategistService()
        existing_insight = await service.get_latest_valid_insight(db, user_id)

        if existing_insight:
            # Return cached insight
            recommendations_data = existing_insight.recommended_priority.get("recommendations", [])
            recommendations = [
                PriorityRecommendation(
                    task_id=rec["task_id"],
                    task_title=rec["task_title"],
                    current_priority=rec["current_priority"],
                    recommended_priority=rec["recommended_priority"],
                    score=rec["score"],
                    factors=PriorityFactors(**rec["factors"]),
                )
                for rec in recommendations_data
            ]

            return StrategistInsightResponse(
                id=existing_insight.id,
                recommendations=recommendations,
                reasoning=existing_insight.reasoning,
                confidence_score=1.0,
                created_at=existing_insight.created_at,
                expires_at=existing_insight.expires_at,
            )

    # Fetch user's incomplete tasks
    query = select(Task).where(
        Task.user_id == user_id,
        Task.completed == False
    )
    result = await db.execute(query)
    tasks = result.scalars().all()

    # Run analysis
    service = StrategistService()
    insight_response = await service.analyze_tasks(user_id, list(tasks), db)

    return insight_response


@router.get(
    "/strategist/insights/history",
    response_model=list[StrategistInsightResponse],
    summary="Get Strategist insights history",
    description="Retrieves all Strategist insights for current user (including expired), ordered by creation date.",
    responses={
        200: {
            "description": "List of all insights (may be empty)",
        },
        401: {
            "description": "User not authenticated",
        },
    },
)
async def get_strategist_insights_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 10,
) -> list[StrategistInsightResponse]:
    """
    Get historical Strategist insights for current user.

    Returns all insights (including expired) to show how recommendations
    have evolved over time. Useful for debugging and understanding AI behavior.

    Args:
        current_user: Authenticated user from JWT token
        db: Database session
        limit: Maximum number of insights to return (default 10)

    Returns:
        List of StrategistInsightResponse ordered by creation date (newest first)
    """
    user_id = current_user.id

    query = select(AIInsightStrategist).where(
        AIInsightStrategist.user_id == user_id
    ).order_by(AIInsightStrategist.created_at.desc()).limit(limit)

    result = await db.execute(query)
    insights = result.scalars().all()

    responses = []
    for insight in insights:
        recommendations_data = insight.recommended_priority.get("recommendations", [])
        recommendations = [
            PriorityRecommendation(
                task_id=rec["task_id"],
                task_title=rec["task_title"],
                current_priority=rec["current_priority"],
                recommended_priority=rec["recommended_priority"],
                score=rec["score"],
                factors=PriorityFactors(**rec["factors"]),
            )
            for rec in recommendations_data
        ]

        responses.append(
            StrategistInsightResponse(
                id=insight.id,
                recommendations=recommendations,
                reasoning=insight.reasoning,
                confidence_score=1.0,
                created_at=insight.created_at,
                expires_at=insight.expires_at,
            )
        )

    return responses


# ============================================================================
# Timekeeper Endpoints
# ============================================================================


@router.get(
    "/timekeeper/insights",
    response_model=TimekeeperInsightResponse,
    summary="Get latest Timekeeper schedule",
    description="Retrieves the most recent non-expired study schedule from The Timekeeper AI agent.",
    responses={
        200: {
            "description": "Latest valid schedule found",
            "model": TimekeeperInsightResponse,
        },
        404: {
            "description": "No valid schedule found (all expired or none exist)",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "No valid Timekeeper schedule found. Generate a schedule to get study recommendations.",
                        "error_code": "SCHEDULE_NOT_FOUND",
                    }
                }
            },
        },
        401: {
            "description": "User not authenticated",
        },
    },
)
async def get_timekeeper_insights(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TimekeeperInsightResponse:
    """
    Get latest non-expired Timekeeper schedule for current user.

    Returns cached study schedule if a valid (non-expired) schedule exists.
    Schedules expire after 24 hours to ensure they adapt to task changes.

    If no valid schedule exists, returns 404 prompting user to generate schedule.

    Args:
        current_user: Authenticated user from JWT token
        db: Database session

    Returns:
        TimekeeperInsightResponse with study schedule

    Raises:
        HTTPException 404: No valid schedule found
    """
    user_id = current_user.id

    # Get latest valid schedule from service
    service = TimekeeperService()
    insight = await service.get_latest_valid_insight(db, user_id)

    if not insight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No valid Timekeeper schedule found. Generate a schedule to get study recommendations.",
        )

    # Parse schedule blocks from JSONB
    schedule_blocks = [
        ScheduleBlock(**block)
        for block in insight.schedule_blocks
    ]

    # Calculate statistics
    study_blocks = [b for b in schedule_blocks if b.block_type == "study"]
    total_study_minutes = sum(b.duration_minutes for b in study_blocks)
    total_study_hours = total_study_minutes / 60
    total_tasks_scheduled = len(set(b.task_id for b in study_blocks if b.task_id))

    return TimekeeperInsightResponse(
        id=insight.id,
        schedule_blocks=schedule_blocks,
        reasoning=insight.reasoning,
        created_at=insight.created_at,
        expires_at=insight.expires_at,
        total_study_hours=total_study_hours,
        total_tasks_scheduled=total_tasks_scheduled,
    )


@router.post(
    "/timekeeper/schedule",
    response_model=TimekeeperInsightResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate Timekeeper schedule",
    description="Generates a fresh study schedule from The Timekeeper AI agent using backfill algorithm.",
    responses={
        200: {
            "description": "Schedule generated successfully",
            "model": TimekeeperInsightResponse,
        },
        401: {
            "description": "User not authenticated",
        },
    },
)
async def generate_timekeeper_schedule(
    request: Optional[TimekeeperGenerateRequest] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TimekeeperInsightResponse:
    """
    Generate fresh Timekeeper study schedule for user's tasks.

    Fetches all incomplete tasks for the current user, runs scheduling algorithm,
    and generates optimized time blocks. Results are cached for 24 hours.

    If force_refresh=False (default) and a valid cached schedule exists,
    returns the cached schedule instead of recalculating.

    Scheduling parameters (all optional):
    - start_date: Schedule start (defaults to now)
    - end_date: Schedule end (defaults to now + 7 days)
    - working_hours_start: Daily work start hour (defaults to 9am)
    - working_hours_end: Daily work end hour (defaults to 9pm)
    - max_daily_hours: Max study hours/day (defaults to 8)
    - force_refresh: Force new schedule even if cached

    Args:
        request: Optional request body with scheduling parameters
        current_user: Authenticated user from JWT token
        db: Database session

    Returns:
        TimekeeperInsightResponse with fresh study schedule
    """
    user_id = current_user.id

    # Parse request parameters
    if request is None:
        request = TimekeeperGenerateRequest()

    force_refresh = request.force_refresh
    start_date = request.start_date
    end_date = request.end_date
    working_hours_start = request.working_hours_start if request.working_hours_start is not None else 9
    working_hours_end = request.working_hours_end if request.working_hours_end is not None else 21
    max_daily_hours = request.max_daily_hours if request.max_daily_hours is not None else 8

    # Check for existing valid schedule if not forcing refresh
    service = TimekeeperService()
    if not force_refresh:
        existing_insight = await service.get_latest_valid_insight(db, user_id)

        if existing_insight:
            # Return cached schedule
            schedule_blocks = [
                ScheduleBlock(**block)
                for block in existing_insight.schedule_blocks
            ]

            study_blocks = [b for b in schedule_blocks if b.block_type == "study"]
            total_study_minutes = sum(b.duration_minutes for b in study_blocks)
            total_study_hours = total_study_minutes / 60
            total_tasks_scheduled = len(set(b.task_id for b in study_blocks if b.task_id))

            return TimekeeperInsightResponse(
                id=existing_insight.id,
                schedule_blocks=schedule_blocks,
                reasoning=existing_insight.reasoning,
                created_at=existing_insight.created_at,
                expires_at=existing_insight.expires_at,
                total_study_hours=total_study_hours,
                total_tasks_scheduled=total_tasks_scheduled,
            )

    # Fetch user's incomplete tasks
    query = select(Task).where(
        Task.user_id == user_id,
        Task.completed == False
    )
    result = await db.execute(query)
    tasks = result.scalars().all()

    # Generate schedule
    working_hours = (working_hours_start, working_hours_end)
    schedule_response = service.generate_schedule(
        user_id=user_id,
        tasks=list(tasks),
        start_date=start_date,
        end_date=end_date,
        working_hours=working_hours,
        max_daily_hours=max_daily_hours,
    )

    # Persist schedule to database
    if schedule_response.schedule_blocks:
        insight = await service.create_insight(
            db=db,
            user_id=user_id,
            schedule_blocks=schedule_response.schedule_blocks,
            reasoning=schedule_response.reasoning,
        )

        # Update response with real insight ID
        schedule_response.id = insight.id
        schedule_response.created_at = insight.created_at
        schedule_response.expires_at = insight.expires_at

    return schedule_response
