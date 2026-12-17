import dice
from names import generate_name
from backstory import generate_backstory
from openai import AuthenticationError

#Helper function for rolling all the different dice and return a result that the label can be updated with. 
def roll_dice(die_func, count, die_name):
    results = die_func(count)
    if count == 1:
        return f"Roll ({count}{die_name}): {results[0]}"
    return f"Roll ({count}{die_name}): {results}\nTotal: {sum(results)}"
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
