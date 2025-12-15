"""Output formatter for CLI display with optional color support."""

from datetime import date

from src.models.task import Task

# Try to import colorama for cross-platform color support
try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False
    # Fallback: no colors
    class Fore:  # type: ignore[no-redef]
        RED = ""
        YELLOW = ""
        BLUE = ""
        GREEN = ""
        CYAN = ""
        MAGENTA = ""

    class Style:  # type: ignore[no-redef]
        RESET_ALL = ""
        BRIGHT = ""


# Priority category colors
PRIORITY_COLORS = {
    "Urgent": Fore.RED,
    "High": Fore.YELLOW,
    "Medium": Fore.BLUE,
    "Low": Fore.GREEN,
}


def format_task_created(task: Task) -> str:
    """
    Format task creation success message.

    Args:
        task: Newly created task

    Returns:
        Formatted success message
    """
    return (
        f"\nTask created successfully!\n"
        f"   ID: {task.id}\n"
        f"   Name: {task.name}\n"
        f"   Course: {task.course}\n"
        f"   Due: {task.due_date}\n"
    )


def format_priority_analysis(
    task: Task,
    breakdown: dict,
    explanation: str = ""
) -> str:
    """
    Format priority analysis with color-coded category and reasoning.

    Args:
        task: Task with calculated priority
        breakdown: Calculation breakdown dict
        explanation: Optional explanation text

    Returns:
        Formatted priority analysis string
    """
    color = PRIORITY_COLORS.get(task.priority_category, "")

    output = "\nPriority Analysis:\n"
    output += f"   Score: {task.priority_score:.1f}/100\n"
    output += f"   Category: {color}{task.priority_category}{Style.RESET_ALL}\n"

    if breakdown:
        output += "\n   Breakdown:\n"
        output += f"      Due Date ({breakdown.get('days_until_due', 0)} days): {breakdown.get('due_date_score', 0):.1f} points\n"
        output += f"      Importance ({task.importance}): {breakdown.get('importance_score', 0):.1f} points\n"
        output += f"      Complexity: {breakdown.get('complexity_score', 0):.1f} points\n"

    if explanation:
        output += f"\n   {explanation}\n"

    return output


def format_recommendations(recommendations: list[str]) -> str:
    """
    Format AI recommendations with formatting.

    Args:
        recommendations: List of recommendation strings

    Returns:
        Formatted recommendations string
    """
    if not recommendations:
        return ""

    output = "\nRecommendations:\n"
    for i, rec in enumerate(recommendations, 1):
        # Keep recommendations concise (<=4 sentences per spec)
        output += f"   {i}. {rec}\n"

    return output


def format_task_list(tasks: list[Task], show_completed: bool = True) -> str:
    """
    Format task list with color-coded priorities.

    Args:
        tasks: List of tasks to display
        show_completed: Whether to show completed tasks

    Returns:
        Formatted task list string
    """
    if not tasks:
        return format_empty_state()

    output = "\nYour Tasks:\n"
    output += "=" * 80 + "\n"

    # Filter tasks if needed
    display_tasks = tasks if show_completed else [t for t in tasks if not t.completed]

    for task in display_tasks:
        color = PRIORITY_COLORS.get(task.priority_category, "")
        status = "X" if task.completed else " "
        days_until = (task.due_date - date.today()).days

        output += f"\n[{status}] ID: {task.id} | {color}{task.priority_category}{Style.RESET_ALL} ({task.priority_score:.0f})\n"
        output += f"    {task.name}\n"
        output += f"    Course: {task.course} | Due: {task.due_date} ({days_until} days)\n"

        if task.description:
            # Truncate long descriptions for list view
            desc = task.description if len(task.description) <= 60 else task.description[:57] + "..."
            output += f"    Description: {desc}\n"

    output += "\n" + "=" * 80 + "\n"

    return output


def format_empty_state() -> str:
    """
    Format empty state message when no tasks exist.

    Returns:
        Formatted empty state message
    """
    return (
        "\nNo tasks yet!\n\n"
        "   You're all caught up! Add a new task to get started.\n"
        "   I'll help you prioritize and stay on track.\n"
    )


def format_completion_message(
    task: Task,
    encouragement: str,
    next_task: Task | None = None
) -> str:
    """
    Format task completion message with encouragement.

    Args:
        task: Completed task
        encouragement: Encouragement message from AI
        next_task: Optional next priority task to tackle

    Returns:
        Formatted completion message
    """
    output = f"\nTask Completed: {task.name}\n"
    output += f"\n{encouragement}\n"

    if next_task:
        color = PRIORITY_COLORS.get(next_task.priority_category, "")
        output += f"\nNext up: {color}{next_task.name}{Style.RESET_ALL} ({next_task.priority_category} priority)\n"

    return output


def format_update_confirmation(
    task: Task,
    field: str,
    old_value: str,
    new_value: str
) -> str:
    """
    Format task update confirmation message.

    Args:
        task: Updated task
        field: Field that was updated
        old_value: Previous value
        new_value: New value

    Returns:
        Formatted update confirmation
    """
    output = f"\nTask Updated: {task.name}\n"
    output += f"   {field.capitalize()}: {old_value} → {new_value}\n"

    return output


def format_deletion_message(task_name: str, remaining_count: int) -> str:
    """
    Format task deletion acknowledgment.

    Args:
        task_name: Name of deleted task
        remaining_count: Number of tasks remaining

    Returns:
        Formatted deletion message
    """
    output = f"\nTask Deleted: {task_name}\n"
    output += f"   {remaining_count} task{'s' if remaining_count != 1 else ''} remaining.\n"

    return output


def format_workload_warning(warning: str) -> str:
    """
    Format workload warning message.

    Args:
        warning: Warning message from Strategist

    Returns:
        Formatted warning
    """
    return f"\n{warning}\n"


def format_error(error_message: str) -> str:
    """
    Format error message.

    Args:
        error_message: Error description

    Returns:
        Formatted error message
    """
    return f"\nError: {error_message}\n"
