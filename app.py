from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont

import storage
from storage import STORAGE_PATH, TodoItem, TodoList


class App(tk.Tk):
    def __init__(self, storage_path: str = STORAGE_PATH) -> None:
        super().__init__()
        self._storage_path = storage_path
        self.title("Todo List")
        self._load()
        self._setup_input_row()
        self._render()

    def _setup_input_row(self) -> None:
        """Create the entry field and Add button at the top of the window."""
        input_frame = tk.Frame(self)
        input_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        self._entry = tk.Entry(input_frame)
        self._entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self._entry.bind("<Return>", lambda _event: self._add_item())

        add_btn = tk.Button(input_frame, text="Add", command=self._add_item)
        add_btn.pack(side=tk.LEFT, padx=(5, 0))

    def _load(self) -> None:
        """Load TodoList from storage into self.todo_list."""
        self.todo_list = storage.load(self._storage_path)

    def _save(self) -> None:
        """Persist the current self.todo_list to storage."""
        storage.save(self.todo_list, self._storage_path)

    def _render(self) -> None:
        """Rebuild the item widgets from the current todo_list (full rebuild strategy)."""
        if hasattr(self, "_list_frame"):
            self._list_frame.destroy()

        self._list_frame = tk.Frame(self)
        self._list_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=(0, 5))

        canvas = tk.Canvas(self._list_frame, borderwidth=0)
        scrollbar = tk.Scrollbar(self._list_frame, orient=tk.VERTICAL, command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        inner_frame = tk.Frame(canvas)
        canvas_window = canvas.create_window((0, 0), window=inner_frame, anchor="nw")

        def _on_inner_configure(event: tk.Event) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event: tk.Event) -> None:
            canvas.itemconfig(canvas_window, width=event.width)

        inner_frame.bind("<Configure>", _on_inner_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        normal_font = tkfont.Font()
        strike_font = tkfont.Font(overstrike=1)

        for index, item in enumerate(self.todo_list.items):
            row = tk.Frame(inner_frame)
            row.pack(fill=tk.X, pady=1)

            var = tk.BooleanVar(value=item.done)
            cb = tk.Checkbutton(row, variable=var, command=lambda i=index: self._toggle_item(i))
            cb.pack(side=tk.LEFT)

            font = strike_font if item.done else normal_font
            label = tk.Label(row, text=item.text, font=font, anchor="w")
            label.pack(side=tk.LEFT, fill=tk.X, expand=True)

            del_btn = tk.Button(row, text="Delete", command=lambda i=index: self._delete_item(i))
            del_btn.pack(side=tk.RIGHT)

    def _add_item(self) -> None:
        """Add a new item from the entry field to the todo list."""
        text = self._entry.get().strip()
        if not text:
            return
        self.todo_list.items.append(TodoItem(text=text, done=False))
        self._entry.delete(0, tk.END)
        self._save()
        self._render()

    def _toggle_item(self, index: int) -> None:
        """Toggle the completion status of the item at index."""
        item = self.todo_list.items[index]
        item.done = not item.done
        self._save()
        self._render()

    def _delete_item(self, index: int) -> None:
        """Delete the item at index."""
        del self.todo_list.items[index]
        self._save()
        self._render()
