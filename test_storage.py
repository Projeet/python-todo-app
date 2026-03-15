"""Unit tests for the storage layer (storage.py)."""
import json

import pytest

from storage import TodoItem, TodoList, load, save


def test_load_missing_file_returns_empty():
    result = load("/tmp/does_not_exist_xyz_12345.json")
    assert result == TodoList()
    assert result.items == []


def test_load_malformed_json_returns_empty(tmp_path):
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("this is not valid json {{{", encoding="utf-8")
    result = load(str(bad_file))
    assert result == TodoList()
    assert result.items == []


def test_load_known_fixture_produces_expected_todolist(tmp_path):
    fixture = [
        {"text": "Buy milk", "done": False},
        {"text": "Write tests", "done": True},
    ]
    fixture_file = tmp_path / "todos.json"
    fixture_file.write_text(json.dumps(fixture), encoding="utf-8")
    result = load(str(fixture_file))
    assert len(result.items) == 2
    assert result.items[0] == TodoItem(text="Buy milk", done=False)
    assert result.items[1] == TodoItem(text="Write tests", done=True)


def test_save_then_load_round_trip(tmp_path):
    original = TodoList(items=[
        TodoItem(text="Task one", done=False),
        TodoItem(text="Task two", done=True),
        TodoItem(text="Task three", done=False),
    ])
    storage_file = str(tmp_path / "todos.json")
    save(original, storage_file)
    loaded = load(storage_file)
    assert loaded == original
    for orig_item, loaded_item in zip(original.items, loaded.items):
        assert loaded_item.text == orig_item.text
        assert loaded_item.done == orig_item.done
