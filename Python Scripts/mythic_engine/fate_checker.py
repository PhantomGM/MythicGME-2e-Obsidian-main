"""
Fate Checker — The core Fate Check algorithm for Mythic GME2e.

Implements the 2d10 + modifiers resolution system that determines
Yes/No answers with Extreme and Random Event possibilities.
"""

from dataclasses import dataclass
from . import dice
from .game_state import GameState


# ---------------------------------------------------------------------------
# Odds mapping: text labels to numeric modifiers
# ---------------------------------------------------------------------------
ODDS_TABLE = {
    "impossible":        -4,
    "no way":            -3,
    "very unlikely":     -2,
    "unlikely":          -1,
    "50/50":              0,
    "likely":             1,
    "very likely":        2,
    "sure thing":         3,
    "has to be":          4,
    # Aliases
    "nearly impossible": -4,
    "nearly certain":     4,
    "certain":            4,
}


@dataclass
class FateResult:
    """The structured result of a Fate Check."""

    answer: str             # "YES", "NO", "EXTREME YES", "EXTREME NO"
    raw_total: int          # The summed roll before comparison
    fate_die_1: int         # First d10 roll
    fate_die_2: int         # Second d10 roll
    chaos_die: int          # Chaos check d10 roll
    odds_modifier: int      # Odds adjustment applied
    chaos_adjustment: int   # Chaos adjustment applied
    is_chaotic: bool        # Whether the chaos die triggered
    is_extreme: bool        # Whether the result is extreme
    has_random_event: bool  # Whether a Random Event was triggered
    chaos_factor: int       # Current chaos factor at time of roll

    def __str__(self) -> str:
        result = self.answer
        parts = [result]
        parts.append(f"(roll: {self.raw_total}, dice: {self.fate_die_1}+{self.fate_die_2})")
        parts.append(f"Chaos: {self.chaos_factor}")
        if self.has_random_event:
            parts.append("⚡ RANDOM EVENT")
        return " | ".join(parts)

    @property
    def is_yes(self) -> bool:
        return "YES" in self.answer

    @property
    def is_no(self) -> bool:
        return "NO" in self.answer


def resolve_odds(odds_input) -> int:
    """
    Convert odds input to a numeric modifier.
    Accepts int (-4 to 4) or string label.
    """
    if isinstance(odds_input, int):
        return max(-4, min(4, odds_input))
    if isinstance(odds_input, str):
        key = odds_input.strip().lower()
        if key in ODDS_TABLE:
            return ODDS_TABLE[key]
        # Try parsing as int
        try:
            return max(-4, min(4, int(key)))
        except ValueError:
            raise ValueError(
                f"Unknown odds: '{odds_input}'. "
                f"Use a number (-4 to 4) or a label like 'likely', '50/50', etc."
            )
    raise TypeError(f"Odds must be int or str, got {type(odds_input)}")


def fate_check(state: GameState, odds="50/50", wanted: bool = True) -> FateResult:
    """
    Perform a Mythic GME2e Fate Check.

    Algorithm (from mythicv2.sfile.md):
    1. Roll 2d10 (fate_die_1, fate_die_2)
    2. Roll 1d10 (chaos_die)
    3. total = fate_die_1 + fate_die_2 + (odds_modifier * 2) + chaos_adjustment
       - chaos_adjustment direction is flipped if 'wanted' is False
    4. total > 10 → YES, else NO
    5. If chaos_die <= chaos_factor:
       - Both fate dice odd → EXTREME result
       - Both fate dice even → Random Event
       - Dice are equal → BOTH extreme + event

    Args:
        state: Current game state (for chaos factor).
        odds: Odds modifier as int (-4 to 4) or string label.
        wanted: Whether the "yes" outcome is desired (affects chaos direction).

    Returns:
        FateResult with all roll details.
    """
    odds_mod = resolve_odds(odds)

    # Roll the dice
    fate_1, fate_2 = dice.roll_2d10()
    chaos_die = dice.roll_d10()

    # Calculate modifiers
    odds_adjustment = odds_mod * 2
    chaos_adj = state.get_chaos_adjustment(multiplier=1 if wanted else -1)

    # Calculate total
    raw_total = fate_1 + fate_2 + odds_adjustment + chaos_adj

    # Determine base answer
    answer = "YES" if raw_total > 10 else "NO"

    # Check for chaotic outcomes
    is_chaotic = chaos_die <= state.chaos_factor
    is_extreme = False
    has_event = False

    if is_chaotic:
        both_odd = (fate_1 % 2 == 1) and (fate_2 % 2 == 1)
        both_even = (fate_1 % 2 == 0) and (fate_2 % 2 == 0)
        dice_equal = fate_1 == fate_2

        if dice_equal:
            # Equal dice → both extreme AND event
            is_extreme = True
            has_event = True
        else:
            is_extreme = both_odd
            has_event = both_even

    # Build the full answer string
    if is_extreme:
        answer = f"EXTREME {answer}"

    return FateResult(
        answer=answer,
        raw_total=raw_total,
        fate_die_1=fate_1,
        fate_die_2=fate_2,
        chaos_die=chaos_die,
        odds_modifier=odds_mod,
        chaos_adjustment=chaos_adj,
        is_chaotic=is_chaotic,
        is_extreme=is_extreme,
        has_random_event=has_event,
        chaos_factor=state.chaos_factor,
    )
