import random
import json
import re
import textwrap

with open("names.json", "r", encoding="utf-8") as file:
    data = json.load(file)
species_list = [s for s in data["species"].keys() if s != "special"]

special_last_prefix = data["species"]["special"]["prefixes"]
special_last_suffix = data["species"]["special"]["suffixes"]


def generate_name(species):
    species = species.strip().lower()
    if species not in species_list:
        species = "human"

    species_data = data["species"][species]
    first_name = random.choice(species_data["given_names"])

    # 1-in-1000 Patron/Matronymic or Royal special case
    special_case_num = random.randint(1, 100)
    if special_case_num > 95:
        parent_name = random.choice(species_data["given_names"])
        
        if random.randint(0, 1) == 0:
            # Prefix: e.g. "Fitz", "Mc", "O'"
            prefix = random.choice(special_last_prefix)
            last_name = prefix.capitalize() + parent_name.capitalize()
        else:
            # Suffix: e.g. "son", "dottir"
            suffix = random.choice(special_last_suffix)
            last_name = parent_name.capitalize() + suffix.lower()
            
        return f"{first_name.capitalize()}\n{last_name}"

    # Normal case: check if species uses compound prefix/suffix (Elf/Dwarf/Halfling/Orc) or a flat list (Human)
    has_compound = bool(species_data.get("prefixes") and species_data.get("suffixes"))
    has_flat = bool(species_data.get("last_names"))

    if has_compound:
        prefix = random.choice(species_data["prefixes"])
        suffix = random.choice(species_data["suffixes"])
        last_name = prefix.capitalize() + suffix.lower()
    else:
        last_name = random.choice(species_data["last_names"]).capitalize()

    return f"{first_name.capitalize()}\n{last_name}"

def add_custom_names(species, given_name=None, last_name=None, prefix=None, suffix=None):
    global species_list
    species_key = species.strip().lower()
    if species_key not in data["species"]:
        data["species"][species_key] = {"given_names": [], "last_names": [], "prefixes": [], "suffixes": []}
    
    add_if_unique(given_name, data["species"][species_key]["given_names"])   
    add_if_unique(last_name, data["species"][species_key]["last_names"])   
    add_if_unique(prefix, data["species"][species_key]["prefixes"])
    add_if_unique(suffix, data["species"][species_key]["suffixes"])

    # 1. Alphabetize inner name lists & categories, and alphabetize species keys
    sorted_species = {}
    for s_key in sorted(data["species"].keys()):
        s_data = data["species"][s_key]
        sorted_categories = {}
        for cat_key in sorted(s_data.keys()):
            names = s_data[cat_key]
            sorted_categories[cat_key] = sorted(names) if isinstance(names, list) else names
        sorted_species[s_key] = sorted_categories

    data["species"] = sorted_species

    # 2. Update the in-memory species list (alphabetized, omitting 'special')
    species_list.clear()
    species_list.extend([s for s in sorted_species.keys() if s != "special"])

    # 3. Write sorted, formatted data back to file
    write_wrapped_json(data, "names.json")


def add_if_unique(name, target_list):
    if name:
        cleaned_name = name.strip().lower()
        if cleaned_name and cleaned_name not in target_list:
            target_list.append(cleaned_name)
    
def write_wrapped_json(data, filepath, max_width=200):
    raw_json = json.dumps(data, indent=4, ensure_ascii=False)

    def wrap_list(match):
        content = match.group(1).strip()
        #If the llist is empty, keep it as []
        if not content:
            return "[]"

        #Collapse all inner whitespace into clean comma-separated items
        items_str = " ".join(content.split())

        #If the entire list fits on one line within max_width, keep it on one line
        if len(items_str) <= max_width:
            return f"[{items_str}]"

        #Otherwise wrap items at max_width with nice indentation
        #12 spaces matches standard JSON depth inside species/keys
        wrapped = textwrap.fill(items_str, width=max_width, initial_indent="               ", subsequent_indent="               ")
        return f"[\n{wrapped}\n]"
    # Regex matches any list of strings/numbers/booleans (no nested dicts/lists)
    wrapped_json = re.sub(r'\[\s*([^\[\]\{\}]*?)\s*\]', wrap_list, raw_json)
    with open(filepath, "w", encoding="utf-8") as file:
        file.write(wrapped_json)
