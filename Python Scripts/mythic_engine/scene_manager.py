"""
Scene Manager — Scene lifecycle management for Mythic GME2e.

Handles scene advancement, chaos adjustment, and scene checks
that determine whether a scene proceeds normally, is modified,
or is entirely replaced by a Random Event.
"""

from dataclasses import dataclass
from . import dice
from .game_state import GameState
from .event_engine import EventResult, generate_event


@dataclass
class SceneResult:
    """Structured result of a scene transition."""

    scene_number: int           # New scene number
    chaos_message: str          # Message from chaos adjustment
    chaos_factor: int           # Current chaos factor after adjustment
    scene_check_roll: int       # The d10 roll for the scene check
    scene_status: str           # "NORMAL", "MODIFIED", or "REPLACED"
    replacement_event: EventResult | None  # Event that replaced the scene (if any)

    def __str__(self) -> str:
        lines = []
        lines.append(f"--- SCENE {self.scene_number} ---")
        lines.append(f"  {self.chaos_message}")

        if self.scene_status == "MODIFIED":
            lines.append("  ⚠ Scene MODIFIED — adjust your setup.")
        elif self.scene_status == "REPLACED":
            lines.append(f"  ⚡ Scene REPLACED by event:")
            lines.append(f"    {self.replacement_event}")
        else:
            lines.append("  Scene proceeds as expected.")

        return "\n".join(lines)

    @property
    def is_normal(self) -> bool:
        return self.scene_status == "NORMAL"

    @property
    def is_modified(self) -> bool:
        return self.scene_status == "MODIFIED"

    @property
    def is_replaced(self) -> bool:
        return self.scene_status == "REPLACED"


def next_scene(state: GameState, chaos_adjust: int = 0) -> SceneResult:
    """
    Advance to the next scene.

    Algorithm (from mythicv2.sfile.md):
    1. Adjust chaos factor by chaos_adjust (+1 or -1, or 0 for no change)
    2. Increment scene counter
    3. Scene Check: roll 1d10
       - If roll <= chaos_factor:
         - Odd roll → Scene is MODIFIED
         - Even roll → Scene is REPLACED (generate a Random Event)
       - If roll > chaos_factor → Scene proceeds NORMALLY

    Args:
        state: Current game state.
        chaos_adjust: +1 (things went badly), -1 (in control), 0 (neutral).

    Returns:
        SceneResult with all scene transition details.
    """
    # Step 1: Adjust chaos
    if chaos_adjust != 0:
        chaos_msg = state.adjust_chaos(chaos_adjust)
    else:
        chaos_msg = f"Chaos unchanged at {state.chaos_factor}."

    # Step 2: Increment scene
    state.scene_count += 1

    # Step 3: Scene Check
    scene_check = dice.roll_d10()
    scene_status = "NORMAL"
    replacement_event = None

    if scene_check <= state.chaos_factor:
        if scene_check % 2 == 1:
            # Odd → Modified
            scene_status = "MODIFIED"
        else:
            # Even → Replaced
            scene_status = "REPLACED"
            replacement_event = generate_event(state)

    return SceneResult(
        scene_number=state.scene_count,
        chaos_message=chaos_msg,
        chaos_factor=state.chaos_factor,
        scene_check_roll=scene_check,
        scene_status=scene_status,
        replacement_event=replacement_event,
    )
