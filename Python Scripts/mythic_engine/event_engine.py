"""
Event Engine — Random Event generation for Mythic GME2e.

Generates events by rolling on the Event Focus table, picking from
relevant lists, and rolling on Meaning Tables for interpretation.
"""

from dataclasses import dataclass
from . import dice
from . import meaning_tables
from .game_state import GameState


# ---------------------------------------------------------------------------
# Event Focus Table (from mythicv2.sfile.md)
# Format: (label, upper_threshold, list_name_or_None, use_description_meaning)
# ---------------------------------------------------------------------------
EVENT_FOCUS_TABLE = [
    ("REMOTE",           7,  None,      False),
    ("NPC ACTS",        28,  "npc",     False),
    ("NEW NPC",         35,  None,      True),
    ("THREAD ADVANCE",  45,  "thread",  False),
    ("THREAD LOSS",     52,  "thread",  False),
    ("THREAD END",      55,  "thread",  False),
    ("PC NEGATIVE",     67,  "pc",      False),
    ("PC POSITIVE",     75,  "pc",      False),
    ("AMBIGUOUS",       83,  None,      False),
    ("NPC NEGATIVE",    92,  "npc",     False),
    ("NPC POSITIVE",   100,  "npc",     False),
]


@dataclass
class EventResult:
    """Structured result of a Random Event."""

    focus: str              # Event focus label (e.g., "NPC ACTS")
    focus_roll: int         # The d100 roll for focus
    meaning_type: str       # "action" or "description"
    meaning_word_1: str     # First meaning word
    meaning_word_2: str     # Second meaning word
    list_target: str | None  # Related PC/NPC/Thread name (if applicable)
    list_source: str | None  # Which list was rolled on ("pc", "npc", "thread")

    def __str__(self) -> str:
        parts = [self.focus]
        if self.list_target:
            parts[0] += f" ({self.list_target})"
        meaning_str = meaning_tables.format_meaning(
            (self.meaning_word_1, self.meaning_word_2),
            self.meaning_type
        )
        parts.append(meaning_str)
        return " — ".join(parts)

    @property
    def formatted(self) -> str:
        """Longer formatted output for display."""
        lines = [f"Event: {self.focus}"]
        if self.list_target:
            lines.append(f"  Target: {self.list_target}")
        meaning_str = meaning_tables.format_meaning(
            (self.meaning_word_1, self.meaning_word_2),
            self.meaning_type
        )
        lines.append(f"  Meaning: {meaning_str}")
        return "\n".join(lines)


def generate_event(state: GameState) -> EventResult:
    """
    Generate a Random Event.

    Algorithm:
    1. Roll d100 on the Event Focus table to determine the type of event.
    2. If the focus references a list (PCs/NPCs/Threads), pick from that list.
    3. Roll on Meaning Tables (action or description) for the event's meaning.

    Args:
        state: Current game state (for PC/NPC/Thread lists).

    Returns:
        EventResult with all event details.
    """
    # Step 1: Determine event focus
    focus_roll = dice.roll_d100()
    focus_entry = dice.pick_weighted(EVENT_FOCUS_TABLE, focus_roll)

    focus_label = focus_entry[0]
    list_name = focus_entry[2]      # "pc", "npc", "thread", or None
    use_description = focus_entry[3]  # True → description meaning, False → action

    # Step 2: Pick from the relevant list
    list_target = None
    if list_name:
        list_target = state.pick_from_list(list_name)
        # If list is empty, that's fine — target stays None

    # Step 3: Roll on meaning tables
    meaning_type = "description" if use_description else "action"
    word_1, word_2 = meaning_tables.roll_meaning(meaning_type)

    return EventResult(
        focus=focus_label,
        focus_roll=focus_roll,
        meaning_type=meaning_type,
        meaning_word_1=word_1,
        meaning_word_2=word_2,
        list_target=list_target,
        list_source=list_name,
    )
