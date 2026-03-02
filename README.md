# MythicGME-2e-Obsidian

A starter vault to use Mythic GME 2e by Tana Pigeon in Obsidian.

At the moment only the Meaning Elements Tables are included, it will probably grow with time.

## Change log

### v6.0

- Added `Python Scripts/` folder with 47 standalone Python table rollers (one per Meaning Table).
- Added `Python Scripts/mythic_engine/` — a full **Mythic GME2e Decision Engine** with:
  - Fate Check algorithm (2d10 + odds + chaos modifiers, Extreme/Random Event detection)
  - Random Event generation (Event Focus table + Meaning Table rolls + list targeting)
  - Detail Check oracle, Scene Manager, Thread Progress Tracker, NPC Behavior system
  - Interactive CLI (`mythic_cli.py`) for solo play
  - LLM Narrative Interpreter system prompt template
- Added `generate_python_scripts.py` to regenerate table scripts from Meaning Tables markdown.

### v5.0

- Added a shortcut file that implements Event Crafter from Word Mill Games using Inline Scripts.

### v4.0

- merged PR for alternate table view of Meaning Tables.

### v3.1

- Fixed Descriptions second roller rolling on first table instead of second.

### v3.0

- Removed number columns to have cleaner output.
- Removed dice rollers in single files.

### v2.0

- Added a note hosting all rollers for ease of use.

### v1.0

- Uploaded Meaning Tables.

## Setting up

Just download this repository as a zip file and unzip it in your chosen folder.
Create an Obsidian Vault from that folder and have fun!

### Using the Meaning Tables

To use the automatic table roller, the plugin [Dice Roller](https://github.com/valentine195/obsidian-dice-roller) is needed.
Once installed and activated, just keep the Obsidian pane in Reading mode and click on the result text to reroll.

### Using the Event Crafter shortcut

To use the Event Crafter shortcut file:

1. Install the plugin [Inline Scripts](https://github.com/jon-heard/obsidian-inline-scripts) and activate it.
2. In its settings, import the default library. The shortcut file state.sfile is needed to work and saving state of last session.
3. Click on "Add shortcut-file", which will add a new empty slot at the end of the list.
   ![image](https://github.com/Zhrack/MythicGME-2e-Obsidian/assets/5031873/034e8373-4a82-4eef-9466-58b32fadd7f8)

4. Write "support/customScripts/eventcrafter.sfile" (or the path you chose starting from the root of the Vault) in it and toggle the shortcut active
   ![image](https://github.com/Zhrack/MythicGME-2e-Obsidian/assets/5031873/79f871c8-bedf-4471-984c-a25bc452f30c)

5. Now it should work. To test it, write ";;help eventcrafter::" (without the ""). As soon as you finish writing the last :, it should substitute the text with ![image](https://github.com/Zhrack/MythicGME-2e-Obsidian/assets/5031873/e4ab3a63-f71e-4e93-baae-3b391c547b55)

For tutorials on how to use Inline Scripts, go to it's own page <https://github.com/jon-heard/obsidian-inline-scripts>!

Here is a list of available commands. While typing each one, a description is also present.
![image](https://github.com/Zhrack/MythicGME-2e-Obsidian/assets/5031873/5bb6b2be-b28a-4b49-9326-2b783b7c9186)

### Using the Python Table Scripts

Each of the 47 Meaning Tables has a standalone Python script in `Python Scripts/`. No dependencies required beyond Python 3.10+.

```bash
# Roll on any table directly
python "Python Scripts/adventure_tone.py"
# Output: Dangerous

python "Python Scripts/action_meaning_table_2e.py"
# Output: Action 1: Betray
#         Action 2: Possessions
```

You can also import the tables in your own code:

```python
from adventure_tone import roll, ADVENTURE_TONE
print(roll())  # Random entry from the table
```

To regenerate the scripts after editing Meaning Tables markdown files:

```bash
python generate_python_scripts.py
```

### Using the Mythic GME2e Decision Engine

The `Python Scripts/mythic_engine/` package is a full probabilistic narrative engine. It implements Fate Checks, Random Events, Detail Checks, Scene management, Thread tracking, and NPC behavior.

#### Interactive CLI

```bash
cd "Python Scripts"
python mythic_cli.py
```

Available commands:

| Command | Description |
| --- | --- |
| `fate [odds]` | Fate Check — `fate likely`, `fate 50/50`, `fate impossible` |
| `event` | Generate a Random Event |
| `detail` | Detail Check (narrative tone oracle) |
| `scene [+1\|-1\|0]` | Advance scene with chaos adjustment |
| `meaning [action\|desc]` | Roll on Meaning Tables |
| `table <name>` | Roll on any specific table, e.g. `table gods` |
| `tables` | List all 49 available tables |
| `chaos` / `chaos++` / `chaos--` / `chaos=5` | View or adjust chaos factor |
| `add pc\|npc\|thread <name>` | Add to PC, NPC, or Thread list |
| `remove pc\|npc\|thread <name>` | Remove from a list |
| `npc desc\|disp\|act` | NPC descriptors, disposition, or action |
| `track <thread> [10\|15\|20]` | Start a Thread Progress track |
| `discover <thread>` | Discovery check on a tracked thread |
| `status` | Show full game state |
| `save [path]` / `load <path>` | Save or load session as JSON |
| `help` | Show all commands |

#### Programmatic API

```python
from mythic_engine.mythic_gme import MythicGME

gme = MythicGME(session_name="my_campaign")
gme.add_pc("Kael the Ranger")
gme.add_npc("Gareth the Merchant")
gme.add_thread("Find the lost artifact")

result = gme.fate_check("likely", wanted=True)   # → FateResult
event = gme.random_event()                        # → EventResult
scene = gme.next_scene(chaos_adjust=1)            # → SceneResult
words = gme.roll_meaning("action")                # → ("Betray", "Possessions")

gme.save()  # Saves session to JSON
```

#### LLM Narrative Interpreter

The engine includes a system prompt template (`narrator_prompt.py`) designed to guide an LLM in translating raw engine outputs into narrative prose:

```python
from mythic_engine.narrator_prompt import build_narrator_prompt

prompt = build_narrator_prompt(
    game_state_summary=gme.status(),
    thread_list="Find the lost artifact",
    pc_list="Kael the Ranger",
    npc_list="Gareth the Merchant",
    engine_output=str(result)
)
# Feed 'prompt' as the system message to any LLM
```

## Credits

Mythic Game Master Emulator Second Edition, by Tana Pigeon, published by Word Mill Games, and licensed for our use under the [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/) license.

Shortcut eventcrafter.sfile for Word Mill Games' Event Crafter, which is created by Tana Pigeon, published by Word Mill Games, and licensed for our use with permission from the author.

Find out more at [www.wordmillgames.com](http://www.wordmillgames.com/).
