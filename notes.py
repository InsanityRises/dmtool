import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pathlib
from constants import NOTES_DIR

try:
    NOTES_DIR.mkdir(exist_ok=True)
except OSError:
    pass

class NotesWindow:
    def __init__(self, parent, anchor=None):
        self.parent = parent
        self.path = None
        self.window = tk.Toplevel(parent)
        self.parent.notes_window = self.window
        self.window.title("DM Notes")
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        width, height = 600, 500
        x, y = 100, 100
        if anchor is not None:
            anchor.update_idletasks()
            x = anchor.winfo_rootx() + anchor.winfo_width() + 10
            y = anchor.winfo_rooty()
        x = max(0, min(x, self.window.winfo_screenwidth() - width))
        y = max(0, min(y, self.window.winfo_screenheight() - height))
        self.window.geometry(f"{width}x{height}+{x}+{y}")
        self.window.minsize(400, 300)

        toolbar = tk.Frame(self.window)
        toolbar.pack(fill="x", padx=5, pady=5)
        tk.Button(toolbar, text="New", command=self.new_note).pack(side="left")
        tk.Button(toolbar, text="Open", command=self.open_note).pack(side="left", padx=5)
        tk.Button(toolbar, text="Save", command=self.save_note).pack(side="left")
        tk.Button(toolbar, text="Save As", command=self.save_note_as).pack(side="left", padx=5)

        body = tk.Frame(self.window)
        body.pack(fill="both", expand=True, padx=5, pady=(0, 5))
        self.text = tk.Text(body, wrap="word", undo=True)
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=scrollbar.set)
        self.text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.window.bind("<Control-s>", lambda e: self.save_note())
        self.text.bind("<Control-o>", self.on_open)
        self.window.bind("<Control-n>", lambda e: self.new_note())

    def new_note(self):
        if not self.confirm_discard():
            return
        self.text.delete("1.0", "end")
        self.path = None
        self.text.edit_modified(False)
        self.update_title()
        self.text.edit_reset()

    def open_note(self):
        if not self.confirm_discard():
            return
        path = filedialog.askopenfilename(parent=self.window, initialdir=str(NOTES_DIR), title="Select File", filetypes=[("Text Files", "*.txt"), ("Markdown", "*.md"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as file:
                notes = file.read()
        except (OSError, UnicodeDecodeError):
            messagebox.showerror("Open Failed", "Could not read that file", parent=self.window)
            return
        self.text.delete("1.0", "end")
        self.text.insert("1.0", notes)
        self.path = path
        self.text.edit_modified(False)
        self.text.edit_reset()
        self.update_title()

    def save_note(self):
        if self.path is None:
            self.save_note_as()
            return
        if self.write_file(self.path):
            self.text.edit_modified(False)

    def save_note_as(self):
        path = filedialog.asksaveasfilename(parent=self.window, initialdir=str(NOTES_DIR), defaultextension=".txt", filetypes=[("Text Files", "*.txt"), ("Markdown", "*.md")])
        if not path:
            return
        if not self.write_file(path):
            return
        self.path = path
        self.text.edit_modified(False)
        self.update_title()

    def close(self):
        if not self.confirm_discard():
            return
        self.window.destroy()
        self.parent.notes_window = None
    
    def confirm_discard(self):
        if not self.text.edit_modified():
            return True
        answer = messagebox.askyesnocancel("Unsaved Notes", "Save changes before continuing?", parent=self.window,)
        if answer is None:
            return False
        if answer:
            self.save_note()
            return not self.text.edit_modified()
        return True

    def update_title(self):
        if self.path is None:
            self.window.title("DM Notes")
        else:
            self.window.title(f"DM Notes - {pathlib.Path(self.path).name}")

    def write_file(self, path):
        text = self.text.get("1.0", "end-1c")
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(text)
        except OSError:
            messagebox.showerror("Save Failed", "Could not write that file", parent=self.window)
            return False
        return True

    def on_open(self, event=None):
        self.open_note()
        return "break"