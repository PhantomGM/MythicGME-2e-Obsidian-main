"""
Detail Checker — The "what's going on?" oracle for Mythic GME2e.

Rolls on the Detail Check table to determine the emotional/narrative
tone of a moment, optionally referencing PC/NPC/Thread lists.
"""

from dataclasses import dataclass
from . import dice
from .game_state import GameState


# ---------------------------------------------------------------------------
# Detail Check Table (from mythicv2.sfile.md)
# Format: (label, upper_threshold, list_name_or_None)
# ---------------------------------------------------------------------------
DETAIL_TABLE = [
    ("ANGER",            4,  None),
    ("SADNESS",          5,  None),
    ("FEAR",             6,  None),
    ("THREAD NEGATIVE",  7,  "thread"),
    ("PC NEGATIVE",      8,  "pc"),
    ("FOCUS NPC",        9,  "npc"),
    ("NPC POSITIVE",    10,  "npc"),
    ("FOCUS PC",        11,  "pc"),
    ("NPC NEGATIVE",    12,  "npc"),
    ("FOCUS THREAD",    13,  "thread"),
    ("PC POSITIVE",     14,  "pc"),
    ("THREAD POSITIVE", 15,  "thread"),
    ("COURAGE",         16,  None),
    ("HAPPINESS",       17,  None),
    ("CALM",            99,  None),
]


@dataclass
class DetailResult:
    """Structured result of a Detail Check."""

    detail: str             # Detail label (e.g., "FOCUS NPC")
    roll_total: int         # Total roll (2d10 + chaos adjustment)
    die_1: int              # First d10
    die_2: int              # Second d10
    chaos_adjustment: int   # Chaos adjustment applied
    list_target: str | None  # Related PC/NPC/Thread name (if applicable)
    list_source: str | None  # Which list was rolled on

    def __str__(self) -> str:
        result = self.detail
        if self.list_target:
            result += f" ({self.list_target})"
        return f"Detail: {result}"

    @property
    def formatted(self) -> str:
        """Longer formatted output."""
        lines = [f"Detail: {self.detail}"]
        if self.list_target:
            lines.append(f"  Focus: {self.list_target}")
        lines.append(f"  Roll: {self.die_1}+{self.die_2}+({self.chaos_adjustment}) = {self.roll_total}")
        return "\n".join(lines)


def detail_check(state: GameState) -> DetailResult:
    """
    Perform a Detail Check.

    Algorithm:
    1. Roll 2d10 + chaos_adjustment
    2. Look up result on the Detail Check table
    3. If result references a list, pick from that list

    Args:
        state: Current game state.

    Returns:
        DetailResult with all details.
    """
    die_1, die_2 = dice.roll_2d10()
    chaos_adj = state.get_chaos_adjustment()
    roll_total = die_1 + die_2 + chaos_adj

    # Pick from weighted table
    entry = dice.pick_weighted(DETAIL_TABLE, roll_total)

    detail_label = entry[0]
    list_name = entry[2]

    # Pick from relevant list if applicable
    list_target = None
    if list_name:
        list_target = state.pick_from_list(list_name)

    return DetailResult(
        detail=detail_label,
        roll_total=roll_total,
        die_1=die_1,
        die_2=die_2,
        chaos_adjustment=chaos_adj,
        list_target=list_target,
        list_source=list_name,
    )
