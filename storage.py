from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

STORAGE_PATH = "todos.json"


@dataclass
class TodoItem:
    text: str
    done: bool = False


@dataclass
class TodoList:
    items: list[TodoItem] = field(default_factory=list)


def load(path: str = STORAGE_PATH) -> TodoList:
    """Load TodoList from JSON file. Returns empty TodoList on missing or malformed file."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        logger.info("Storage file not found at %s - starting with empty list.", path)
        return TodoList()
    except json.JSONDecodeError as e:
        logger.error("Malformed JSON in storage file %s: %s", path, e)
        return TodoList()

    if not isinstance(data, list):
        logger.error("Unexpected schema in storage file %s: top-level value is not a list.", path)
        return TodoList()

    items: list[TodoItem] = []
    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            logger.warning("Skipping item %d in %s: expected a JSON object, got %r.", i, path, type(entry).__name__)
            continue
        text = entry.get("text")
        done = entry.get("done", False)
        if not isinstance(text, str):
            logger.warning("Skipping item %d in %s: missing or invalid 'text' field.", i, path)
            continue
        if not isinstance(done, bool):
            logger.warning("Item %d in %s has invalid 'done' field - defaulting to False.", i, path)
            done = False
        items.append(TodoItem(text=text, done=done))

    return TodoList(items=items)


def save(todo_list: TodoList, path: str = STORAGE_PATH) -> None:
    """Serialise TodoList to JSON file."""
    data = [{"text": item.text, "done": item.done} for item in todo_list.items]
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError as e:
        logger.error("Failed to save storage file %s: %s", path, e)
