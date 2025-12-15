"""Priority calculation algorithm for task scoring."""


def calculate_due_date_score(days_until_due: int) -> float:
    """
    Calculate priority score based on days until due date (50% weight).

    Args:
        days_until_due: Number of days from current date to due date

    Returns:
        Score from 0.0 to 50.0 based on urgency
    """
    # Handle overdue tasks (negative days) as maximum urgency
    if days_until_due < 0:
        return 50.0

    # 0-2 days: 45-50 points
    if days_until_due <= 2:
        return 50.0 - (days_until_due * 2.5)  # 50, 47.5, 45

    # 3-5 days: 35-44 points
    if days_until_due <= 5:
        return 44.0 - ((days_until_due - 3) * 3.0)  # 44, 41, 38

    # 6-10 days: 25-34 points
    if days_until_due <= 10:
        return 34.0 - ((days_until_due - 6) * 1.8)  # 34, 32.2, 30.4, 28.6, 26.8

    # 11-20 days: 15-24 points
    if days_until_due <= 20:
        return 24.0 - ((days_until_due - 11) * 0.9)  # 24 down to 15.9

    # 21+ days: 0-14 points
    # Gradually decrease, but never go below 0
    score = 14.0 - ((days_until_due - 21) * 0.5)
    return max(0.0, score)


def calculate_importance_score(importance: str) -> float:
    """
    Calculate priority score based on importance level (35% weight).

    Args:
        importance: Importance level ("Low", "Medium", "High")

    Returns:
        Score from 0.0 to 35.0 based on importance

    Raises:
        ValueError: If importance is not "Low", "Medium", or "High"
    """
    if importance == "High":
        return 35.0
    elif importance == "Medium":
        return 20.0
    elif importance == "Low":
        return 7.0
    else:
        raise ValueError(f"Invalid importance level: {importance}")


def calculate_complexity_score(description: str) -> float:
    """
    Calculate priority score based on task complexity (15% weight).

    Analyzes description length and keywords to determine complexity.

    Args:
        description: Task description text

    Returns:
        Score from 0.0 to 15.0 based on complexity
    """
    desc_lower = description.lower()
    length = len(description)

    # High complexity keywords (10-15 points) - check first
    high_complexity_keywords = ["project", "research", "presentation", "paper", "thesis"]
    for keyword in high_complexity_keywords:
        if keyword in desc_lower:
            return 12.0

    # Low complexity keywords (0-4 points) - check before medium to prioritize reading
    low_complexity_keywords = ["reading", "review", "watch", "attend"]
    for keyword in low_complexity_keywords:
        if keyword in desc_lower:
            return 2.0

    # Medium complexity keywords (5-9 points)
    medium_complexity_keywords = ["assignment", "problem set", "homework", "essay", "lab"]
    for keyword in medium_complexity_keywords:
        if keyword in desc_lower:
            return 7.0

    # Fall back to length-based scoring if no keywords found
    if length > 200:
        return 12.0  # Long description = high complexity
    elif length >= 50:
        return 7.0  # Medium description = medium complexity
    else:
        return 2.0  # Short description = low complexity


def calculate_priority_score(
    days_until_due: int,
    importance: str,
    description: str
) -> float:
    """
    Calculate complete priority score using weighted algorithm.

    Formula: (due_date * 0.5) + (importance * 0.35) + (complexity * 0.15)

    Args:
        days_until_due: Number of days until task is due
        importance: Importance level ("Low", "Medium", "High")
        description: Task description for complexity analysis

    Returns:
        Priority score from 0.0 to 100.0
    """
    due_date_score = calculate_due_date_score(days_until_due)
    importance_score = calculate_importance_score(importance)
    complexity_score = calculate_complexity_score(description)

    total_score = due_date_score + importance_score + complexity_score

    # Ensure score is within bounds
    return min(100.0, max(0.0, total_score))


def categorize_priority(score: float) -> str:
    """
    Categorize priority score into Low/Medium/High/Urgent.

    Args:
        score: Priority score (0-100)

    Returns:
        Category: "Low" (0-39), "Medium" (40-69), "High" (70-89), "Urgent" (90-100)
    """
    if score >= 90.0:
        return "Urgent"
    elif score >= 70.0:
        return "High"
    elif score >= 40.0:
        return "Medium"
    else:
        return "Low"
