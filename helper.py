import dice
from names import generate_name
from backstory import generate_backstory
from openai import AuthenticationError
import tkinter as tk
from tkinter import ttk

#Dice_Map in helper to avoid circular import in constants
DICE_MAP = {
    "d4": dice.d4,
    "d6": dice.d6,
    "d8": dice.d8,
    "d10": dice.d10,
    "d12": dice.d12,
    "d20": dice.d20,
    "d100": dice.d100,
}

#Helper function for rolling all the different dice and return a result that the label can be updated with.
def roll_dice(die_pool):
    if not any(die_pool.values()):
        return "Dice pool is empty!"
    output_lines = []
    grand_total = 0
    for die_name, count in die_pool.items():
        if count > 0:
            die_func = DICE_MAP[die_name]
            results = die_func(count)
            grand_total += sum(results)
            output_lines.append(f"Roll ({count}{die_name}): {results}")  #Need a wordwrap
    output_lines.append(f"Total: {grand_total}")
    return "\n".join(output_lines)

def format_die_pool(dice_pool: dict[str, int]) -> str:
    active_dice = [f"{count}{die}" for die, count in dice_pool.items() if count > 0]
    
    if not active_dice:
        return "Current Die Pool: Empty"
    
    return f"Current Die Pool: {', '.join(active_dice)}"

#Helper function for generating a character's name. 
def create_name(species_entry):
    species = species_entry.get().strip().lower()
    full_name = generate_name(species)
    return full_name

#Helper function for generating stats. 
def generate_stats(stats_benchmark):
    try:
        benchmark = int(stats_benchmark.get())
        results = dice.roll_ability_scores(benchmark)
    except ValueError as error:
        return f"Error: {error}"

    def format_mod(val):
        mod = (val - 10) // 2
        return f"+{mod}" if mod >= 0 else f"{mod}"

    formatted_results = "\n".join(
        f"{stat.upper()}: {value} ({format_mod(value)})" 
        for stat, value in results.items()
    )
    return formatted_results

def create_backstory(window, species_entry, species_result_text, backstory_result_text):
    name = species_result_text.get()
    species = species_entry.get().strip() or "character"
    # Check if empty or still the default placeholder
    if not name or name == "Name Shows here:":
        backstory_result_text.set("Please generate a name first!")
        return
    
    backstory_result_text.set("Generating backstory, please wait...")
    window.update()

    try:
        story = generate_backstory(name, species) 
        backstory_result_text.set(story)
    except AuthenticationError:
        backstory_result_text.set("Error: Invalid API Key.\nPlease check your .env file.")
    except RuntimeError as e:
        backstory_result_text.set(f"Error: {e}")
    except Exception as e:
        backstory_result_text.set(f"Unexpected Error: {e}")

def make_scrollable(parent, min_width=300):
    canvas = tk.Canvas(parent, highlightthickness=0, height=1)
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    h_scrollbar = ttk.Scrollbar(parent, orient="horizontal", command=canvas.xview)
    inner = tk.Frame(canvas)
    canvas_window = canvas.create_window((0, 0), window=inner, anchor="nw")
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(canvas_window, width=max(e.width, min_width)))
    canvas.configure(yscrollcommand=scrollbar.set, xscrollcommand=h_scrollbar.set)

    #scrollbar.pack(side="right", fill="y")
    #canvas.pack(side="left", fill="both", expand=True)
    parent.grid_columnconfigure(0, weight=1)
    parent.grid_columnconfigure(1, weight=0)
    parent.grid_rowconfigure(0, weight=1)
    parent.grid_rowconfigure(1, weight=0)

    canvas.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")
    h_scrollbar.grid(row=1, column=0, sticky="ew")
    return inner

def place_window(window, width, height, anchor=None):
    x, y = 100, 100
    if anchor is not None:
        anchor.update_idletasks()
        x = anchor.winfo_rootx() + anchor.winfo_width() + 10
        y = anchor.winfo_rooty()
    x = max(0, min(x, window.winfo_screenwidth() - width))
    y = max(0, min(y, window.winfo_screenheight() - height))
    window.geometry(f"{width}x{height}+{x}+{y}")
    
    