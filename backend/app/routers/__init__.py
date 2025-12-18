"""
FastAPI routers for StudyFlow API endpoints.

Each router handles a specific domain (tasks, courses, auth, etc.).
"""

from app.routers import auth, users, tasks, courses, ai_agents, activity

__all__ = ["auth", "users", "tasks", "courses", "ai_agents", "activity"]
