"""
Meaning Tables — Dynamic loader for all Mythic GME2e meaning tables.

Automatically discovers and imports generated Python table files from the
parent 'Python Scripts/' directory. Provides action/description pair rolling
and access to any named table.
"""

import importlib
import os
import re
import sys
from pathlib import Path
from . import dice


# ---------------------------------------------------------------------------
# Table registry: maps table names to their entry lists
# ---------------------------------------------------------------------------
_TABLE_REGISTRY: dict[str, list[str]] = {}
_LOADED = False


def _sanitize_module_name(filename: str) -> str:
    """Convert a .py filename to a valid module name."""
    return filename.replace(".py", "").replace("-", "_")


def _table_name_from_var(var_name: str) -> str:
    """Convert a UPPER_CASE variable name to a readable table name."""
    return var_name.lower().replace("_", " ").strip()


def _load_tables():
    """
    Discover and load all table .py files from the Python Scripts directory.
    Each file is expected to contain one or more uppercase list constants.
    """
    global _LOADED
    if _LOADED:
        return

    # Path to the Python Scripts directory (parent of mythic_engine/)
    scripts_dir = Path(__file__).resolve().parent.parent

    # Add scripts_dir to sys.path if not already there
    scripts_str = str(scripts_dir)
    if scripts_str not in sys.path:
        sys.path.insert(0, scripts_str)

    # Find all .py files in the scripts directory (not in mythic_engine/)
    for py_file in sorted(scripts_dir.glob("*.py")):
        if py_file.name.startswith("_") or py_file.name == "generate_python_scripts.py":
            continue
        if py_file.name.startswith("mythic_"):
            continue

        module_name = _sanitize_module_name(py_file.name)
        try:
            module = importlib.import_module(module_name)

            # Find all uppercase list constants in the module
            for attr_name in dir(module):
                if attr_name.startswith("_"):
                    continue
                if not attr_name.isupper():
                    continue
                value = getattr(module, attr_name)
                if isinstance(value, list) and all(isinstance(x, str) for x in value):
                    table_key = _table_name_from_var(attr_name)
                    _TABLE_REGISTRY[table_key] = value

        except Exception as e:
            # Skip files that can't be imported
            pass

    _LOADED = True


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def list_tables() -> list[str]:
    """Return a sorted list of all available table names."""
    _load_tables()
    return sorted(_TABLE_REGISTRY.keys())


def get_table(name: str) -> list[str] | None:
    """
    Get the entries for a named table.
    Name matching is case-insensitive and flexible (spaces/underscores).
    """
    _load_tables()
    key = name.lower().replace("_", " ").strip()
    return _TABLE_REGISTRY.get(key)


def roll_table(name: str) -> str:
    """Roll a random entry from any named table."""
    table = get_table(name)
    if table is None:
        raise ValueError(f"Unknown table: '{name}'. Use list_tables() to see available tables.")
    return dice.pick_random(table)


def roll_action() -> tuple[str, str]:
    """
    Roll on the Action Meaning Tables (Action 1 + Action 2).
    Returns a tuple of (action_word, subject_word).
    """
    _load_tables()
    action1 = get_table("action 1")
    action2 = get_table("action 2")
    if action1 is None or action2 is None:
        raise RuntimeError("Action Meaning Tables not found. Ensure table files are generated.")
    return dice.pick_random(action1), dice.pick_random(action2)


def roll_description() -> tuple[str, str]:
    """
    Roll on the Description Meaning Tables (Descriptions 1 + Descriptions 2).
    Returns a tuple of (adverb, adjective).
    """
    _load_tables()
    desc1 = get_table("descriptions 1")
    desc2 = get_table("descriptions 2")
    if desc1 is None or desc2 is None:
        raise RuntimeError("Description Meaning Tables not found. Ensure table files are generated.")
    return dice.pick_random(desc1), dice.pick_random(desc2)


def roll_meaning(table_type: str = "action") -> tuple[str, str]:
    """
    Roll a meaning pair. Convenience wrapper.

    Args:
        table_type: "action" or "description"

    Returns:
        Tuple of two meaning words.
    """
    if table_type.lower() == "action":
        return roll_action()
    elif table_type.lower() == "description":
        return roll_description()
    else:
        raise ValueError(f"Unknown meaning type: '{table_type}'. Use 'action' or 'description'.")


def format_meaning(words: tuple[str, str], table_type: str = "action") -> str:
    """Format a meaning pair for display."""
    if table_type.lower() == "action":
        return f"{words[0]} (of) {words[1]}"
    else:
        return f"{words[0]} {words[1]}"
