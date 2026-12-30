import tkinter as tk
from helper import place_window

class CombatRosterDialog:
        def __init__(self, parent, anchor=None):
            self.parent = parent
            self.window = tk.Toplevel(self.parent)
            self.window.title("Select Combat Rosters")
            self.window.resizable(False, False)
            self.window.grab_set()
            place_window(self.window, width=300, height=150, anchor=anchor)
            self.selections = (False, False)
            self.include_players = tk.BooleanVar(value=False)
            self.include_enemies = tk.BooleanVar(value=False)
            players_checkbox = tk.Checkbutton(self.window, text="Include Players", variable=self.include_players)
            enemies_checkbox = tk.Checkbutton(self.window, text="Include Enemies", variable=self.include_enemies)
            players_checkbox.pack(pady=5)
            enemies_checkbox.pack(pady=5)
            confirm_button = tk.Button(self.window, text="Confirm", command=self.confirm_selection)
            confirm_button.pack(pady=5)        
                
        def confirm_selection(self):
            self.selections = (self.include_players.get(), self.include_enemies.get())
            self.window.destroy()