"""Menu system for CLI navigation."""



def display_menu() -> None:
    """Display the main menu options."""
    print("\n" + "=" * 50)
    print("           StudyFlow AI Companion")
    print("=" * 50)
    print("\nWhat would you like to do?\n")
    print("1. Add Task")
    print("2. View Tasks")
    print("3. Complete Task")
    print("4. Update Task")
    print("5. Delete Task")
    print("0. Exit")
    print()


def get_menu_choice() -> str | None:
    """
    Get menu choice from user.

    Returns:
        Menu choice as string (0-5), or None if invalid
    """
    choice = input("Enter your choice (0-5): ").strip()

    if choice in ["0", "1", "2", "3", "4", "5"]:
        return choice
    else:
        print("Invalid choice. Please enter a number between 0 and 5.")
        return None


def display_context(task_count: int, urgent_count: int) -> None:
    """
    Display context information before the menu.

    Args:
        task_count: Total number of tasks
        urgent_count: Number of urgent/high priority tasks
    """
    if task_count == 0:
        print("\nYou have no tasks yet. Start by adding your first task!")
    else:
        print(f"\nYou have {task_count} task{'s' if task_count != 1 else ''}", end="")
        if urgent_count > 0:
            print(f" ({urgent_count} urgent/high priority)", end="")
        print(".")


def press_enter_to_continue() -> None:
    """Wait for user to press Enter before continuing."""
    input("\nPress Enter to continue...")
