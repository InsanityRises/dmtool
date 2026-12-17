import dice
import tkinter as tk
from tkinter import ttk
from constants import MIN_TOTAL, MAX_TOTAL
from helper import *
from names import species_list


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

    #Initialize variables for the dice frame all the dice buttons and results will go to. 
    dice_frame = tk.Frame(window, width=400, height=600, padx=10, pady=30)
    dice_frame.grid_propagate(False)
    dice_frame.grid(row=1, column=1, padx=10, pady=10)
    dice_result_text = tk.StringVar(value="Roll result here:")
    dice_result_display = tk.Label(dice_frame, textvariable=dice_result_text, width=30, height=3, justify="center", bg="#94c5dd", fg="black")
    d4_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d4s", font=("evogria", 25, "bold"), command=lambda: dice_result_text.set(roll_dice(dice.d4, dice_count.get(), "d4")))    
    d6_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d6s", font=("evogria", 25, "bold"), command=lambda: dice_result_text.set(roll_dice(dice.d6, dice_count.get(), "d6")))    
    d8_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d8s", font=("evogria", 25, "bold"), command=lambda: dice_result_text.set(roll_dice(dice.d8, dice_count.get(), "d8")))    
    d10_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d10s", font=("evogria", 25, "bold"), command=lambda: dice_result_text.set(roll_dice(dice.d10, dice_count.get(), "d10")))    
    d12_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d12s", font=("evogria", 25, "bold"), command=lambda: dice_result_text.set(roll_dice(dice.d12, dice_count.get(), "d12")))    
    d20_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d20s", font=("evogria", 25, "bold"), command=lambda: dice_result_text.set(roll_dice(dice.d20, dice_count.get(), "d20")))    
    d100_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d100s", font=("evogria", 25, "bold"), command=lambda: dice_result_text.set(roll_dice(dice.d100, dice_count.get(), "d100")))
    dice_count = tk.IntVar(value=1)
    count_box = tk.Spinbox(dice_frame, from_=1, to=10, textvariable=dice_count, width=5)
    count_label = tk.Label(dice_frame, text="Number of dice:")
    #Place the dice buttons in the Dice Frame
    d4_button.grid(row=0, column=0, padx=10, pady=10)
    d6_button.grid(row=0, column=1, padx=10, pady=10)
    d8_button.grid(row=1, column=0, padx=10, pady=10)
    d10_button.grid(row=1, column=1, padx=10, pady=10)
    d12_button.grid(row=2, column=0, padx=10, pady=10)
    d20_button.grid(row=2, column=1, padx=10, pady=10)
    d100_button.grid(row=3, column=0, columnspan=2, padx=10, pady=10)
    count_label.grid(row=5,column=0, padx=10, pady=10, sticky="e")
    count_box.grid(row=5, column=1, padx=10, pady=10)
    dice_result_display.grid(row=4, column=0, columnspan=2, padx=5, pady=10, sticky="ew")

    #Initialize variables for character generation
    character_frame = tk.Frame(window, width=400, height=600, padx=10, pady=30)
    character_frame.grid_propagate(False)
    character_frame.grid(row=1, column=2, padx=10, pady=10)
    character_frame.rowconfigure(0, weight=1)
    character_frame.rowconfigure(6, weight=1)
    backstory_frame = tk.Frame(window, width=400, height=600, padx=10, pady=30)
    backstory_frame.grid_propagate(False)
    backstory_frame.grid(row=1, column=3,padx=10, pady=10)
    backstory_frame.columnconfigure(0, weight=1)
    species_label = tk.Label(character_frame, text="Please enter species:", justify="center", bg="#94c5dd")
    species_label.grid(row=1, column=0, padx=10, pady=40)
    selected_species = tk.StringVar(value="human")
    species_entry = ttk.Combobox(character_frame, textvariable=selected_species, values=species_list, state="readonly")
    species_entry.grid(row=1, column=1, padx=10, pady=40)
    species_result_text = tk.StringVar(value="Name Shows here:")
    species_result_label = tk.Label(character_frame, textvariable=species_result_text)
    species_result_label.grid(row=3, column=1, padx=10, pady=40)    
    benchmark_label = tk.Label(character_frame, text="Please enter minimum total for the sum of all stats:", bg="#94c5dd", justify="center", wraplength=130)
    benchmark_label.grid(row=4, column=0, padx=10, pady=40)
    stats_benchmark = tk.Spinbox(character_frame, from_=MIN_TOTAL, to_=MAX_TOTAL, increment=1)
    stats_benchmark.grid(row=4, column=1, padx=10, pady=40)
    stats_result_text = tk.StringVar(value="Stats show here:")
    stats_result_label = tk.Label(character_frame, textvariable=stats_result_text, anchor="w", justify="left", wraplength=250)
    stats_result_label.grid(row=5, column=1, padx=10, pady=40)
    backstory_result_text = tk.StringVar(value="Backstory")
    backstory_result_label = tk.Label(backstory_frame, textvariable=backstory_result_text, wraplength=350, justify="left", anchor="w")
    backstory_result_label.grid(row=1, column=0, padx=10, pady=10)

    #Initialize button for Generating Characters
    generate_name_button = tk.Button(character_frame, width=20, height=3, bg="#94c5dd", text="Generate Name", font=("evogria", 25, "bold"), command=lambda: species_result_text.set(create_name(species_entry)))
    generate_stats_button = tk.Button(character_frame, width=20, height=3, bg="#94c5dd", text="Generate Ability Scores", font=("evoria", 25, "bold"), command=lambda: stats_result_text.set(generate_stats(stats_benchmark)))
    generate_backstory_button = tk.Button(backstory_frame, width=20, height=3, bg="#94c5dd", text="Generate Backstory", font=("evoria", 25, "bold"),command=lambda: create_backstory(window, species_entry, species_result_text, backstory_result_text))
    #Place buttons for Generating Characters
    generate_name_button.grid(row=3, column=0)
    generate_stats_button.grid(row=5, column=0)
    generate_backstory_button.grid(row=0, column=0, pady=10)


    window.mainloop()


if __name__ == "__main__":
    main()
