"""Unit tests for the App class (app.py), using mocks to avoid a real display."""
from __future__ import annotations

import sys
import types
import unittest
from unittest.mock import MagicMock


def _make_tk_stub():
    tk = types.ModuleType("tkinter")

    class _Widget:
        def __init__(self, *a, **kw): pass
        def pack(self, *a, **kw): pass
        def bind(self, *a, **kw): pass
        def config(self, *a, **kw): pass
        def configure(self, *a, **kw): pass
        def destroy(self, *a, **kw): pass
        def create_window(self, *a, **kw): return None
        def bbox(self, *a, **kw): return (0, 0, 0, 0)
        def itemconfig(self, *a, **kw): pass
        def get(self): return ""
        def delete(self, *a, **kw): pass

    class Tk(_Widget):
        def title(self, *a, **kw): pass
        def mainloop(self): pass

    class Frame(_Widget): pass
    class Entry(_Widget):
        def __init__(self, *a, **kw):
            self._value = ""
        def get(self): return self._value
        def delete(self, start, end): self._value = ""
        def insert(self, index, value): self._value = value

    class Button(_Widget): pass
    class Label(_Widget): pass
    class Canvas(_Widget): pass
    class Scrollbar(_Widget): pass
    class Checkbutton(_Widget): pass

    class BooleanVar:
        def __init__(self, value=False): self._v = value
        def get(self): return self._v
        def set(self, v): self._v = v

    class Event: pass

    tk.Tk = Tk
    tk.Frame = Frame
    tk.Entry = Entry
    tk.Button = Button
    tk.Label = Label
    tk.Canvas = Canvas
    tk.Scrollbar = Scrollbar
    tk.Checkbutton = Checkbutton
    tk.BooleanVar = BooleanVar
    tk.Event = Event
    tk.TOP = "top"
    tk.LEFT = "left"
    tk.RIGHT = "right"
    tk.BOTH = "both"
    tk.X = "x"
    tk.Y = "y"
    tk.VERTICAL = "vertical"
    tk.END = "end"

    font_mod = types.ModuleType("tkinter.font")
    class Font:
        def __init__(self, *a, **kw): pass
    font_mod.Font = Font
    tk.font = font_mod

    return tk, font_mod


_tk_stub, _font_stub = _make_tk_stub()
sys.modules.setdefault("tkinter", _tk_stub)
sys.modules.setdefault("tkinter.font", _font_stub)

import app
from storage import TodoItem, TodoList


def _make_app(tmp_path_str: str) -> app.App:
    instance = app.App.__new__(app.App)
    instance._storage_path = tmp_path_str
    instance.todo_list = TodoList()
    entry = _tk_stub.Entry()
    instance._entry = entry
    instance._render = MagicMock()
    instance._save = MagicMock()
    return instance


class TestAddItemWhitespaceRejected(unittest.TestCase):
    def test_whitespace_only_leaves_list_unchanged(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst._entry._value = "   "
        initial_count = len(inst.todo_list.items)
        inst._add_item()
        self.assertEqual(len(inst.todo_list.items), initial_count)
        inst._save.assert_not_called()

    def test_empty_string_leaves_list_unchanged(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst._entry._value = ""
        initial_count = len(inst.todo_list.items)
        inst._add_item()
        self.assertEqual(len(inst.todo_list.items), initial_count)


class TestDeleteOnlyItem(unittest.TestCase):
    def test_delete_only_item_leaves_empty_list(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst.todo_list = TodoList(items=[TodoItem(text="Only item", done=False)])
        inst._delete_item(0)
        self.assertEqual(inst.todo_list.items, [])
        inst._save.assert_called_once()


class TestNewItemIsDoneEqualsFalse(unittest.TestCase):
    def test_new_item_has_done_false(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst._entry._value = "Buy milk"
        inst._add_item()
        self.assertEqual(len(inst.todo_list.items), 1)
        self.assertFalse(inst.todo_list.items[0].done)

    def test_new_item_text_matches_entry(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst._entry._value = "Write tests"
        inst._add_item()
        self.assertEqual(inst.todo_list.items[0].text, "Write tests")
        self.assertFalse(inst.todo_list.items[0].done)


class TestEntryFieldClearedAfterAdd(unittest.TestCase):
    def test_entry_cleared_after_add(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst._entry._value = "Some task"
        inst._add_item()
        self.assertEqual(inst._entry.get(), "")


class TestToggleItemFlipsDone(unittest.TestCase):
    def test_toggle_incomplete_becomes_complete(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst.todo_list = TodoList(items=[TodoItem(text="Task", done=False)])
        inst._toggle_item(0)
        self.assertTrue(inst.todo_list.items[0].done)
        inst._save.assert_called_once()

    def test_toggle_complete_becomes_incomplete(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst.todo_list = TodoList(items=[TodoItem(text="Task", done=True)])
        inst._toggle_item(0)
        self.assertFalse(inst.todo_list.items[0].done)

    def test_toggle_twice_returns_to_original(self):
        inst = _make_app("/tmp/test_todo_unused.json")
        inst.todo_list = TodoList(items=[TodoItem(text="Task", done=False)])
        inst._toggle_item(0)
        inst._toggle_item(0)
        self.assertFalse(inst.todo_list.items[0].done)


if __name__ == "__main__":
    unittest.main()
