import uuid
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tooltip import ToolTip
from helper import place_window
from constants import ROSTER_DIR

try:
    ROSTER_DIR.mkdir(exist_ok=True)
except OSError:
    pass

class CombatantManager:
    def __init__(self, parent, roster, roster_type, anchor=None):
        self.parent = parent        
        self.window = tk.Toplevel(self.parent)
        if roster_type == "Players":
            self.parent.player_manager_window = self.window
        else:
            self.parent.enemy_manager_window = self.window
        self.window.title(f"{roster_type} Manager")
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        place_window(self.window, width=500, height=520, anchor=anchor)
        #Prevent window from getting to small it clips things
        self.window.minsize(500, 520)
        #State Variables
        self.roster = roster
        self.roster_path = None
        self.selected_combatant = None
        self.modified = False
        #Left Panel: Controls & Inputs
        left_panel = tk.Frame(self.window, padx=10, pady=10)
        left_panel.pack(side="left", fill="y", anchor="n")

        #Create input form 
        form_frame = tk.LabelFrame(left_panel, text="Combatant Control", padx=5, pady=5)
        form_frame.pack(fill="x", padx=(0, 10))
        #Name Entry
        tk.Label(form_frame, text="Name:").pack(anchor="w")
        self.name_entry = tk.Entry(form_frame)
        self.name_entry.pack(fill="x", pady=(0,5))
        #Initiative Entry
        tk.Label(form_frame, text="Initiative Bonus:").pack(anchor="w")
        self.init_entry = tk.Entry(form_frame)
        self.init_entry.pack(fill="x", padx=(0, 5))
        #Add Button
        add_button = tk.Button(form_frame, text="Add", command=self.add_combatant)
        add_button.pack(fill="x", pady=2)
        ToolTip(add_button, "Adds combatant to roster")
        #Bind Return to Add
        self.name_entry.bind("<Return>", lambda e: self.init_entry.focus_set())
        self.init_entry.bind("<Return>", self.add_combatant)
        #Edit Button
        edit_button = tk.Button(form_frame, text="Edit Selected", command=self.edit_combatant)
        edit_button.pack(fill="x", pady=2)
        ToolTip(edit_button, "Edit selected combatant")
        #Delete Button
        delete_button = tk.Button(form_frame, text="Delete Selected", command=self.delete_combatant)
        delete_button.pack(fill="x", pady=2)
        ToolTip(delete_button, "Delete selected combatant")
        #Load and Save Frame
        options_frame = tk.LabelFrame(left_panel, text="Save/Load", padx=5, pady=5)
        options_frame.pack(fill="x", pady=(0,10))

        self.load_button = tk.Button(options_frame, text="Load Roster", command=self.load_roster)
        self.load_button.pack(fill="x", pady=2)
        ToolTip(self.load_button, "Load a roster into memory")

        self.unload_button = tk.Button(options_frame, text="Unload Roster", command=self.unload_roster)
        self.unload_button.pack(fill="x", pady=2)
        ToolTip(self.unload_button, "Unloads roster from memory")

        self.new_button = tk.Button(options_frame, text="New Roster", command=self.new_roster)
        self.new_button.pack(fill="x", pady=2)
        ToolTip(self.new_button, "Creates a new empty roster")

        self.save_button = tk.Button(options_frame, text="Save Roster", command=self.save_roster)
        self.save_button.pack(fill="x", pady=2)
        ToolTip(self.save_button, "Saves current roster")

        #Right Panel: Roster Display
        right_panel = tk.Frame(self.window, padx=10, pady=10)
        right_panel.pack(side="right", fill="both", expand=True)

        #Configure columns
        columns = ("name", "init")
        self.tree = ttk.Treeview(right_panel, columns=columns, show="headings", selectmode="browse")
        #Set column headers and widths
        self.tree.heading("name", text="Name")
        self.tree.heading("init", text="Init")

        self.tree.column("name", width=180, anchor="w")
        self.tree.column("init", width=60, anchor="center")

        #Set up a scrollbar
        scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.refresh_roster()

    def generate_id(self):
        return uuid.uuid4().hex

    def add_combatant(self, event=None):
        name = self.name_entry.get().strip()
        init_text = self.init_entry.get().strip()
        if not name:
            messagebox.showerror("Invalid Input", "Name is required.")
            return
        try:
            init_val = int(init_text)
        except ValueError:
            messagebox.showerror("Invalid Input", "Initiative must be a whole number.")
            return 
        combatant_id = self.generate_id()
        combatant = {"name": name, "initiative_bonus": init_val}    
        self.roster[combatant_id] = combatant
        self.modified = True
        
        self.name_entry.delete(0, "end")
        self.init_entry.delete(0, "end")
        self.name_entry.focus_set()

        self.refresh_roster()

    def edit_combatant(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showinfo("Missing Selection", "Must select character to edit.")
            return
        combatant_id = selected_items[0]
        combatant = self.roster.get(combatant_id)
        if combatant is None:
            messagebox.showerror("Invalid Combatant", "Combatant does not exist")
            return
        name = self.name_entry.get().strip()
        init_text = self.init_entry.get().strip()
        if not name:
            messagebox.showerror("Invalid Input", "Name is required.")
            return
        try:
            init_val = int(init_text)
        except ValueError:
            messagebox.showerror("Invalid Input", "Initiative must be a whole number.")
            return

        combatant["name"] = name
        combatant["initiative_bonus"] = init_val
        self.modified = True

        self.name_entry.delete(0, "end")
        self.init_entry.delete(0, "end")
        self.name_entry.focus_set()

        self.refresh_roster()

    def delete_combatant(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showinfo("Missing Selection", "Must select character to delete.")
            return
        combatant_id = selected_items[0]
        combatant = self.roster.get(combatant_id)
        if combatant is None:
            messagebox.showerror("Error", "Combatant does not exist.")
            return
        if not messagebox.askyesno("Confirm Delete", f"Delete {combatant['name']}?"):
            return
        del self.roster[combatant_id]
        self.modified = True
        self.refresh_roster()

    def load_roster(self):
        if not self.confirm_discard():
            return
        path = filedialog.askopenfilename(parent=self.window, initialdir=str(ROSTER_DIR), filetypes=[("JSON files", "*.json"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as file:
                loaded_roster = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            messagebox.showerror("Load Error", f"Could not load roster:\n{error}", parent=self.window)
            return
        if not isinstance(loaded_roster, dict):
            messagebox.showerror("Load Error", "Roster must contain a JSON object.", parent=self.window)
            return
        for combatant_id, combatant in loaded_roster.items():
            if not isinstance(combatant_id, str):
                messagebox.showerror("Load Error", "Each combatant ID must be text.", parent=self.window)
                return
            if not isinstance(combatant, dict):
                messagebox.showerror("Load Error", "Each combatant must be an object.", parent=self.window)
                return
            name = combatant.get("name")
            initiative = combatant.get("initiative_bonus")
            if not isinstance(name, str) or not name.strip():
                messagebox.showerror("Load Error", "Each combatant needs a non-empty name.", parent=self.window)
                return
            if isinstance(initiative, bool) or not isinstance(initiative, int):
                messagebox.showerror("Load Error", "Each combatant needs an integer initiative bonus.", parent=self.window)
                return
        self.roster.clear()
        self.roster.update(loaded_roster)
        self.modified = False
        self.refresh_roster()

    def unload_roster(self):
        self.new_roster()

    def new_roster(self):
        if not self.confirm_discard():
            return
        self.roster.clear()
        self.roster_path = None
        self.modified = False
        self.refresh_roster()

    def save_roster(self):
        if self.roster_path is None:
            self.save_roster_as()
            return
        if self.write_roster(self.roster_path):
            self.modified = False        

    def save_roster_as(self):
        path = filedialog.asksaveasfilename(parent=self.window, initialdir=str(ROSTER_DIR), defaultextension=".json", filetypes=[("JSON files", "*.json"), ("All files", "*.*")])
        if not path:
            return
        if not self.write_roster(path):
            return
        self.roster_path = path
        self.modified = False
        

    def write_roster(self, path):
        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(self.roster, file, indent=4)
        except OSError as error:
            messagebox.showerror("Save Error", f"Could not save roster:\n{error}", parent=self.window)
            return False
        self.modified = False
        return True

    def refresh_roster(self):
        #Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        #Populate rows
        for combatant_id, combatant in self.roster.items():
            #Values correspond to our columns
            self.tree.insert("", "end", iid=combatant_id , values=(combatant["name"], combatant["initiative_bonus"]))

    def confirm_discard(self):
        if not self.modified:
            return True
        answer = messagebox.askyesnocancel("Unsaved Roster", "Save changes before continuing?", parent=self.window)
        if answer is None:
            return False
        if answer:
            self.save_roster()
            return not self.modified
        return True
    
    
    def close(self):
        if self.confirm_discard():
            self.window.destroy()