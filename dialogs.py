import tkinter as tk
from names import species_list, add_custom_names
from constants import BUTTON_WIDTH

#Allow users to add custom names to be in the name generation list
def open_add_names_dialog(parent_window, on_success_callback=None):
    popup = tk.Toplevel(parent_window)
    popup.title("Add Custom Names")
    width = 320
    height = 280
    parent_window.update_idletasks()
    x = parent_window.winfo_rootx() + (parent_window.winfo_width() // 2) - (width // 2)
    y = parent_window.winfo_rooty() + (parent_window.winfo_height() // 2) - (height // 2)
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
                popup_status_label.config(text="New species requires a \nLast Name OR Prefix & Suffix!")
                return

        #Call backend functions
        add_custom_names(species=species_val, given_name=given_val, last_name=last_val, prefix=prefix_val, suffix=suffix_val)
        #Update Species list
        if on_success_callback:
            on_success_callback()
        #Close popup window
        popup.destroy()
    #Create Frame
    popup_btn_frame = tk.Frame(popup)
    popup_btn_frame.grid(row=6, column=0, columnspan=2, pady=10)
    tk.Button(popup_btn_frame, text="Save", width=BUTTON_WIDTH, command=on_submit).pack(side="left", padx=5)
    tk.Button(popup_btn_frame, text="Cancel", width=BUTTON_WIDTH, command=popup.destroy).pack(side="left", padx=5)
