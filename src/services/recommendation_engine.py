"""Recommendation engine for generating contextual task advice."""


from src.models.task import Task

# Recommendation templates by task type
RECOMMENDATIONS = {
    "exam": [
        "Create a study schedule breaking down topics by day",
        "Review lecture notes and highlight key concepts",
        "Practice with past exams or sample problems",
        "Form a study group to discuss challenging topics",
    ],
    "project": [
        "Break the project into smaller milestones with deadlines",
        "Start with a project outline or wireframe",
        "Schedule dedicated work sessions (2-3 hour blocks)",
        "Build in buffer time for testing and revisions",
        "Identify resources and dependencies early",
    ],
    "assignment": [
        "Block out focused time in your calendar",
        "Start with the easiest problems to build momentum",
        "Take breaks every 45-60 minutes to stay fresh",
        "Review assignment requirements carefully before starting",
    ],
    "reading": [
        "Skim the chapter first to understand main themes",
        "Take notes on key concepts as you read",
        "Set a reading goal (e.g., 20 pages per session)",
        "Connect reading to lecture topics or discussions",
    ],
    "general": [
        "Prioritize this task based on upcoming deadlines",
        "Estimate how much time you'll need to complete it",
        "Break it into smaller actionable steps",
        "Schedule specific time blocks to work on it",
    ],
}


def detect_task_type(description: str) -> str:
    """
    Detect task type from description keywords.

    Args:
        description: Task description text

    Returns:
        Task type: "exam", "project", "assignment", "reading", or "general"
    """
    desc_lower = description.lower()

    # Check for project keywords first (more specific)
    if any(keyword in desc_lower for keyword in ["project", "capstone"]):
        return "project"

    # Check for exam keywords (but not "final project")
    exam_keywords = ["exam", "test", "quiz", "midterm"]
    if any(keyword in desc_lower for keyword in exam_keywords):
        return "exam"
    if "final" in desc_lower and "project" not in desc_lower:
        return "exam"

    # Check for reading keywords (before assignment, as "reading assignment" should be reading)
    if any(keyword in desc_lower for keyword in ["read chapter", "reading", "textbook"]):
        return "reading"

    # Check for assignment keywords
    if any(keyword in desc_lower for keyword in ["assignment", "homework", "problem set", "essay", "lab"]):
        return "assignment"

    # Check for review keywords
    if "review" in desc_lower:
        return "reading"

    # Default to general
    return "general"


def generate_recommendations(task: Task) -> list[str]:
    """
    Generate 2-3 contextual recommendations based on task type.

    Args:
        task: Task object to generate recommendations for

    Returns:
        List of 2-3 recommendation strings
    """
    task_type = detect_task_type(task.description)
    available_recommendations = RECOMMENDATIONS[task_type]

    # Return 2-3 unique recommendations
    # Use first 3 recommendations for simplicity (they're all distinct)
    return available_recommendations[:3]


def generate_encouragement(priority_category: str, remaining_tasks: int) -> str:
    """
    Generate encouragement message based on task priority and remaining tasks.

    Args:
        priority_category: Priority category of completed task ("Low", "Medium", "High", "Urgent")
        remaining_tasks: Number of tasks still remaining

    Returns:
        Encouragement message string
    """
    # Special message for completing all tasks
    if remaining_tasks == 0:
        return "🎉 Excellent work! You've completed all your tasks. Enjoy your free time!"

    # Messages by priority category
    if priority_category == "Urgent":
        messages = [
            f"Outstanding! You completed an urgent task. {remaining_tasks} task{'s' if remaining_tasks != 1 else ''} remaining.",
            f"Excellent work tackling that urgent task! Keep the momentum going with {remaining_tasks} more.",
            f"Amazing! You knocked out an urgent priority. {remaining_tasks} to go!",
        ]
    elif priority_category == "High":
        messages = [
            f"Great job! You completed a high-priority task. {remaining_tasks} task{'s' if remaining_tasks != 1 else ''} left.",
            f"Well done on finishing that important task! {remaining_tasks} more to go.",
            f"Nice work! High-priority task complete. You have {remaining_tasks} remaining.",
        ]
    elif priority_category == "Medium":
        messages = [
            f"Good progress! Task completed. {remaining_tasks} task{'s' if remaining_tasks != 1 else ''} remaining.",
            f"Keep it up! You're making steady progress. {remaining_tasks} more to complete.",
            f"Task done! You have {remaining_tasks} tasks left on your list.",
        ]
    else:  # Low
        messages = [
            f"Task completed! Every step counts. {remaining_tasks} task{'s' if remaining_tasks != 1 else ''} remaining.",
            f"Nice! You're chipping away at your list. {remaining_tasks} to go.",
            f"Progress made! {remaining_tasks} task{'s' if remaining_tasks != 1 else ''} left to complete.",
        ]

    # Return first message (simple selection strategy)
    return messages[0]
