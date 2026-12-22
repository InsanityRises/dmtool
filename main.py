import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk
from constants import (MIN_TOTAL, MAX_TOTAL, FONT_BODY, FONT_BUTTON, FONT_HEADER, FONT_TITLE, 
                       TOOLTIP_DICE_BUTTON, BUTTON_HEIGHT, BUTTON_WIDTH, RIGHT_CLICK, SHIFT_RIGHT_CLICK, BIND_ACTIONS)
from helper import (DICE_MAP, roll_dice, format_die_pool, create_name, generate_stats, create_backstory)
from names import species_list
from menu_bar import create_menu
from tooltip import ToolTip
from dialogs import open_add_names_dialog
from initiative import InitiativeTracker


def main():
    #Configure Window using Tk. 
    window = tk.Tk()
    window.title("DM Tool")
    window.geometry("1400x800")
    window.configure(bg="#2d425b")
    window.columnconfigure(0, weight=1)
    window.columnconfigure(4, weight=1)
    window.rowconfigure(0, weight=0)
    window.rowconfigure(2, weight=1)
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
        InitiativeTracker(window, initiative_tracker_button)
 
    #Initialize DM Toolbar
    toolbar_frame = tk.LabelFrame(window, text="DM SCREEN", labelanchor="n", font=(FONT_TITLE))
    toolbar_frame.grid(row=0, column=1, columnspan=3, sticky="ew", padx=10, pady=(10,0))
    #Initialize variables for the dice frame all the dice buttons and results will go to. 
    dice_frame = tk.LabelFrame(window, text="Dice Controls", labelanchor="n", font=(FONT_TITLE), width=400, height=700, padx=10, pady=30)
    dice_frame.grid_propagate(False)
    dice_frame.grid(row=1, column=1, padx=10, pady=10)
    dice_frame_label = tk.Label(dice_frame, text="Click a die button to add die to die pool. Click 'Roll Dice' to roll the die pool.", wraplength=300, font=(FONT_BODY))
    die_pool = {"d4": 0, "d6": 0, "d8": 0, "d10": 0, "d12": 0, "d20": 0, "d100": 0}
    die_pool_display_text = tk.StringVar(value="Current Die Pool: Empty")
    die_pool_display = tk.Label(dice_frame, textvariable=die_pool_display_text, wraplength=200, justify="center", bg="#e0e0e0", fg="black")
    dice_result_text = tk.StringVar(value="Roll result here:")
    dice_result_display = tk.Label(dice_frame, textvariable=dice_result_text, width=30, justify="center", bg="#94c5dd", fg="black")
    roll_dice_button = tk.Button(dice_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, fg="black", bg="#94c5dd", text="Roll\nDice", font=(FONT_BUTTON), command=lambda: dice_result_text.set(roll_dice(die_pool)))
    ToolTip(roll_dice_button, "Click to roll")
    clear_die_pool_button = tk.Button(dice_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, fg="black", bg="#94c5dd", text="Clear\nDice Pool", font=(FONT_BUTTON), command=clear_die_pool)
    ToolTip(clear_die_pool_button, "Reset dice pool\nClear roll result")

    #Place the dice buttons in the Dice Frame
    dice_frame_label.grid(row=0, columnspan=2, padx=10, pady=10)
    roll_dice_button.grid(row=4, column=1, padx=10, pady=10)
    die_pool_display.grid(row=5, column=0, columnspan=2, padx=10, pady=10,)
    clear_die_pool_button.grid(row=6, column=0, columnspan=2, padx=10, pady=10)
    dice_result_display.grid(row=7, column=0, columnspan=2, padx=10, pady=10,)

    #Create Buttons, Tooltips, Binds and Grid Placment for all DICE
    dice_buttons = {}
    for i, die in enumerate(DICE_MAP):
        button = tk.Button(dice_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, fg="black", bg="#94c5dd", text=die, font=(FONT_BUTTON),) 
        ToolTip(button, TOOLTIP_DICE_BUTTON)
        for sequence, amount in BIND_ACTIONS:
            button.bind(sequence, lambda event, d=die, a=amount: update_die_pool(d, a),)
        row, column = divmod(i, 2)
        button.grid(row=row + 1, column=column, padx=10, pady=10)
        dice_buttons[die] = button

    #Initialize variables for character generation
    character_frame = tk.LabelFrame(window, text="Character Generation", labelanchor="n", font=(FONT_TITLE), width=400, height=700, padx=10, pady=30)
    character_frame.grid_propagate(False)
    character_frame.grid(row=1, column=2, padx=10, pady=10)
    character_frame.rowconfigure(0, weight=1)
    character_frame.rowconfigure(6, weight=1)
    backstory_frame = tk.LabelFrame(window, text="Backstory", labelanchor="n", font=(FONT_TITLE), width=400, height=700, padx=10, pady=30)
    backstory_frame.grid_propagate(False)
    backstory_frame.grid(row=1, column=3,padx=10, pady=10)
    backstory_frame.columnconfigure(0, weight=1)
    species_label = tk.Label(character_frame, text="Please enter species:", justify="center", bg="#94c5dd", font=FONT_BODY)
    species_label.grid(row=1, column=0, padx=10, pady=40)
    selected_species = tk.StringVar(value="human")
    species_entry = ttk.Combobox(character_frame, textvariable=selected_species, values=species_list, state="readonly", font=(FONT_BODY), width=15)
    species_entry.grid(row=1, column=1, padx=10, pady=40)
    species_result_text = tk.StringVar(value="Name Shows here:")
    species_result_label = tk.Label(character_frame, textvariable=species_result_text, font=FONT_BODY)
    species_result_label.grid(row=3, column=1, padx=10, pady=40)    
    benchmark_label = tk.Label(character_frame, text="Please enter minimum total for the sum of all stats:", bg="#94c5dd", justify="center", wraplength=130, font=FONT_BODY, width=15)
    benchmark_label.grid(row=4, column=0, padx=10, pady=40)
    stats_benchmark = tk.Spinbox(character_frame, from_=MIN_TOTAL, to_=MAX_TOTAL-20, increment=1, font=FONT_BODY, width=5)
    stats_benchmark.grid(row=4, column=1, padx=10, pady=40)
    stats_result_text = tk.StringVar(value="Stats show here:")
    stats_result_label = tk.Label(character_frame, textvariable=stats_result_text, anchor="w", justify="left", wraplength=250)
    stats_result_label.grid(row=5, column=1, padx=10, pady=40)    
    backstory_result_text = tk.StringVar(value="Backstory")
    backstory_result_label = tk.Label(backstory_frame, textvariable=backstory_result_text, wraplength=350, justify="left", anchor="w")
    backstory_result_label.grid(row=1, column=0, padx=10, pady=10)
    

    #Initialize button for Generating Characters
    generate_name_button = tk.Button(character_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Generate\nName", font=(FONT_BUTTON), command=lambda: species_result_text.set(create_name(species_entry)))
    ToolTip(generate_name_button, "Generates a random name from the selected species")
    generate_stats_button = tk.Button(character_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Generate\nAbility Scores", font=(FONT_BUTTON), command=lambda: stats_result_text.set(generate_stats(stats_benchmark)))
    ToolTip(generate_stats_button, "Rolls and displays stats(modifier)")    
    generate_backstory_button = tk.Button(backstory_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Generate\nBackstory", font=(FONT_BUTTON),command=lambda: create_backstory(window, species_entry, species_result_text, backstory_result_text))
    ToolTip(generate_backstory_button, "Uses AI to generate a 3 paragraph backstory")
    #Place buttons for Generating Characters
    generate_name_button.grid(row=3, column=0)
    generate_stats_button.grid(row=5, column=0)    
    generate_backstory_button.grid(row=0, column=0, pady=10)

    #Initialize button for DM Screen Tools
    add_names_button = tk.Button(toolbar_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Add\nCustom Names", font=FONT_BUTTON, command=lambda: open_add_names_dialog(window, on_success_callback=lambda: species_entry.config(values=species_list)))
    ToolTip(add_names_button, "Opens a window to add custom names")
    add_names_button.grid(row=0, column=0)
    initiative_tracker_button = tk.Button(toolbar_frame, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, bg="#94c5dd", text="Initiative\nTracker", font=FONT_BUTTON, command=open_initiative_tracker)
    ToolTip(initiative_tracker_button, "Opens a window to track initiative")
    initiative_tracker_button.grid(row=0, column=1)



    window.mainloop()


if __name__ == "__main__":
    main()
