import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox
from constants import (MIN_TOTAL, MAX_TOTAL, FONT_BODY, FONT_BUTTON, FONT_HEADER, FONT_TITLE, 
                       TOOLTIP_DICE_BUTTON, BUTTON_HEIGHT, BUTTON_WIDTH, BIND_ACTIONS)
from helper import (DICE_MAP, roll_dice, format_die_pool, create_name, generate_stats, create_backstory, make_scrollable)
from names import species_list
from menu_bar import create_menu
from tooltip import ToolTip
from dialogs import open_add_names_dialog
from initiative import InitiativeTracker
from notes import NotesWindow
from savecharacter import save_character
from combatants import CombatantManager
from combat_roster_dialog import CombatRosterDialog

def main():
    #Configure Window using Tk. 
    window = tk.Tk()
    window.title("DM Tool")
    window.geometry("1400x800")
    window.configure(bg="#2d425b")
    #Create a Menu
    create_menu(window)

    #Function to update die pool per click. 
    def update_die_pool(die: str, amount: int):
        new_count = die_pool[die] + amount
        die_pool[die] = max(0, new_count)
        die_pool_display_text.set(format_die_pool(die_pool))

    def clear_die_pool():
        for die in die_pool:
            die_pool[die] = 0
        die_pool_display_text.set(format_die_pool(die_pool))
        dice_result_text.set("Roll result here:")
       
    def open_initiative_tracker():
        existing = getattr(window, "initiative_window", None)
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            existing.focus_force()
            existing.attributes("-topmost", True)
            existing.after(100, lambda: existing.attributes("-topmost", False))
            return
        dialog = CombatRosterDialog(window, initiative_tracker_button)
        dialog.window.wait_window()
        include_players, include_enemies = dialog.selections
        players = player_roster if include_players else None
        enemies = enemy_roster if include_enemies else None            
        InitiativeTracker(window, initiative_tracker_button, player_roster=players, enemy_roster=enemies)

    def open_notes():
        existing = getattr(window, "notes_window", None)
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            existing.focus_force()
            existing.attributes("-topmost", True)
            existing.after(100, lambda: existing.attributes("-topmost", False))
            return
        NotesWindow(window, dm_notes_button)

    def char_info():
        name = species_result_text.get().replace("\n", " ")
        species = selected_species.get().capitalize()
        backstory = backstory_result_text.get()
        stats = stats_result_text.get()
        if name == "Name Shows here:":
            messagebox.showwarning("Missing Name", "Please generate a character name first.")
            return
        if backstory == "Backstory":
            backstory = None
        if stats == "Stats show here:":
            stats = None
        save_character(name=name, species=species, backstory=backstory, stats=stats)

    def open_player_manager():
        existing = getattr(window, "player_manager_window", None)
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            existing.focus_force()
            existing.attributes("-topmost", True)
            existing.after(100, lambda: existing.attributes("-topmost", False))
            return
        roster = player_roster
        roster_type = "Players"
        CombatantManager(window, roster, roster_type, manage_players_button)

    def open_enemy_manager():
        existing = getattr(window, "enemy_manager_window", None)
        if existing is not None and existing.winfo_exists():
            existing.deiconify()
            existing.lift()
            existing.focus_force()
            existing.attributes("-topmost", True)
            existing.after(100, lambda: existing.attributes("-topmost", False))
            return
        roster = enemy_roster
        roster_type = "Enemies"
        CombatantManager(window, roster, roster_type, manage_enemies_button)
    
    #Toolbar Frame
    toolbar_frame = tk.LabelFrame(window, text="DM SCREEN", labelanchor="n", font=(FONT_TITLE))
    toolbar_frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=10, pady=(20,0))
    #Force frames to be the same size
    for col in range(3):
        window.columnconfigure(col, weight=1, uniform="panels")
    window.rowconfigure(1, weight=0, minsize=600)
    #Dice Frame
    dice_frame = tk.LabelFrame(window, text="Dice Controls", labelanchor="n", font=(FONT_TITLE), padx=10, pady=10)
    dice_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=20)
    dice_inner = make_scrollable(dice_frame)
    dice_inner.grid_columnconfigure(0, weight=1)
    dice_inner.grid_columnconfigure(1, weight=1)
    dice_frame_label = tk.Label(dice_inner, text="Click a die button to add die to die pool. Click 'Roll Dice' to roll the die pool.", wraplength=300, font=(FONT_BODY))
    dice_frame_label.grid(row=0, columnspan=2, padx=5, pady=5)
    #Character Frame
    character_frame = tk.LabelFrame(window, text="Character Generation", labelanchor="n", font=(FONT_TITLE), padx=10, pady=30)
    character_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=20)
    character_inner = make_scrollable(character_frame)
    character_inner.grid_columnconfigure(0, weight=1)
    character_inner.grid_columnconfigure(1, weight=1)
    character_frame_label = tk.Label(character_inner, text="Select a Species, Generate a Name and Ability Scores", wraplength=300, font=(FONT_BODY))
    character_frame_label.grid(row=0, columnspan=2, padx=5, pady=5)
    #Backstory Frame
    backstory_frame = tk.LabelFrame(window, text="Backstory", labelanchor="n", font=(FONT_TITLE), padx=10, pady=30)
    backstory_frame.grid(row=1, column=2, sticky="nsew", padx=5, pady=20)
    backstory_inner = make_scrollable(backstory_frame)
    backstory_inner.grid_columnconfigure(0, weight=1)
    backstory_frame_label = tk.Label(backstory_inner, text="Generate a Backstory for your character\n(Requires a Name first)", font=FONT_BODY)
    backstory_frame_label.grid(row=0, columnspan=2, padx=5, pady=5)

    #Initialize button for DM Screen Tools
    add_names_button = tk.Button(toolbar_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Add\nCustom Names", font=FONT_BUTTON, command=lambda: open_add_names_dialog(window, on_success_callback=lambda: species_entry.config(values=species_list)))
    ToolTip(add_names_button, "Opens a window to add custom names")
    add_names_button.grid(row=0, column=0, padx=10)
    initiative_tracker_button = tk.Button(toolbar_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Initiative\nTracker", font=FONT_BUTTON, command=open_initiative_tracker)
    ToolTip(initiative_tracker_button, "Opens a window to track initiative")
    initiative_tracker_button.grid(row=0, column=1, padx=10)
    dm_notes_button = tk.Button(toolbar_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Notes", font=FONT_BUTTON, command=open_notes)
    ToolTip(dm_notes_button, "Opens a window to track initiative")
    dm_notes_button.grid(row=0, column=2, padx=10)
    save_character_button = tk.Button(toolbar_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Save\nCharacter", font=FONT_BUTTON, command=char_info)
    ToolTip(save_character_button, "Saves current character name, species, and backstory. If stats have been generated they will be included")
    save_character_button.grid(row=0, column=3, padx=10)
    manage_players_button = tk.Button(toolbar_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Manage\nPlayers Roster", font=FONT_BUTTON, command=open_player_manager)
    ToolTip(manage_players_button, "Opens window to add players to a roster. Allows you to load and save different rosters. The current roster can be loaded into initiative tracker")
    manage_players_button.grid(row=0, column=4, padx=10)
    manage_enemies_button = tk.Button(toolbar_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Manage\nEnemies Roster", font=FONT_BUTTON, command=open_enemy_manager)
    ToolTip(manage_enemies_button, "Opens window to add enemies to a roster. Allows you to load and save different rosters. This current roster can be loaded into initiative tracker")
    manage_enemies_button.grid(row=0, column=5, padx=10)
    
    #Initialize variables for the dice frame all the dice buttons and results will go to.    
    die_pool = {"d4": 0, "d6": 0, "d8": 0, "d10": 0, "d12": 0, "d20": 0, "d100": 0}
    die_pool_display_text = tk.StringVar(value="Current Die Pool: Empty")
    die_pool_display = tk.Label(dice_inner, textvariable=die_pool_display_text, wraplength=200, justify="center", bg="#94c5dd", fg="black")
    dice_result_text = tk.StringVar(value="Roll result here:")
    dice_result_display = tk.Label(dice_inner, textvariable=dice_result_text, wraplength=200, justify="center", bg="#94c5dd", fg="black") 
    #Create Buttons, Tooltips, Binds and Grid Placment for all DICE
    dice_buttons = {}
    for i, die in enumerate(DICE_MAP):
        button = tk.Button(dice_inner, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, fg="black", bg="#94c5dd", text=die, font=(FONT_BUTTON),) 
        ToolTip(button, TOOLTIP_DICE_BUTTON)
        for sequence, amount in BIND_ACTIONS:
            button.bind(sequence, lambda event, d=die, a=amount: update_die_pool(d, a),)
        row, column = divmod(i, 2)
        button.grid(row=row + 1, column=column, padx=10, pady=10)
        dice_buttons[die] = button
    #Create remaining buttons for Dice Frame actions
    roll_dice_button = tk.Button(dice_inner, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, fg="black", bg="#94c5dd", text="Roll\nDice", font=(FONT_BUTTON), command=lambda: dice_result_text.set(roll_dice(die_pool)))
    ToolTip(roll_dice_button, "Click to roll")
    clear_die_pool_button = tk.Button(dice_inner, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, fg="black", bg="#94c5dd", text="Clear\nDice Pool", font=(FONT_BUTTON), command=clear_die_pool)
    ToolTip(clear_die_pool_button, "Reset dice pool\nClear roll result")
    #Place the dice buttons in the Dice Frame
    roll_dice_button.grid(row=4, column=1, padx=10, pady=10)
    die_pool_display.grid(row=5, column=0, columnspan=2, padx=10, pady=10,)
    clear_die_pool_button.grid(row=6, column=0, columnspan=2, padx=10, pady=10)
    dice_result_display.grid(row=7, column=0, columnspan=2, padx=10, pady=10,)

    #Initialize variables for character generation
    species_label = tk.Label(character_inner, text="Please enter species:", justify="center", bg="#94c5dd", font=FONT_BODY)
    species_label.grid(row=1, column=0, padx=10, pady=40)
    selected_species = tk.StringVar(value="human")
    species_entry = ttk.Combobox(character_inner, textvariable=selected_species, values=species_list, state="readonly", font=(FONT_BODY), width=15)
    species_entry.grid(row=1, column=1, padx=10, pady=40)
    species_result_text = tk.StringVar(value="Name Shows here:")
    species_result_label = tk.Label(character_inner, textvariable=species_result_text, font=FONT_BODY, bg="#94c5dd")
    species_result_label.grid(row=3, column=1, padx=10, pady=20)    
    benchmark_label = tk.Label(character_inner, text="Please enter minimum total for the sum of all stats:", bg="#94c5dd", justify="center", wraplength=130, font=FONT_BODY, width=15)
    benchmark_label.grid(row=4, column=0, padx=10, pady=20)
    stats_benchmark = tk.Spinbox(character_inner, from_=MIN_TOTAL, to_=MAX_TOTAL-20, increment=1, font=FONT_BODY, width=5)
    stats_benchmark.grid(row=4, column=1, padx=10, pady=20)
    stats_result_text = tk.StringVar(value="Stats show here:")
    stats_result_label = tk.Label(character_inner, textvariable=stats_result_text, anchor="w", justify="left", wraplength=250, bg="#94c5dd")
    stats_result_label.grid(row=5, column=1, padx=10, pady=20)    
    #Create Buttons for character frame
    generate_name_button = tk.Button(character_inner, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Generate\nName", font=(FONT_BUTTON), command=lambda: species_result_text.set(create_name(species_entry)))
    ToolTip(generate_name_button, "Generates a random name from the selected species")
    generate_stats_button = tk.Button(character_inner, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Generate\nAbility Scores", font=(FONT_BUTTON), command=lambda: stats_result_text.set(generate_stats(stats_benchmark)))
    ToolTip(generate_stats_button, "Rolls and displays stats(modifier)")
    #Place buttons for Generating Characters
    generate_name_button.grid(row=3, column=0)
    generate_stats_button.grid(row=5, column=0) 
    
    #Initialize variables for backstory generation
    backstory_result_text = tk.StringVar(value="Backstory")
    backstory_result_label = tk.Label(backstory_inner, textvariable=backstory_result_text, wraplength=350, justify="left", anchor="w")
    backstory_result_label.grid(row=2, column=0, padx=10, pady=10)
    #Create ande place buttons for backstory frame
    generate_backstory_button = tk.Button(backstory_inner, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Generate\nBackstory", font=(FONT_BUTTON),command=lambda: create_backstory(window, species_entry, species_result_text, backstory_result_text))
    ToolTip(generate_backstory_button, "Uses AI to generate a 3 paragraph backstory")   
    generate_backstory_button.grid(row=1, column=0, pady=10)

    #Create Dictionary Rosters
    player_roster = {}
    enemy_roster = {}



    window.mainloop()


if __name__ == "__main__":
    main()
