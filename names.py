import random
import json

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
    special_case_num = random.randint(1, 1000)
    if special_case_num == 1000:
        parent_name = random.choice(species_data["given_names"])
        
        if random.randint(0, 1) == 0:
            # Prefix: e.g. "Fitz", "Mc", "O'"
            prefix = random.choice(special_last_prefix)
            last_name = prefix.capitalize() + parent_name.capitalize()
        else:
            # Suffix: e.g. "son", "dottir"
            suffix = random.choice(special_last_suffix)
            last_name = parent_name.capitalize() + suffix.lower()
            
        return f"{first_name.capitalize()} {last_name}"

    # Normal case: check if species uses compound prefix/suffix (Elf/Dwarf/Halfling/Orc) or a flat list (Human)
    if "prefixes" in species_data:
        prefix = random.choice(species_data["prefixes"])
        suffix = random.choice(species_data["suffixes"])
        last_name = prefix.capitalize() + suffix.lower()
    else:
        last_name = random.choice(species_data["last_names"]).capitalize()

    return f"{first_name.capitalize()} {last_name}"