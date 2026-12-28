import sys
import pathlib
STATS = ["str", "con", "dex", "wis", "int", "cha"]
MIN_TOTAL = len(STATS) * 3
MAX_TOTAL = len(STATS) * 18
FONT_FAMILY = "Evogria"
FONT_TITLE = (FONT_FAMILY, 18, "bold")
FONT_HEADER = (FONT_FAMILY, 12, "bold")
FONT_BODY = (FONT_FAMILY, 11)
FONT_BUTTON = (FONT_FAMILY, 10)
BUTTON_HEIGHT = 2
BUTTON_WIDTH = 10
TOOLTIP_DICE_BUTTON = (
    "Left-Click: +1 die\n"
    "Right-Click: -1 die\n"
    "Shift + Left-Click: +5 dice\n"
    "Shift + Right-Click: -5 dice"
)
RIGHT_CLICK = "<Button-2>" if sys.platform == "darwin" else "<Button-3>"
SHIFT_RIGHT_CLICK = "<Shift-Button-2>" if sys.platform == "darwin" else "<Shift-Button-3>"
BIND_ACTIONS = [
    ("<Button-1>", 1),
    (RIGHT_CLICK, -1),
    ("<Shift-Button-1>", 5),
    (SHIFT_RIGHT_CLICK, -5),
]
NOTES_DIR = pathlib.Path(__file__).parent / "notes"
CHAR_DIR = pathlib.Path(__file__).parent / "characters"
ROSTER_DIR = pathlib.Path(__file__).parent / "rosters"
CONTROLS_AND_SHORTCUTS = """\
DM Screen:
- Add Custom Names: Add custom species or name parts to names.json.
- Initiative Tracker: Launch a new window to track combat initiative.
- Notes: A place to add notes for a Session. Abilty to Save and Open notes. 
- Save Character: Save the currently generated character. With Species, Name, Backstory 
    and optional ability scores. Can be opened in Notes.

Dice Controls:
- Left-Click: Add 1 die to the pool.
- Right-Click: Remove 1 die from the pool.
- Shift + Left-Click: Add 5 dice to the pool.
- Shift + Right-Click: Remove 5 dice from the pool.
- Roll Dice: Roll all dice currently in the pool.
- Clear Dice Pool: Reset all dice counts to zero.

Character Controls:
- Select Species: Choose a species for your character (loaded from names.json).
- Generate Name: Generates a random name for the selected species.
- Minimum Total: The minimum sum required across all rolled ability scores.
    Note: Very high values may cause delays. The interface caps the selector at 88, 
    but you can manually enter values up to the absolute maximum (108).
- Generate Ability Scores: Rolls ability scores repeatedly until meeting the minimum total.
- Generate Backstory (requires API key): Connects to OpenRouter to generate a concise, 
    three-paragraph backstory for your character.
"""
