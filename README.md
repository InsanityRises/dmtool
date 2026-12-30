# DM Tool

A desktop application built with Python and Tkinter to assist Dungeon Masters during their Dungeons & Dragons sessions.

DM Tool brings together dice rolling, character generation, AI-powered backstories, and initiative tracking in one convenient application.

## Features

### Dice Roller

- A customizable dice pool for rolling multiple dice at once.
- Supports standard D&D dice: d4, d6, d8, d10, d12, d20, and d100.
- Add and remove individual dice from the pool.
- Roll the entire dice pool at once.
- Clear the entire dice pool.
- Interactive mouse controls:
  - Left-click: Add 1 die.
  - Right-click: Remove 1 die.
  - Shift + Left-click: Add 5 dice.
  - Shift + Right-click: Remove 5 dice.
- Tooltips describe what each button does.

### Character Generator

- Generate random fantasy characters with names and ability scores.
- Select a species from the available species list.
- Generate names from species-specific lists stored in `names.json`.
- Roll six D&D ability scores: Strength, Dexterity, Constitution, Intelligence, Wisdom, and Charisma.
- Set a minimum combined ability score total before rolling.
- Ability modifiers are calculated and displayed automatically.

### AI Backstory Generator

- Generate character backstories of up to three paragraphs from the character's name and species.
- Uses the OpenRouter API. Requires an OpenRouter API key.

### DM Screen

- Custom name management:
  - Add custom names to existing species.
  - Create new species with their own name lists.
  - Changes are saved to names.json and persist between sessions.
- Session notes: create, open, and save plain text or markdown notes (Ctrl+N, Ctrl+O, Ctrl+S).
- Character saving: save generated characters as plain text (`.txt`) or Markdown (`.md`) files in a `characters/` folder. Saved characters can be opened later using Session notes.
- Player roster management:
  - Create, edit, and remove player entries.
  - Store initiative bonuses and names for players.
  - Save and load the player roster as a JSON file.
- Enemy roster management:
  - Create, edit, and remove enemy entries.
  - Store initiative bonuses and names for enemies.
  - Save and load the enemy roster as a JSON file.

### Initiative Tracker

![Initiative Tracker](docs/tracker.png)

- A tool for managing combat turn order, opened from its own button in a separate window.
- Add combatants with their initiative rolls. Press Enter in the name field to jump to the initiative field, and Enter again to add.
- Start Combat sorts the list by initiative and marks the first combatant with a sword.
- Next Turn advances the marker and tracks the current round.
- Add or remove combatants mid-combat. The turn marker stays on the correct combatant.
- End Combat clears the roster and resets the tracker.
- Optional Roster Integration:
  - Choose to include Players, Enemies, both or neither
  - Import combatants from the Player and Enemy Management rosters 
  - Automatically rolls initiative for each included combatant. 
  

## Requirements

- Python 3.13 or newer
- uv (installation guide: https://docs.astral.sh/uv/getting-started/installation/)
- Tkinter (on Ubuntu or WSL: `sudo apt install python3-tk`)
- An OpenRouter API key (https://openrouter.ai)

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/InsanityRises/dmtool.git
   cd dmtool
   ```

2. Install dependencies:

   ```bash
   uv sync
   ```

3. Create a file named `.env` in the project folder containing:

   ```text
   OPENROUTER_API_KEY=your_api_key_here
   ```

4. Run the application:

   ```bash
   uv run main.py
   ```

## Usage Notes

- The AI backstory generator is the only feature that needs an OpenRouter API key, set as `OPENROUTER_API_KEY` in a `.env` file. Everything else works without it. If the key is missing, generating a backstory shows an error message instead of a backstory.
- On WSL2 (WSLg), the window manager may ignore the Initiative Tracker's minimum window size. This is cosmetic.
- On WSL2 (WSLg), the window manager may ignore requests to raise windows. If the Initiative Tracker is already open, clicking its button again won't bring it to the front. The app doesn't open a second tracker.
- Saved files are placed in directories created in the directory you launch the app from. Run `uv run main.py` from the project root to keep them in one place. 
  - Session notes are saved to a `notes/` folder.
  - Characters are saved to a `characters/` folder. 
  - Rosters are saved to a `rosters/` folder.

## Roadmap

### Dice Roller

- Physics-based animated dice rolling.

### DM Screen

- Monster catalogue: Browse and add monsters from the SRD to the enemy list.
- Encounter management: Save and reload groups of combatants for recurring encounters.

### Initiative Tracker


### General Improvements

- Expand the in-app Help guide to cover all current features.
- Explore additional menu options and session management.
- Keyboard shortcuts (Y/N/C) for the unsaved-changes and confirmation dialogs in the notes window and Initiative Tracker.

## About

DM Tool is a personal project built to create a useful tabletop RPG companion while exploring Python, Tkinter GUI programming, and application design.