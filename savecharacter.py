from tkinter import filedialog, messagebox
from constants import CHAR_DIR

try:
    CHAR_DIR.mkdir(exist_ok=True)
except OSError:
    pass

def save_character(name, species, backstory=None, stats=None):
    md_name = f"# {name}"
    md_species = f"**Species:** {species}"
    if not stats:
        if not backstory:
            text = f"NAME: {name}\n\nSPECIES: {species}"
            md = f"{md_name}\n\n{md_species}"
        else:
            md_backstory = f"## Backstory\n{backstory}"       
            text = f"NAME: {name}\n\nSPECIES: {species}\n\nBACKSTORY:\n{backstory}"
            md = f"{md_name}\n\n{md_species}\n\n{md_backstory}"
    else:
        if not backstory:
            text = f"NAME: {name}\n\nSPECIES: {species}\n\nSTATS:\n{stats}"
            md_stats = f"## Ability Scores\n{stats}"
            md = f"{md_name}\n\n{md_species}\n\n{md_stats}"
        else:
            text = f"NAME: {name}\n\nSPECIES: {species}\n\nSTATS:\n{stats}\n\nBACKSTORY:\n{backstory}"
            md_backstory = f"## Backstory\n{backstory}" 
            md_stats = f"## Ability Scores\n{stats}"
            md = f"{md_name}\n\n{md_species}\n\n{md_stats}\n\n{md_backstory}"
    file_path = filedialog.asksaveasfilename(initialfile=name, initialdir=str(CHAR_DIR), filetypes=[("Text Files", "*.txt"), ("Markdown Files", "*.md")])
    if not file_path:
        return
    if file_path.lower().endswith(".md"):
        content = md
    else:
        content = text
    try:
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(content)
    except OSError as error:
        messagebox.showerror("Save Failed", f"Could not save character:\n{error}")
    else:
        messagebox.showinfo("Character Saved", f"{name} was saved successfully!")