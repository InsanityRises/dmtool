import tkinter as tk
from tkinter import scrolledtext
from constants import CONTROLS_AND_SHORTCUTS

#Configure Popups for Help Menu.
def open_controls_popup(window):   
    commands = tk.Toplevel(window)
    commands.title("Commands and Shortcuts")
    width = 480
    height = 360
    window.update_idletasks()
    x = window.winfo_rootx() + (window.winfo_width() // 2) - (width // 2)
    y = window.winfo_rooty() + (window.winfo_height() // 2) - (height // 2)
    commands.geometry(f"{width}x{height}+{x}+{y}")
    commands.resizable(False, False)
    #Lock main window until popup is closed
    commands.grab_set()
    text_area = scrolledtext.ScrolledText(commands, wrap=tk.WORD, width=50, height=18)
    text_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)    
    text_area.insert(tk.END, CONTROLS_AND_SHORTCUTS)
    text_area.config(state=tk.DISABLED)


#Create the menu
def create_menu(window: tk.Tk):
    #Create top_level Menu
    menu_bar = tk.Menu(window)
    window.config(menu=menu_bar)
    #Add submenu Help
    help_menu = tk.Menu(menu_bar, tearoff=0)
    menu_bar.add_cascade(label="Help", menu=help_menu)
    help_menu.add_command(label="Commands and Shortcuts", command=lambda: open_controls_popup(window))


