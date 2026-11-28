import json
import os
from datetime import datetime

DB_FILE = "tasks_database.json"


class TaskManager:
    def __init__(self, filepath=DB_FILE):
        self.filepath = filepath
        self.tasks = self._load_data()

    def _load_data(self):
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, IOError):
            return []

    def _save_data(self):
        with open(self.filepath, "w", encoding="utf-8") as file:
            json.dump(self.tasks, file, indent=4)

    def _generate_id(self):
        if not self.tasks:
            return 1
        return max(task["id"] for task in self.tasks) + 1

    def add_task(self, title, priority, due_date):
        valid_priorities = {"High", "Medium", "Low"}
        priority = priority.strip().title()
        if priority not in valid_priorities:
            priority = "Medium"

        new_task = {
            "id": self._generate_id(),
            "title": title.strip(),
            "priority": priority,
            "due_date": due_date.strip(),
            "status": "Pending",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.tasks.append(new_task)
        self._save_data()
        print(f"\n[SUCCESS] Task #{new_task['id']} added!")

    def list_tasks(self, filter_status=None, sort_by_priority=False):
        filtered = self.tasks

        if filter_status:
            filtered = [
                t
                for t in filtered
                if t["status"].lower() == filter_status.lower()
            ]

        if sort_by_priority:
            priority_order = {"High": 1, "Medium": 2, "Low": 3}
            filtered = sorted(
                filtered, key=lambda x: priority_order.get(x["priority"], 4)
            )

        if not filtered:
            print("\n[INFO] No tasks found.")
            return

        print("\n" + "=" * 82)
        print(
            f"{'ID':<4} | {'Status':<10} | {'Priority':<8} | {'Due Date':<12} | {'Title'}"
        )
        print("-" * 82)
        for task in filtered:
            print(
                f"{task['id']:<4} | {task['status']:<10} | {task['priority']:<8} | {task['due_date']:<12} | {task['title']}"
            )
        print("=" * 82 + "\n")

    def mark_completed(self, task_id):
        for task in self.tasks:
            if task["id"] == task_id:
                if task["status"] == "Completed":
                    print("\n[INFO] This task is already completed.")
                    return
                task["status"] = "Completed"
                task["completed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                self._save_data()
                print(f"\n[SUCCESS] Task #{task_id} marked as 'Completed'!")
                return
        print(f"\n[ERROR] Task with ID #{task_id} not found.")

    def search_tasks(self, keyword):
        keyword = keyword.strip().lower()
        results = [t for t in self.tasks if keyword in t["title"].lower()]
        if not results:
            print(f"\n[INFO] No tasks matching '{keyword}'.")
            return
        print(f"\n--- Search Results for '{keyword}' ---")
        for task in results:
            print(
                f"#{task['id']} [{task['status']}] - {task['title']} (Priority: {task['priority']})"
            )

    def delete_task(self, task_id):
        initial_count = len(self.tasks)
        self.tasks = [t for t in self.tasks if t["id"] != task_id]
        if len(self.tasks) < initial_count:
            self._save_data()
            print(f"\n[SUCCESS] Task #{task_id} deleted.")
        else:
            print(f"\n[ERROR] Task with ID #{task_id} not found.")

    def show_summary(self):
        total = len(self.tasks)
        if total == 0:
            print("\n[INFO] No data available.")
            return
        completed = sum(1 for t in self.tasks if t["status"] == "Completed")
        pending = total - completed
        completion_rate = (completed / total) * 100

        print("\n--- Productivity Summary ---")
        print(f"Total Tasks     : {total}")
        print(f"Completed Tasks : {completed}")
        print(f"Pending Tasks   : {pending}")
        print(f"Completion Rate : {completion_rate:.1f}%\n")


def run_cli():
    manager = TaskManager()
    while True:
        print("\n--- SMART TASK MANAGER ---")
        print("1. Add New Task")
        print("2. View All Tasks (Sorted by Priority)")
        print("3. View Pending Tasks Only")
        print("4. Mark Task as Completed")
        print("5. Search Tasks by Keyword")
        print("6. Delete a Task")
        print("7. View Productivity Summary")
        print("8. Exit")

        choice = input("\nChoose an option (1-8): ").strip()

        if choice == "1":
            title = input("Enter task title: ")
            if not title.strip():
                print("[ERROR] Task title cannot be empty.")
                continue
            priority = input("Choose priority (High / Medium / Low): ")
            due_date = input("Enter due date (YYYY-MM-DD or 'Today'): ")
            manager.add_task(title, priority, due_date)

        elif choice == "2":
            manager.list_tasks(sort_by_priority=True)

        elif choice == "3":
            manager.list_tasks(filter_status="Pending", sort_by_priority=True)

        elif choice == "4":
            try:
                t_id = int(input("Enter Task ID to mark completed: "))
                manager.mark_completed(t_id)
            except ValueError:
                print("[ERROR] Please enter a valid numerical ID.")

        elif choice == "5":
            kw = input("Enter keyword to search: ")
            manager.search_tasks(kw)

        elif choice == "6":
            try:
                t_id = int(input("Enter Task ID to delete: "))
                manager.delete_task(t_id)
            except ValueError:
                print("[ERROR] Please enter a valid numerical ID.")

        elif choice == "7":
            manager.show_summary()

        elif choice == "8":
            print("Exiting program. Goodbye!")
            break
        else:
            print("[ERROR] Invalid option, please choose between 1 and 8.")


if __name__ == "__main__":
    run_cli()