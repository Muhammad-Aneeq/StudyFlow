"""Main application entry point for StudyFlow AI Companion."""

from datetime import date, datetime

from src.cli.input_handler import (
    get_confirmation,
    get_field_update_input,
    get_task_id_input,
    get_task_input,
)
from src.cli.menu import (
    display_context,
    display_menu,
    get_menu_choice,
    press_enter_to_continue,
)
from src.cli.output_formatter import (
    format_completion_message,
    format_deletion_message,
    format_error,
    format_priority_analysis,
    format_recommendations,
    format_task_created,
    format_task_list,
    format_update_confirmation,
    format_workload_warning,
)
from src.models.agent import AgentInput
from src.models.strategist import Strategist
from src.models.task import Task
from src.services.recommendation_engine import generate_encouragement
from src.services.task_manager import TaskManager


def main() -> None:
    """Main application loop."""
    print("\n" + "=" * 50)
    print("   Welcome to StudyFlow AI Companion!")
    print("=" * 50)
    print("\nYour personal AI assistant for academic success.\n")

    # Initialize services
    task_manager = TaskManager()
    strategist = Strategist()

    while True:
        # Calculate context for display
        all_tasks = task_manager.get_all_tasks()
        urgent_count = sum(1 for t in all_tasks if t.priority_score >= 70 and not t.completed)

        # Display context and menu
        display_context(len(all_tasks), urgent_count)
        display_menu()

        # Get user choice
        choice = get_menu_choice()
        if choice is None:
            continue

        # Handle menu options
        if choice == "0":
            print("\nThanks for using StudyFlow! Good luck with your studies!\n")
            break

        elif choice == "1":
            handle_add_task(task_manager, strategist)

        elif choice == "2":
            handle_view_tasks(task_manager, strategist)

        elif choice == "3":
            handle_complete_task(task_manager, strategist)

        elif choice == "4":
            handle_update_task(task_manager, strategist)

        elif choice == "5":
            handle_delete_task(task_manager)

        press_enter_to_continue()


def handle_add_task(task_manager: TaskManager, strategist: Strategist) -> None:
    """Handle adding a new task."""
    try:
        # Get task input from user
        task_data = get_task_input()

        # Parse due date
        due_date = datetime.strptime(task_data["due_date"], "%Y-%m-%d").date()

        # Add task to manager
        task = task_manager.add_task(
            name=task_data["name"],
            course=task_data["course"],
            due_date=due_date,
            description=task_data["description"],
            importance=task_data["importance"],
        )

        # Display task created message
        print(format_task_created(task))

        # Get AI analysis from Strategist
        agent_input = AgentInput(
            tasks=[task],
            context={"current_date": date.today()}
        )
        agent_output = strategist.process(agent_input)

        # Get breakdown for this task
        breakdown = agent_output.metadata["calculation_breakdown"].get(task.id, {})

        # Display priority analysis
        print(format_priority_analysis(task, breakdown))

        # Display recommendations
        recommendations = strategist.generate_recommendations(task)
        print(format_recommendations(recommendations))

    except Exception as e:
        print(format_error(str(e)))


def handle_view_tasks(task_manager: TaskManager, strategist: Strategist) -> None:
    """Handle viewing all tasks sorted by priority."""
    try:
        all_tasks = task_manager.get_all_tasks()

        if not all_tasks:
            print(format_task_list([]))
            return

        # Recalculate priorities for all tasks
        agent_input = AgentInput(
            tasks=all_tasks,
            context={"current_date": date.today()}
        )
        agent_output = strategist.process(agent_input)

        # Sort tasks by priority
        sorted_tasks = task_manager.sort_tasks_by_priority()

        # Display task list
        print(format_task_list(sorted_tasks))

        # Display workload warning if any
        if agent_output.metadata["workload_warning"]:
            print(format_workload_warning(agent_output.metadata["workload_warning"]))

        # Display high-level recommendations
        if agent_output.recommendations:
            print(format_recommendations(agent_output.recommendations))

    except Exception as e:
        print(format_error(str(e)))


def handle_complete_task(task_manager: TaskManager, strategist: Strategist) -> None:
    """Handle marking a task as complete."""
    try:
        # Show current tasks
        incomplete_tasks = [t for t in task_manager.get_all_tasks() if not t.completed]
        if not incomplete_tasks:
            print("\n📭 No incomplete tasks to complete!\n")
            return

        print(format_task_list(incomplete_tasks, show_completed=False))

        # Get task ID
        task_id = get_task_id_input("Enter task ID to complete: ")
        if task_id is None:
            return

        # Get task
        task = task_manager.get_task_by_id(task_id)
        if task is None:
            print(format_error(f"Task ID {task_id} not found."))
            return

        if task.completed:
            print(format_error("This task is already completed."))
            return

        # Mark complete
        task_manager.mark_task_complete(task_id)

        # Generate encouragement
        remaining_incomplete = sum(1 for t in task_manager.get_all_tasks() if not t.completed)
        encouragement = generate_encouragement(task.priority_category, remaining_incomplete)

        # Get next priority task
        next_task: Task | None = None
        remaining_tasks = [t for t in task_manager.get_all_tasks() if not t.completed]
        if remaining_tasks:
            # Recalculate priorities
            agent_input = AgentInput(
                tasks=remaining_tasks,
                context={"current_date": date.today()}
            )
            strategist.process(agent_input)
            sorted_tasks = task_manager.sort_tasks_by_priority()
            next_task = sorted_tasks[0] if sorted_tasks else None

        # Display completion message
        print(format_completion_message(task, encouragement, next_task))

    except Exception as e:
        print(format_error(str(e)))


def handle_update_task(task_manager: TaskManager, strategist: Strategist) -> None:
    """Handle updating a task."""
    try:
        # Show current tasks
        all_tasks = task_manager.get_all_tasks()
        if not all_tasks:
            print("\n📭 No tasks to update!\n")
            return

        print(format_task_list(all_tasks))

        # Get task ID
        task_id = get_task_id_input("Enter task ID to update: ")
        if task_id is None:
            return

        # Get task
        task = task_manager.get_task_by_id(task_id)
        if task is None:
            print(format_error(f"Task ID {task_id} not found."))
            return

        # Get field to update
        field, new_value = get_field_update_input()
        if field is None:
            print("\nUpdate cancelled.\n")
            return

        # Get old value for display
        if field == "due_date" and new_value is not None:
            old_value = str(task.due_date)
            new_value_parsed = datetime.strptime(new_value, "%Y-%m-%d").date()
            task_manager.update_task(task_id, due_date=new_value_parsed)
        elif field == "name":
            old_value = task.name
            task_manager.update_task(task_id, name=new_value)
        elif field == "course":
            old_value = task.course
            task_manager.update_task(task_id, course=new_value)
        elif field == "description":
            old_value = task.description
            task_manager.update_task(task_id, description=new_value)
        elif field == "importance":
            old_value = task.importance
            task_manager.update_task(task_id, importance=new_value)

        # Recalculate priority
        updated_task = task_manager.get_task_by_id(task_id)
        if updated_task:
            agent_input = AgentInput(
                tasks=[updated_task],
                context={"current_date": date.today()}
            )
            agent_output = strategist.process(agent_input)

            # Display update confirmation
            if new_value is not None:
                print(format_update_confirmation(updated_task, field, old_value, new_value))

            # Show new priority if it changed
            breakdown = agent_output.metadata["calculation_breakdown"].get(updated_task.id, {})
            print(format_priority_analysis(updated_task, breakdown,
                                          "Priority recalculated based on your update."))

    except Exception as e:
        print(format_error(str(e)))


def handle_delete_task(task_manager: TaskManager) -> None:
    """Handle deleting a task."""
    try:
        # Show current tasks
        all_tasks = task_manager.get_all_tasks()
        if not all_tasks:
            print("\nNo tasks to delete!\n")
            return

        print(format_task_list(all_tasks))

        # Get task ID
        task_id = get_task_id_input("Enter task ID to delete: ")
        if task_id is None:
            return

        # Get task
        task = task_manager.get_task_by_id(task_id)
        if task is None:
            print(format_error(f"Task ID {task_id} not found."))
            return

        # Show task details and confirm
        print("\nWARNING: You are about to delete:")
        print(f"   {task.name} ({task.course})")

        if not get_confirmation():
            print("\nDeletion cancelled.\n")
            return

        # Delete task
        task_name = task.name
        task_manager.delete_task(task_id)

        # Display deletion message
        remaining = len(task_manager.get_all_tasks())
        print(format_deletion_message(task_name, remaining))

    except Exception as e:
        print(format_error(str(e)))


if __name__ == "__main__":
    main()
