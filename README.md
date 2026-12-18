DM Tool

A desktop GUI tool designed for Dungeons & Dragons Dungeon Masters to quickly roll dice, generate character names, roll ability scores, and generate AI backstories during sessions.
Features

    Dice Rolling: Roll customizable quantities of standard D&D dice (d4–d20, d100).

    Character Name Generator: Generates fantasy names based on species.

    Ability Score Rolling: Automatically rolls standard D&D stats with configurable minimum totals.

    AI Backstory Generation: Generates concise character backstories using an LLM based on the character's generated name and species.

Prerequisites

    Python 3.12+

    uv for dependency management

    An OpenRouter (or Gemini) API key

Installation & Setup

    Clone the repository:
    git clone https://github.com/InsanityRises/dmtool.git

    Navigate into the folder:
    cd dmtool

    Install dependencies:
    uv sync

    Configure environment variables:
    Create a .env file in the root directory and add your API key:
    OPENROUTER_API_KEY=your_api_key_here

    Run the application:
    uv run main.py

Roadmap

    [x] Species-specific name lists expansion in names.json

    [x] AI-powered character backstory generation

    [x] Interactive dice pool interface

    [x] In-app editing for names.json

    [ ] Animated/physics-based dice rolls