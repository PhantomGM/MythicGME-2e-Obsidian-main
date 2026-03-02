"""
NPC Behavior — NPC interaction system for Mythic GME2e.

Implements NPC disposition rolls, behavior action checks,
and descriptor generation from the V2 system.
"""

from dataclasses import dataclass
from . import dice
from . import meaning_tables
from .game_state import GameState


# ---------------------------------------------------------------------------
# Disposition Table (from mythicv2.sfile.md)
# Format: (label, upper_threshold)
# ---------------------------------------------------------------------------
DISPOSITION_TABLE = [
    ("PASSIVE (-2)",      5),
    ("MODERATE (0)",     10),
    ("ACTIVE (+2)",      15),
    ("AGGRESSIVE (+4)",  99),
]

DISPOSITION_MODIFIERS = {
    "PASSIVE (-2)": -2,
    "MODERATE (0)": 0,
    "ACTIVE (+2)": 2,
    "AGGRESSIVE (+4)": 4,
}

# ---------------------------------------------------------------------------
# NPC Action Tables (from mythicv2.sfile.md)
# Two-tier system: Table 1 determines basic outcome or passes to Table 2
# ---------------------------------------------------------------------------

# Table 1: Format: (label_or_None, upper_threshold, table2_adjust)
# None label means "go to table 2" with the given adjustment
NPC_ACTION_TABLE_1 = [
    ("NEW ACTION BASED ON THEME",                    3, 0),
    ("CONTINUE CURRENT ACTION",                      5, 0),
    ("CONTINUE CURRENT ACTION, +2 DISPOSITION",      6, 0),
    ("CONTINUE CURRENT ACTION, -2 DISPOSITION",      7, 0),
    (None,                                           8, 0),
    (None,                                           9, -4),
    (None,                                          10, 4),
]

# Table 2: Format: (label, upper_threshold, is_descriptor_change)
NPC_ACTION_TABLE_2 = [
    ("TALK / EXPOSITION",                             6, False),
    ("NEUTRAL, DISCONNECTED ACTION",                  8, False),
    ("ACTION BENEFITS THE PC",                       10, False),
    ("GIVE SOMETHING TO THE PC",                     11, False),
    ("TRY TO END ENCOUNTER",                         12, False),
    ("CHANGE THEME",                                 13, False),
    ("CHANGE DESCRIPTOR. IT IS ACTIVATED & DECIDES NEXT ACTION.", 14, True),
    ("ACT OUT OF SELF INTEREST",                     17, False),
    ("TAKE SOMETHING",                               18, False),
    ("HURT THE PC",                                  99, False),
]

# Descriptors that can be changed in the NPC action system
DESCRIPTOR_TYPES = ["IDENTITY", "PERSONALITY", "ACTIVITY"]


@dataclass
class NPCDescriptors:
    """NPC personality and activity descriptors from Meaning Tables."""

    personality: tuple[str, str]   # Description meaning pair
    activity: tuple[str, str]      # Action meaning pair

    def __str__(self) -> str:
        pers = meaning_tables.format_meaning(self.personality, "description")
        act = meaning_tables.format_meaning(self.activity, "action")
        return f"Personality: {pers}\nActivity: {act}"


@dataclass
class DispositionResult:
    """Result of a disposition roll."""

    disposition: str        # e.g., "MODERATE (0)"
    modifier: int           # Numeric modifier for action checks
    roll_total: int         # Total roll (2d10 + descriptor_adjust)
    base_roll: int          # 2d10 sum before adjustment
    descriptor_adjust: int  # Descriptor count * 2

    def __str__(self) -> str:
        return f"Disposition: {self.disposition} (roll: {self.roll_total})"


@dataclass
class NPCActionResult:
    """Result of an NPC action check."""

    action: str              # The determined action text
    used_table_2: bool       # Whether table 2 was consulted
    descriptor_change: str | None  # If action involves a descriptor change
    roll_details: str        # Human-readable roll breakdown

    def __str__(self) -> str:
        result = f"NPC Action: {self.action}"
        if self.descriptor_change:
            result += f"\n  Changed descriptor: {self.descriptor_change}"
        return result


def roll_descriptors() -> NPCDescriptors:
    """
    Generate NPC descriptors using Meaning Tables.
    Personality uses description meaning, activity uses action meaning.
    """
    personality = meaning_tables.roll_description()
    activity = meaning_tables.roll_action()
    return NPCDescriptors(personality=personality, activity=activity)


def roll_disposition(descriptor_count: int = 0, base: int | None = None) -> DispositionResult:
    """
    Roll for an NPC's disposition.

    Args:
        descriptor_count: Net activated descriptors (-3 to 3).
            Positive = favorable, negative = unfavorable.
        base: Optional pre-rolled base value (2-20). If None, rolls 2d10.

    Returns:
        DispositionResult with disposition and modifier.
    """
    descriptor_count = max(-3, min(3, descriptor_count))
    descriptor_adjust = descriptor_count * 2

    if base is not None:
        base_roll = base
    else:
        d1, d2 = dice.roll_2d10()
        base_roll = d1 + d2

    roll_total = base_roll + descriptor_adjust

    entry = dice.pick_weighted(DISPOSITION_TABLE, roll_total)
    disposition = entry[0]
    modifier = DISPOSITION_MODIFIERS[disposition]

    return DispositionResult(
        disposition=disposition,
        modifier=modifier,
        roll_total=roll_total,
        base_roll=base_roll,
        descriptor_adjust=descriptor_adjust,
    )


def npc_action(disposition_modifier: int = 0) -> NPCActionResult:
    """
    Determine an NPC's action based on their disposition.

    Algorithm (from mythicv2.sfile.md):
    1. Roll 1d10 on Table 1
    2. If Table 1 gives a direct result, return it
    3. If Table 1 passes to Table 2, roll 2d10 + disposition_modifier + table_adjust

    Args:
        disposition_modifier: The NPC's disposition modifier (-2, 0, 2, or 4).

    Returns:
        NPCActionResult with the action details.
    """
    # Table 1 roll
    table1_roll = dice.roll_d10()
    table1_entry = dice.pick_weighted(NPC_ACTION_TABLE_1, table1_roll)

    table1_label = table1_entry[0]
    table2_adjust = table1_entry[2]

    if table1_label is not None:
        # Direct result from Table 1
        return NPCActionResult(
            action=table1_label,
            used_table_2=False,
            descriptor_change=None,
            roll_details=f"Table 1 roll: {table1_roll}",
        )

    # Go to Table 2
    d1, d2 = dice.roll_2d10()
    table2_total = d1 + d2 + disposition_modifier + table2_adjust
    table2_entry = dice.pick_weighted(NPC_ACTION_TABLE_2, table2_total)

    action_text = table2_entry[0]
    is_descriptor_change = table2_entry[2]

    descriptor_change = None
    if is_descriptor_change:
        descriptor_change = dice.pick_random(DESCRIPTOR_TYPES)
        action_text = action_text.replace("DESCRIPTOR", f'"{descriptor_change}" DESCRIPTOR')

    # Append the standard note for Table 2 results
    action_text += "\n  +2/0/-2 DISPOSITION TO MATCH ACTION."

    return NPCActionResult(
        action=action_text,
        used_table_2=True,
        descriptor_change=descriptor_change,
        roll_details=(
            f"Table 1 roll: {table1_roll} → Table 2 | "
            f"Table 2 roll: {d1}+{d2}+{disposition_modifier}+{table2_adjust} = {table2_total}"
        ),
    )
