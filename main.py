import dice
import tkinter as tk
from tkinter import ttk
from names import generate_name
from constants import MIN_TOTAL, MAX_TOTAL
from backstory import generate_backstory


def roll_d4(dice_count, dice_result_text):
    count = dice_count.get()
    results = dice.d4(count)
    if count == 1:
        dice_result_text.set(f"Roll ({count}d4): {results[0]}")
    else:
        dice_result_text.set(f"Roll ({count}d4): {results}\nTotal: {sum(results)}")

def roll_d6(dice_count, dice_result_text):
    count = dice_count.get()
    results = dice.d6(count)
    if count == 1:
        dice_result_text.set(f"Roll: {results[0]}")
    else:
        dice_result_text.set(f"Rolls: {results}\nTotal: {sum(results)}")

def roll_d8(dice_count, dice_result_text):
    count = dice_count.get()
    results = dice.d8(count)
    if count == 1:
        dice_result_text.set(f"Roll: {results[0]}")
    else:
        dice_result_text.set(f"Rolls: {results}\nTotal: {sum(results)}")

def roll_d10(dice_count, dice_result_text):
    count = dice_count.get()
    results = dice.d10(count)
    if count == 1:
        dice_result_text.set(f"Roll: {results[0]}")
    else:
        dice_result_text.set(f"Rolls: {results}\nTotal: {sum(results)}")

def roll_d12(dice_count, dice_result_text):
    count = dice_count.get()
    results = dice.d12(count)
    if count == 1:
        dice_result_text.set(f"Roll: {results[0]}")
    else:
        dice_result_text.set(f"Rolls: {results}\nTotal: {sum(results)}")

def roll_d20(dice_count, dice_result_text):
    count = dice_count.get()
    results = dice.d20(count)
    if count == 1:
        dice_result_text.set(f"Roll: {results[0]}")
    else:
        dice_result_text.set(f"Rolls: {results}\nTotal: {sum(results)}")

def roll_d100(dice_count, dice_result_text):
    count = dice_count.get()
    results = dice.d100(count)
    if count == 1:
        dice_result_text.set(f"Roll: {results[0]}")
    else:
        dice_result_text.set(f"Rolls: {results}\nTotal: {sum(results)}")

def create_name(species_entry, species_result_label):
    species = species_entry.get().strip().lower()
    full_name = generate_name(species)
    species_result_label.config(text=full_name)

def generate_stats(stats_benchmark, stats_result_label):
    try:
        benchmark = int(stats_benchmark.get())
        results = dice.roll_ability_scores(benchmark)
    except ValueError as error:
        stats_result_label.config(text=f"Error: {error}")
        return
    formatted_results = "\n".join(f"{stat.upper()}: {value}" for stat, value in results.items())
    stats_result_label.config(text=formatted_results)

def create_backstory(species_entry, species_result_label, backstory_result_label):
    name = species_result_label.cget("text")
    species = species_entry.get().strip() or "character"
    if not name:
        backstory_result_label.config(text="Please generate a name first!")
        return
    
    backstory_result_label.config(text="Generating backstory, please wait...")
    backstory_result_label.update()
    
    story = generate_backstory(name, species) 
    backstory_result_label.config(text=story)









def main():
    #Configure Window using Tk. 
    window = tk.Tk()
    window.title("DM Tool")
    window.geometry("1080x800")
    window.configure(bg="#2d425b")

    #Initialize variables for the dice frame all the dice buttons and results will go to. 
    dice_frame = tk.Frame(window, padx=10, pady=30)
    dice_frame.grid(row=0, column=0, padx=10, pady=10)
    dice_result_text = tk.StringVar(value="Roll result here:")
    dice_result_display = tk.Label(dice_frame, textvariable=dice_result_text, width=30, height=3, justify="center", bg="#94c5dd", fg="black")
    d4_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d4s", font=("evogria", 25, "bold"), command=lambda: roll_d4(dice_count, dice_result_text))    
    d6_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d6s", font=("evogria", 25, "bold"), command=lambda: roll_d6(dice_count, dice_result_text))    
    d8_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d8s", font=("evogria", 25, "bold"), command=lambda: roll_d8(dice_count, dice_result_text))    
    d10_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d10s", font=("evogria", 25, "bold"), command=lambda: roll_d10(dice_count, dice_result_text))    
    d12_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d12s", font=("evogria", 25, "bold"), command=lambda: roll_d12(dice_count, dice_result_text))    
    d20_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d20s", font=("evogria", 25, "bold"), command=lambda: roll_d20(dice_count, dice_result_text))    
    d100_button = tk.Button(dice_frame, width=20, height=3, fg="black", bg="#94c5dd", text="ROLL d100s", font=("evogria", 25, "bold"), command=lambda: roll_d100(dice_count, dice_result_text))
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

    #Initialize variables for name generation
    character_frame = tk.Frame(window, padx=10, pady=30)
    character_frame.grid(row=0, column=1, padx=10, pady=10)
    species_label = tk.Label(character_frame, text="Please enter species:", bg="#94c5dd")
    species_label.grid(row=0, column=0, padx=10, pady=10)
    species_entry = tk.Entry(character_frame)
    species_entry.grid(row=0, column=1)
    species_result_label = tk.Label(character_frame, text="")
    species_result_label.grid(row=2, column=1)
    benchmark_label = tk.Label(character_frame, text="Please enter minimum total for the sum of all stats:", bg="#94c5dd", justify="center", wraplength=130)
    benchmark_label.grid(row=3, column=0, padx=10, pady=10)
    stats_benchmark = tk.Spinbox(character_frame, from_=MIN_TOTAL, to_=MAX_TOTAL, increment=1)
    stats_benchmark.grid(row=3, column=1)
    stats_result_label = tk.Label(character_frame, text="", anchor="w", justify="left", wraplength=250)
    stats_result_label.grid(row=4, column=1)
    backstory_result_label = tk.Label(character_frame, text="", wraplength=400, justify="left", anchor="w")
    backstory_result_label.grid(row=6, column=0, columnspan=2, padx=10, pady=10)

    #Initialize button for Generating Characters
    generate_name_button = tk.Button(character_frame, width=20, height=3, bg="#94c5dd", text="Generate Name", font=("evogria", 25, "bold"), command=lambda: create_name(species_entry, species_result_label))
    generate_stats_button = tk.Button(character_frame, width=20, height=3, bg="#94c5dd", text="Generate Ability Scores", font=("evoria", 25, "bold"), command=lambda: generate_stats(stats_benchmark, stats_result_label))
    generate_backstory_button = tk.Button(character_frame, width=20, height=3, bg="#94c5dd", text="Generate Backstory", font=("evoria", 25, "bold"),command=lambda: create_backstory(species_entry, species_result_label, backstory_result_label))
    #Place buttons for Generating Characters
    generate_name_button.grid(row=2, column=0)
    generate_stats_button.grid(row=4, column=0)
    generate_backstory_button.grid(row=5, column=0, columnspan=2)


    window.mainloop()


if __name__ == "__main__":
    main()
