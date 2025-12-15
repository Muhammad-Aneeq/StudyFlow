"""Input handler for CLI user interactions."""

from datetime import date, datetime


def get_task_input() -> dict[str, str]:
    """
    Get task details from user with conversational prompts and validation.

    Returns:
        Dictionary with task fields: name, course, due_date, description, importance

    Raises:
        ValueError: If user input is invalid
    """
    print("\nLet's add a new task!\n")

    # Get task name (required, non-empty)
    while True:
        name = input("What's the task? ").strip()
        if name:
            break
        print("Task name cannot be empty. Please try again.")

    # Get course name (required, non-empty)
    while True:
        course = input("Which course is this for? ").strip()
        if course:
            break
        print("Course name cannot be empty. Please try again.")

    # Get due date (required, must be today or future)
    while True:
        due_date_str = input("When is it due? (YYYY-MM-DD): ").strip()
        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            if due_date < date.today():
                print(f"Due date must be today or in the future. Today is {date.today()}.")
                continue
            break
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2025-12-25).")

    # Get description (optional, but encouraged)
    description = input("Add a description (optional, but helps with priority): ").strip()
    if not description:
        print("Tip: Adding details helps me understand task complexity!")

    # Get importance level (required, must be Low/Medium/High)
    while True:
        importance = input("How important is this? (Low/Medium/High): ").strip()
        if importance in ["Low", "Medium", "High"]:
            break
        print("Please enter 'Low', 'Medium', or 'High'.")

    return {
        "name": name,
        "course": course,
        "due_date": due_date_str,
        "description": description,
        "importance": importance,
    }


def get_task_id_input(prompt: str = "Enter task ID: ") -> int | None:
    """
    Get a task ID from the user.

    Args:
        prompt: Custom prompt message

    Returns:
        Task ID as integer, or None if input is invalid
    """
    try:
        task_id = int(input(prompt).strip())
        return task_id
    except ValueError:
        print("Invalid ID. Please enter a number.")
        return None


def get_confirmation(prompt: str = "Are you sure? (y/n): ") -> bool:
    """
    Get yes/no confirmation from user.

    Args:
        prompt: Confirmation prompt message

    Returns:
        True if user confirms (y), False otherwise
    """
    while True:
        response = input(prompt).strip().lower()
        if response in ["y", "yes"]:
            return True
        elif response in ["n", "no"]:
            return False
        else:
            print("Please enter 'y' or 'n'.")


def get_field_update_input() -> tuple[str | None, str | None]:
    """
    Get field name and new value for task update.

    Returns:
        Tuple of (field_name, new_value) or (None, None) to cancel
    """
    print("\nWhich field would you like to update?")
    print("1. Name")
    print("2. Course")
    print("3. Due Date")
    print("4. Description")
    print("5. Importance")
    print("0. Cancel")

    choice = input("\nEnter your choice (0-5): ").strip()

    if choice == "0":
        return None, None
    elif choice == "1":
        new_value = input("Enter new task name: ").strip()
        return "name", new_value
    elif choice == "2":
        new_value = input("Enter new course name: ").strip()
        return "course", new_value
    elif choice == "3":
        while True:
            new_value = input("Enter new due date (YYYY-MM-DD): ").strip()
            try:
                due_date = datetime.strptime(new_value, "%Y-%m-%d").date()
                if due_date < date.today():
                    print(f"Due date must be today or in the future. Today is {date.today()}.")
                    continue
                return "due_date", new_value
            except ValueError:
                print("Invalid date format. Please use YYYY-MM-DD.")
    elif choice == "4":
        new_value = input("Enter new description: ").strip()
        return "description", new_value
    elif choice == "5":
        while True:
            new_value = input("Enter new importance (Low/Medium/High): ").strip()
            if new_value in ["Low", "Medium", "High"]:
                return "importance", new_value
            print("Please enter 'Low', 'Medium', or 'High'.")
    else:
        print("Invalid choice.")
        return None, None
