import random
import json

with open("names.json", "r", encoding="utf-8") as file:
    data = json.load(file)

dwarf_last_prefix = data["species"]["dwarf"]["prefixes"]
dwarf_last_suffix = data["species"]["dwarf"]["suffixes"]
elf_last_prefix = data["species"]["elf"]["prefixes"]
elf_last_suffix = data["species"]["elf"]["suffixes"]
special_last_prefix = data["species"]["special"]["prefixes"]
special_last_suffix = data["species"]["special"]["suffixes"]
given_name = data["given_name"]
other_last_name = data["species"]["other"]["last_names"]



def generate_name(species):
    special_case_num = random.randint(1,1000)
    first_name = random.choice(given_name)
    if special_case_num == 1000:
        special_case_num = random.randint(0, 1)
        parent_name = random.choice(given_name)
        if special_case_num == 0:
            prefix = random.choice(special_last_prefix)
            last_name = prefix.capitalize() + parent_name.capitalize()
            full_name = f"{first_name.capitalize()} {last_name}"
            return full_name
        else:
            last_name = parent_name + random.choice(special_last_suffix)
    elif species == "dwarf":
        last_name = random.choice(dwarf_last_prefix) + random.choice(dwarf_last_suffix)
    elif species == "elf":
        last_name = random.choice(elf_last_prefix) + random.choice(elf_last_suffix)
    else:
        last_name = random.choice(other_last_name)
    full_name = f"{first_name.capitalize()} {last_name.capitalize()}"
    return full_name