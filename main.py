import dice
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk
from constants import MIN_TOTAL, MAX_TOTAL, FONT_BODY, FONT_BUTTON, FONT_HEADER, FONT_TITLE, TOOLTIP_DICE_BUTTON
from helper import *
from names import species_list, add_custom_names
import sys
from menu_bar import create_menu
from tooltip import ToolTip



def main():
    #Configure Window using Tk. 
    window = tk.Tk()
    window.title("DM Tool")
    window.geometry("1280x720")
    window.configure(bg="#2d425b")
    window.columnconfigure(0, weight=1)
    window.columnconfigure(4, weight=1)
    window.rowconfigure(0, weight=1)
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

    #Allow users to add custom names to be in the name generation list
    def open_add_names_popup():
        popup = tk.Toplevel(window)
        popup.title("Add Custom Names")
        width = 320
        height = 280
        window.update_idletasks()
        x = window.winfo_rootx() + (window.winfo_width() // 2) - (width // 2)
        y = window.winfo_rooty() + (window.winfo_height() // 2) - (height // 2)
        popup.geometry(f"{width}x{height}+{x}+{y}")
        popup.resizable(False, False)
        #Prevent user from interacting with main window while popup is open
        popup.grab_set()
        #Form Labels and Entries
        tk.Label(popup, text="Species (Required):").grid(row=0, column=0, padx=10, pady=5, sticky="e")
        popup_species_entry = tk.Entry(popup, width=20)
        popup_species_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(popup, text="Given Name:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        popup_given_entry = tk.Entry(popup, width=20)
        popup_given_entry.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(popup, text="Last Name:").grid(row=2, column=0, padx=10, pady=5, sticky="e")
        popup_last_entry = tk.Entry(popup, width=20)
        popup_last_entry.grid(row=2, column=1, padx=10, pady=5)

        tk.Label(popup, text="Last Name Prefix:").grid(row=3, column=0, padx=10, pady=5, sticky="e")
        popup_prefix_entry = tk.Entry(popup, width=20)
        popup_prefix_entry.grid(row=3, column=1, padx=10, pady=5)

        tk.Label(popup, text="Last Name Suffix:").grid(row=4, column=0, padx=10, pady=5, sticky="e")
        popup_suffix_entry = tk.Entry(popup, width=20)
        popup_suffix_entry.grid(row=4, column=1, padx=10, pady=5)
        # Status / Error label if species is missing
        popup_status_label = tk.Label(popup, text="", fg="red")
        popup_status_label.grid(row=5, column=0, columnspan=2, pady=5)

        def on_submit():
            species_val = popup_species_entry.get().strip()
            #Validation: Species is required!
            if not species_val:
                popup_status_label.config(text="Species name is required!")
                return

            #Get Optional Values (pass None if blank)
            given_val = popup_given_entry.get().strip() or None
            last_val = popup_last_entry.get().strip() or None
            prefix_val = popup_prefix_entry.get().strip() or None
            suffix_val = popup_suffix_entry.get().strip() or None

            #Check if it's a new species to add
            is_new_species = species_val not in species_list

            if is_new_species:
                has_given = bool(given_val)
                has_last = bool(last_val)
                has_compound = bool(prefix_val and suffix_val)

                if not has_given:
                    popup_status_label.config(text="New species requires a Given Name!")
                    return

                if not (has_last or has_compound):
                    popup_status_label.config(text="New species requires a Last Name OR Prefix & Suffix!")
                    return

            #Call backend functions
            add_custom_names(species=species_val, given_name=given_val, last_name=last_val, prefix=prefix_val, suffix=suffix_val)
            #Update Species list
            species_entry["values"] = species_list
            #Close popup window
            popup.destroy()
        #Create Frame
        popup_btn_frame = tk.Frame(popup)
        popup_btn_frame.grid(row=6, column=0, columnspan=2, pady=10)
        tk.Button(popup_btn_frame, text="Save", width=10, command=on_submit).pack(side="left", padx=5)
        tk.Button(popup_btn_frame, text="Cancel", width=10, command=popup.destroy).pack(side="left", padx=5)

    #Initialize right_click to account for OS differences.
    RIGHT_CLICK = "<Button-2>" if sys.platform == "darwin" else "<Button-3>"
    SHIFT_RIGHT_CLICK = "<Shift-Button-2>" if sys.platform == "darwin" else "<Shift-Button-3>"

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
    d4_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="d4", font=(FONT_BUTTON))
    ToolTip(d4_button, TOOLTIP_DICE_BUTTON)
    d6_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="d6", font=(FONT_BUTTON))
    ToolTip(d6_button, TOOLTIP_DICE_BUTTON)
    d8_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="d8", font=(FONT_BUTTON))
    ToolTip(d8_button, TOOLTIP_DICE_BUTTON)
    d10_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="d10", font=(FONT_BUTTON))
    ToolTip(d10_button, TOOLTIP_DICE_BUTTON)
    d12_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="d12", font=(FONT_BUTTON))
    ToolTip(d12_button, TOOLTIP_DICE_BUTTON)
    d20_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="d20", font=(FONT_BUTTON))
    ToolTip(d20_button, TOOLTIP_DICE_BUTTON)
    d100_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="d100", font=(FONT_BUTTON))
    ToolTip(d100_button, TOOLTIP_DICE_BUTTON)
    roll_dice_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="Roll\nDice", font=(FONT_BUTTON), command=lambda: dice_result_text.set(roll_dice(die_pool)))
    ToolTip(roll_dice_button, "Click to roll")
    clear_die_pool_button = tk.Button(dice_frame, width=15, height=3, fg="black", bg="#94c5dd", text="Clear\nDice Pool", font=(FONT_BUTTON), command=clear_die_pool)
    ToolTip(clear_die_pool_button, "Reset dice pool")
    #Bind button functions
    d4_button.bind("<Button-1>", lambda event: update_die_pool("d4", 1))        # Left-click: +1
    d4_button.bind(RIGHT_CLICK, lambda event: update_die_pool("d4", -1))       # Right-click: -1
    d4_button.bind("<Shift-Button-1>", lambda event: update_die_pool("d4", 5))  # Shift+Left: +5
    d4_button.bind(SHIFT_RIGHT_CLICK, lambda event: update_die_pool("d4", -5)) # Shift+Right: -5
    d6_button.bind("<Button-1>", lambda event: update_die_pool("d6", 1))        # Left-click: +1
    d6_button.bind(RIGHT_CLICK, lambda event: update_die_pool("d6", -1))       # Right-click: -1
    d6_button.bind("<Shift-Button-1>", lambda event: update_die_pool("d6", 5))  # Shift+Left: +5
    d6_button.bind(SHIFT_RIGHT_CLICK, lambda event: update_die_pool("d6", -5)) # Shift+Right: -5
    d8_button.bind("<Button-1>", lambda event: update_die_pool("d8", 1))        # Left-click: +1
    d8_button.bind(RIGHT_CLICK, lambda event: update_die_pool("d8", -1))       # Right-click: -1
    d8_button.bind("<Shift-Button-1>", lambda event: update_die_pool("d8", 5))  # Shift+Left: +5
    d8_button.bind(SHIFT_RIGHT_CLICK, lambda event: update_die_pool("d8", -5)) # Shift+Right: -5
    d10_button.bind("<Button-1>", lambda event: update_die_pool("d10", 1))        # Left-click: +1
    d10_button.bind(RIGHT_CLICK, lambda event: update_die_pool("d10", -1))       # Right-click: -1
    d10_button.bind("<Shift-Button-1>", lambda event: update_die_pool("d10", 5))  # Shift+Left: +5
    d10_button.bind(SHIFT_RIGHT_CLICK, lambda event: update_die_pool("d10", -5)) # Shift+Right: -5
    d12_button.bind("<Button-1>", lambda event: update_die_pool("d12", 1))        # Left-click: +1
    d12_button.bind(RIGHT_CLICK, lambda event: update_die_pool("d12", -1))       # Right-click: -1
    d12_button.bind("<Shift-Button-1>", lambda event: update_die_pool("d12", 5))  # Shift+Left: +5
    d12_button.bind(SHIFT_RIGHT_CLICK, lambda event: update_die_pool("d12", -5)) # Shift+Right: -5
    d20_button.bind("<Button-1>", lambda event: update_die_pool("d20", 1))        # Left-click: +1
    d20_button.bind(RIGHT_CLICK, lambda event: update_die_pool("d20", -1))       # Right-click: -1
    d20_button.bind("<Shift-Button-1>", lambda event: update_die_pool("d20", 5))  # Shift+Left: +5
    d20_button.bind(SHIFT_RIGHT_CLICK, lambda event: update_die_pool("d20", -5)) # Shift+Right: -5
    d100_button.bind("<Button-1>", lambda event: update_die_pool("d100", 1))        # Left-click: +1
    d100_button.bind(RIGHT_CLICK, lambda event: update_die_pool("d100", -1))       # Right-click: -1
    d100_button.bind("<Shift-Button-1>", lambda event: update_die_pool("d100", 5))  # Shift+Left: +5
    d100_button.bind(SHIFT_RIGHT_CLICK, lambda event: update_die_pool("d100", -5)) # Shift+Right: -5
    #Place the dice buttons in the Dice Frame
    dice_frame_label.grid(row=0, columnspan=2, padx=10, pady=10)
    d4_button.grid(row=1, column=0, padx=10, pady=10)
    d6_button.grid(row=1, column=1, padx=10, pady=10)
    d8_button.grid(row=2, column=0, padx=10, pady=10)
    d10_button.grid(row=2, column=1, padx=10, pady=10)
    d12_button.grid(row=3, column=0, padx=10, pady=10)
    d20_button.grid(row=3, column=1, padx=10, pady=10)
    d100_button.grid(row=4, column=0, padx=10, pady=10)
    roll_dice_button.grid(row=4, column=1, padx=10, pady=10)
    die_pool_display.grid(row=5, column=0, columnspan=2, padx=10, pady=10,)
    clear_die_pool_button.grid(row=6, column=0, columnspan=2, padx=10, pady=10)
    dice_result_display.grid(row=7, column=0, columnspan=2, padx=10, pady=10,)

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
    generate_name_button = tk.Button(character_frame, width=15, height=3, bg="#94c5dd", text="Generate\nName", font=(FONT_BUTTON), command=lambda: species_result_text.set(create_name(species_entry)))
    ToolTip(generate_name_button, "Generates a random name from the selected species")
    generate_stats_button = tk.Button(character_frame, width=15, height=3, bg="#94c5dd", text="Generate\nAbility Scores", font=(FONT_BUTTON), command=lambda: stats_result_text.set(generate_stats(stats_benchmark)))
    ToolTip(generate_stats_button, "Rolls and displays stats(modifier)")
    add_names_button = tk.Button(character_frame, text="Add Custom Names", command=open_add_names_popup, font=FONT_BUTTON, bg="#94c5dd", fg="black")
    ToolTip(add_names_button, "Opens a window to add custom names")
    generate_backstory_button = tk.Button(backstory_frame, width=15, height=3, bg="#94c5dd", text="Generate Backstory", font=(FONT_BUTTON),command=lambda: create_backstory(window, species_entry, species_result_text, backstory_result_text))
    ToolTip(generate_backstory_button, "Uses AI to generate a 3 paragraph backstory")
    #Place buttons for Generating Characters
    generate_name_button.grid(row=3, column=0)
    generate_stats_button.grid(row=5, column=0)
    add_names_button.grid(row=6, column=0, columnspan=2)
    generate_backstory_button.grid(row=0, column=0, pady=10)



    window.mainloop()


if __name__ == "__main__":
    main()
