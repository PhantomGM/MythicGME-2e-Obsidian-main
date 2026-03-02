"""
Mythic CLI — Interactive REPL for Mythic GME2e solo play.

Run with: python mythic_cli.py

Commands:
  fate [odds] [y/n]     - Fate Check (odds: "likely", "50/50", etc.)
  event                 - Generate a Random Event
  detail                - Detail Check
  scene [+1/-1/0]       - Advance scene (chaos adjust)
  meaning [action|desc] - Roll on Meaning Tables
  table <name>          - Roll on a specific table
  tables                - List all available tables

  chaos                 - Show current chaos
  chaos=<3-6>           - Set chaos to value
  chaos++               - Increase chaos
  chaos--               - Decrease chaos

  add pc <name>         - Add a PC
  add npc <name>        - Add an NPC
  add thread <text>     - Add a Thread
  remove pc <name>      - Remove a PC
  remove npc <name>     - Remove an NPC
  remove thread <text>  - Remove a Thread

  track <thread> [size] - Start a thread progress track (10/15/20)
  discover <thread>     - Discovery check on a tracked thread
  tracks                - Show all thread tracks

  npc desc              - Generate NPC descriptors
  npc disp [count]      - Roll NPC disposition
  npc act [mod]         - Roll NPC action

  status                - Show full game state
  save [filepath]       - Save session
  load <filepath>       - Load session
  reset                 - Reset session

  help                  - Show this help
  quit / exit           - Exit
"""

import sys
import os

# Add parent directory to path so we can import mythic_engine
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mythic_engine.mythic_gme import MythicGME


BANNER = r"""
  ╔═══════════════════════════════════════════════╗
  ║   M Y T H I C   G M E  2 e   E N G I N E     ║
  ║   ─────────────────────────────────────────   ║
  ║   Probabilistic Narrative Decision Engine     ║
  ║   Type 'help' for commands                    ║
  ╚═══════════════════════════════════════════════╝
"""


def print_result(text):
    """Print an engine result with formatting."""
    print(f"  → {text}")
    print()


def handle_command(gme: MythicGME, raw_input: str) -> bool:
    """
    Parse and execute a CLI command.
    Returns False to signal exit.
    """
    parts = raw_input.strip().split()
    if not parts:
        return True

    cmd = parts[0].lower()
    args = parts[1:]

    # ----- Exit -----
    if cmd in ("quit", "exit", "q"):
        return False

    # ----- Help -----
    if cmd == "help":
        print(__doc__)
        return True

    # ----- Fate Check -----
    if cmd == "fate":
        odds = args[0] if args else "50/50"
        # Check for multi-word odds like "very likely"
        if len(args) >= 2 and args[0].lower() in ("very", "nearly", "sure", "has", "no"):
            odds = f"{args[0]} {args[1]}"
            wanted_args = args[2:]
        else:
            wanted_args = args[1:]

        wanted = True
        if wanted_args and wanted_args[0].lower() in ("n", "no"):
            wanted = False

        result = gme.fate_check(odds, wanted)
        print_result(result)

        # Show triggered event if any
        if hasattr(result, '_triggered_event') and result._triggered_event:
            print(f"  ⚡ Triggered Event:")
            print_result(result._triggered_event)
        return True

    # ----- Event -----
    if cmd == "event":
        result = gme.random_event()
        print_result(result.formatted)
        return True

    # ----- Detail -----
    if cmd == "detail":
        result = gme.detail_check()
        print_result(result.formatted)
        return True

    # ----- Scene -----
    if cmd == "scene":
        adjust = 0
        if args:
            try:
                adjust = int(args[0])
            except ValueError:
                if args[0] == "++":
                    adjust = 1
                elif args[0] == "--":
                    adjust = -1
        result = gme.next_scene(adjust)
        print_result(result)
        return True

    # ----- Meaning -----
    if cmd == "meaning":
        table_type = args[0] if args else "action"
        if table_type.startswith("desc"):
            table_type = "description"
        words = gme.roll_meaning(table_type)
        from mythic_engine import meaning_tables
        formatted = meaning_tables.format_meaning(words, table_type)
        print_result(f"Meaning ({table_type}): {formatted}")
        return True

    # ----- Table -----
    if cmd == "table":
        if not args:
            print("  Usage: table <name>")
            return True
        table_name = " ".join(args)
        try:
            result = gme.roll_table(table_name)
            print_result(f"{table_name}: {result}")
        except ValueError as e:
            print(f"  Error: {e}")
        return True

    # ----- Tables List -----
    if cmd == "tables":
        tables = gme.list_tables()
        print(f"  Available tables ({len(tables)}):")
        for name in tables:
            print(f"    • {name}")
        print()
        return True

    # ----- Chaos -----
    if cmd.startswith("chaos"):
        if cmd == "chaos++":
            msg = gme.state.adjust_chaos(1)
            print_result(msg)
        elif cmd == "chaos--":
            msg = gme.state.adjust_chaos(-1)
            print_result(msg)
        elif "=" in cmd:
            try:
                val = int(cmd.split("=")[1])
                msg = gme.set_chaos(val)
                print_result(msg)
            except (ValueError, IndexError):
                print("  Usage: chaos=<3-6>")
        else:
            print_result(f"Chaos Factor: {gme.chaos}")
        return True

    # ----- List Management -----
    if cmd == "add":
        if len(args) < 2:
            print("  Usage: add <pc|npc|thread> <name>")
            return True
        list_type = args[0].lower()
        name = " ".join(args[1:])
        if list_type == "pc":
            print_result(gme.add_pc(name))
        elif list_type == "npc":
            print_result(gme.add_npc(name))
        elif list_type == "thread":
            print_result(gme.add_thread(name))
        else:
            print(f"  Unknown list type: {list_type}")
        return True

    if cmd == "remove":
        if len(args) < 2:
            print("  Usage: remove <pc|npc|thread> <name>")
            return True
        list_type = args[0].lower()
        name = " ".join(args[1:])
        if list_type == "pc":
            print_result(gme.remove_pc(name))
        elif list_type == "npc":
            print_result(gme.remove_npc(name))
        elif list_type == "thread":
            print_result(gme.remove_thread(name))
        else:
            print(f"  Unknown list type: {list_type}")
        return True

    # ----- Thread Tracking -----
    if cmd == "track":
        if not args:
            print("  Usage: track <thread_name> [10|15|20]")
            return True
        size = 10
        if args[-1] in ("10", "15", "20"):
            size = int(args[-1])
            thread_name = " ".join(args[:-1])
        else:
            thread_name = " ".join(args)

        try:
            gme.start_thread_track(thread_name, size)
            print_result(f"Started {size}-point track for '{thread_name}'")
        except ValueError as e:
            print(f"  Error: {e}")
        return True

    if cmd == "discover":
        if not args:
            print("  Usage: discover <thread_name>")
            return True
        thread_name = " ".join(args)
        result = gme.discovery_check(thread_name)
        if result:
            print_result(result)
        else:
            print_result(f"Thread not found or already concluded: '{thread_name}'")
        return True

    if cmd == "tracks":
        print_result(gme.thread_status())
        return True

    # ----- NPC Behavior -----
    if cmd == "npc":
        if not args:
            print("  Usage: npc <desc|disp|act> [args]")
            return True

        subcmd = args[0].lower()
        if subcmd in ("desc", "descriptors"):
            result = gme.npc_descriptors()
            print_result(result)
        elif subcmd in ("disp", "disposition"):
            count = int(args[1]) if len(args) > 1 else 0
            result = gme.npc_disposition(count)
            print_result(result)
        elif subcmd in ("act", "action"):
            mod = int(args[1]) if len(args) > 1 else 0
            result = gme.npc_action(mod)
            print_result(result)
        else:
            print(f"  Unknown NPC command: {subcmd}")
        return True

    # ----- Status -----
    if cmd == "status":
        print()
        print(gme.status())
        print()
        return True

    # ----- Save/Load -----
    if cmd == "save":
        filepath = args[0] if args else None
        print_result(gme.save(filepath))
        return True

    if cmd == "load":
        if not args:
            print("  Usage: load <filepath>")
            return True
        print_result(gme.load(args[0]))
        return True

    # ----- Reset -----
    if cmd == "reset":
        gme.reset()
        print_result("Session reset to defaults.")
        return True

    # ----- Unknown -----
    print(f"  Unknown command: '{cmd}'. Type 'help' for commands.")
    return True


def main():
    """Run the interactive Mythic GME2e CLI."""
    print(BANNER)

    gme = MythicGME(session_name="cli_session")
    print(gme.status())
    print()
    print("Ready. Type a command or 'help' to begin.\n")

    while True:
        try:
            user_input = input("mythic> ").strip()
            if not user_input:
                continue
            if not handle_command(gme, user_input):
                print("  Farewell, adventurer.\n")
                break
        except KeyboardInterrupt:
            print("\n  Farewell, adventurer.\n")
            break
        except EOFError:
            break
        except Exception as e:
            print(f"  Error: {e}")
            print()


if __name__ == "__main__":
    main()
