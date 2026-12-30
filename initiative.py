import tkinter as tk
from tkinter import ttk, messagebox
from tooltip import ToolTip
from helper import place_window
import dice

class InitiativeTracker:
    def __init__(self, parent, anchor=None, player_roster=None, enemy_roster=None):
        self.parent = parent        
        self.window = tk.Toplevel(self.parent)
        self.parent.initiative_window = self.window
        self.window.title("Initiative Tracker")
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        place_window(self.window, width=500, height=400, anchor=anchor)
        #Prevent window from getting to small it clips things
        self.window.minsize(500, 400)
        #State Variables
        self.participants = []
        self.current_turn = None
        self.round_number = 1
        self.add_rosters(player_roster, enemy_roster)
        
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
        tk.Label(form_frame, text="Initiative:").pack(anchor="w")
        self.init_entry = tk.Entry(form_frame)
        self.init_entry.pack(fill="x", padx=(0, 5))
        #Add Button
        add_button = tk.Button(form_frame, text="Add", command=self.add_participant)
        add_button.pack(fill="x", pady=5)
        ToolTip(add_button, "Adds name to tracker with its initiative")
        #Bind Return to Add
        self.name_entry.bind("<Return>", lambda e: self.init_entry.focus_set())
        self.init_entry.bind("<Return>", self.add_participant)
        #Delete Button
        delete_button = tk.Button(form_frame, text="Delete Selected", command=self.delete_participant)
        delete_button.pack(fill="x", pady=5)
        ToolTip(delete_button, "Removes selected row from the tracker")
        #Combat Controls Frame
        combat_frame = tk.LabelFrame(left_panel, text="Combat", padx=5, pady=5)
        combat_frame.pack(fill="x", pady=(0,10))

        self.round_label = tk.Label(combat_frame, text="Round: 1", font=("TkDefaultFont", 10, "bold"))
        self.round_label.pack(pady=(0, 5))

        self.start_button = tk.Button(combat_frame, text="Start Combat", command=self.start_combat)
        self.start_button.pack(fill="x", pady=2)
        ToolTip(self.start_button, "Sorts tracker by initiative and enables next turn button")

        self.next_button = tk.Button(combat_frame, text="Next Turn", state="disabled", command=self.next_turn)
        self.next_button.pack(fill="x", pady=2)
        ToolTip(self.next_button, "Advances turn to next user in the list")

        self.end_button = tk.Button(combat_frame, text="End Combat", state="disabled", command=self.confirm_end_combat)
        self.end_button.pack(fill="x", pady=2)
        ToolTip(self.end_button, "Ends combat, resets the list and buttons")

        #Right Panel: Participant Roster
        right_panel = tk.Frame(self.window, padx=10, pady=10)
        right_panel.pack(side="right", fill="both", expand=True)

        #Configure columns
        columns = ("turn", "init", "name")
        self.tree = ttk.Treeview(right_panel, columns=columns, show="headings", selectmode="browse")
        #Set column headers and widths
        self.tree.heading("turn", text="Turn")
        self.tree.heading("init", text="Init")
        self.tree.heading("name", text="Name")

        self.tree.column("turn", width=50, anchor="center")
        self.tree.column("init", width=60, anchor="center")
        self.tree.column("name", width=180, anchor="w")

        #Set up a scrollbar
        scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.update_roster()

    def add_participant(self, event=None):
        name = self.name_entry.get().strip().capitalize()
        init_text = self.init_entry.get().strip()

        if not name:
            messagebox.showerror("Invalid Input", "Name is required.")
            return
        try:
            init_val = int(init_text)
        except ValueError:
            messagebox.showerror("Invalid Input", "Initiative must be a whole number.")
            return 

        participant = {"name": name, "init": init_val}

        if self.current_turn is not None:
            active = self.participants[self.current_turn]
            self.participants.append(participant)
            self.participants.sort(key=lambda p: p["init"], reverse=True)
            self.current_turn = next(i for i, p in enumerate(self.participants) if p is active)
        else:
            self.participants.append(participant)

        self.name_entry.delete(0, "end")
        self.init_entry.delete(0, "end")
        self.name_entry.focus_set()

        self.update_roster()
    
    def delete_participant(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showinfo("Missing Selection", "Must select character to delete from combat.")
            return
        index = self.tree.index(selected_items[0])
        self.participants.pop(index)
        if self.current_turn is not None:
            if not self.participants:
                self.end_combat()
                return
            if index < self.current_turn:
                self.current_turn -= 1
            elif index == self.current_turn:
                if self.current_turn >= len(self.participants):
                    self.current_turn = 0
                    self.round_number += 1
        self.update_roster()

    def update_roster(self):
        self.round_label.config(text=f"Round: {self.round_number}")
        #Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        #Populate rows
        for index, participant in enumerate(self.participants):
            #Show sword if this row's index matches current_turn
            turn_marker = "⚔" if index == self.current_turn else ""
            #Values correspond to our columns
            self.tree.insert("", "end", values=(turn_marker, participant["init"], participant["name"]))

    def start_combat(self):
        if not self.participants:
            messagebox.showinfo("No Combatants", "Requires at least one combatant to start combat.")
            return
        self.participants.sort(key=lambda p: p["init"], reverse=True)
        self.current_turn = 0
        self.round_number = 1
        self.next_button.config(state="normal")
        self.end_button.config(state="normal")
        self.start_button.config(state="disabled")
        self.update_roster()

    def next_turn(self):
        if not self.participants:
            return
        self.current_turn += 1
        if self.current_turn >= len(self.participants):
            self.current_turn = 0
            self.round_number += 1        
        self.update_roster()

    def end_combat(self):
        self.start_button.config(state="normal")
        self.next_button.config(state="disabled")
        self.end_button.config(state="disabled")
        self.participants.clear()
        self.current_turn = None
        self.round_number = 1
        self.update_roster()

    def confirm_end_combat(self):
        if messagebox.askyesno("End Combat", "End combat and clear the tracker?", parent=self.window):
            self.end_combat()

    def add_rosters(self, player_roster=None, enemy_roster=None):
        for roster in (player_roster, enemy_roster):
            if not roster:
                continue
            for combatant in roster.values():
                roll = dice.d20()[0]
                initiative = roll + combatant["initiative_bonus"]

                self.participants.append({"name": combatant["name"], "init": initiative})

    def close(self):
        if self.participants:
            if not messagebox.askyesno("Close Tracker", "Closing will discard the current combat. Close anyway?", parent=self.window):
                return
        self.window.destroy()
        self.parent.initiative_window = None