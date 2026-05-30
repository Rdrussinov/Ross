"""Simple CLI task manager."""

import json
import sys
from pathlib import Path
from datetime import datetime

STORAGE_FILE = Path.home() / ".ross_tasks.json"


def load_tasks() -> list[dict]:
    if not STORAGE_FILE.exists():
        return []
    with STORAGE_FILE.open() as f:
        return json.load(f)


def save_tasks(tasks: list[dict]) -> None:
    with STORAGE_FILE.open("w") as f:
        json.dump(tasks, f, indent=2)


def add_task(title: str, priority: str = "medium") -> dict:
    tasks = load_tasks()
    if priority not in ("low", "medium", "high"):
        raise ValueError(f"priority must be 'low', 'medium', or 'high', got {priority!r}")
    task = {
        "id": _next_id(tasks),
        "title": title,
        "priority": priority,
        "done": False,
        "created_at": datetime.now().isoformat(),
    }
    tasks.append(task)
    save_tasks(tasks)
    return task


def complete_task(task_id: int) -> bool:
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = True
            save_tasks(tasks)
            return True
    return False


def delete_task(task_id: int) -> bool:
    tasks = load_tasks()
    before = len(tasks)
    tasks = [t for t in tasks if t["id"] != task_id]
    if len(tasks) < before:
        save_tasks(tasks)
        return True
    return False


def list_tasks(show_done: bool = False) -> list[dict]:
    tasks = load_tasks()
    if not show_done:
        tasks = [t for t in tasks if not t["done"]]
    priority_order = {"high": 0, "medium": 1, "low": 2}
    tasks.sort(key=lambda t: priority_order.get(t["priority"], 1))
    return tasks


def search_tasks(query: str) -> list[dict]:
    tasks = load_tasks()
    q = query.lower()
    return [t for t in tasks if q in t["title"].lower()]


def _next_id(tasks: list[dict]) -> int:
    return max((t["id"] for t in tasks), default=0) + 1


def _print_task(task: dict) -> None:
    status = "x" if task["done"] else " "
    pri = task["priority"][0].upper()
    print(f"  [{status}] #{task['id']} [{pri}] {task['title']}")


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("Usage: tasks.py <add|done|delete|list|search> [args...]")
        sys.exit(1)

    cmd, *rest = args

    if cmd == "add":
        if not rest:
            print("Error: provide a task title")
            sys.exit(1)
        title = " ".join(rest)
        task = add_task(title)
        print(f"Added task #{task['id']}: {task['title']}")

    elif cmd == "done":
        if not rest:
            print("Error: provide a task id")
            sys.exit(1)
        task_id = int(rest[0])
        if complete_task(task_id):
            print(f"Task #{task_id} marked done.")
        else:
            print(f"Task #{task_id} not found.")

    elif cmd == "delete":
        if not rest:
            print("Error: provide a task id")
            sys.exit(1)
        task_id = int(rest[0])
        if delete_task(task_id):
            print(f"Task #{task_id} deleted.")
        else:
            print(f"Task #{task_id} not found.")

    elif cmd == "list":
        show_done = "--all" in rest
        tasks = list_tasks(show_done=show_done)
        if not tasks:
            print("No tasks.")
        else:
            for task in tasks:
                _print_task(task)

    elif cmd == "search":
        if not rest:
            print("Error: provide a search query")
            sys.exit(1)
        query = " ".join(rest)
        results = search_tasks(query)
        if not results:
            print("No matching tasks.")
        else:
            for task in results:
                _print_task(task)

    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)


if __name__ == "__main__":
    main()
