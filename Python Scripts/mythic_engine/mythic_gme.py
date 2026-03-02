"""
MythicGME — Facade class wiring together all engine components.

This is the primary interface for interacting with the Mythic GME2e engine.
All subsystems are accessible through a single MythicGME instance.
"""

from .game_state import GameState
from .fate_checker import FateResult, fate_check, ODDS_TABLE
from .event_engine import EventResult, generate_event
from .detail_checker import DetailResult, detail_check
from .scene_manager import SceneResult, next_scene
from .thread_tracker import ThreadTracker, DiscoveryResult
from .npc_behavior import (
    NPCDescriptors, DispositionResult, NPCActionResult,
    roll_descriptors, roll_disposition, npc_action,
)
from . import meaning_tables


class MythicGME:
    """
    Facade for the Mythic GME2e Decision Engine.

    Provides a unified interface to all subsystems:
    - Fate Checks (Yes/No resolution with chaos modulation)
    - Random Events (Event Focus + Meaning Tables)
    - Detail Checks (narrative tone oracle)
    - Scene Management (advance, modify, replace)
    - Thread Progress (tracks, flashpoints, conclusions)
    - NPC Behavior (disposition, actions, descriptors)
    - Meaning Tables (action/description pairs, any named table)

    Usage:
        gme = MythicGME(session_name="my_campaign")
        result = gme.fate_check("likely")
        event = gme.random_event()
        gme.next_scene(chaos_adjust=1)
    """

    def __init__(self, session_name: str = "untitled", **kwargs):
        """
        Initialize the engine.

        Args:
            session_name: Name for the session (used for save files).
            **kwargs: Additional GameState arguments (chaos_min, chaos_max, etc.)
        """
        self.state = GameState(session_name=session_name, **kwargs)
        self.thread_tracker = ThreadTracker()

    # ----- Fate Checks -----

    def fate_check(self, odds="50/50", wanted: bool = True) -> FateResult:
        """
        Ask the Fate oracle a Yes/No question.

        Args:
            odds: Probability modifier. Accepts int (-4 to 4) or string label
                  ("impossible", "unlikely", "50/50", "likely", "has to be", etc.)
            wanted: Whether "Yes" is the desired/expected outcome.

        Returns:
            FateResult with answer, roll details, and event trigger status.
        """
        result = fate_check(self.state, odds, wanted)

        # If a random event was triggered, generate it automatically
        if result.has_random_event:
            result._triggered_event = self.random_event()
        else:
            result._triggered_event = None

        return result

    # ----- Random Events -----

    def random_event(self) -> EventResult:
        """Generate a Random Event with focus, meaning, and list targeting."""
        return generate_event(self.state)

    # ----- Detail Checks -----

    def detail_check(self) -> DetailResult:
        """Perform a Detail Check to determine narrative tone/focus."""
        return detail_check(self.state)

    # ----- Scene Management -----

    def next_scene(self, chaos_adjust: int = 0) -> SceneResult:
        """
        Advance to the next scene.

        Args:
            chaos_adjust: +1 (scene went out of control / badly),
                         -1 (PCs were in control),
                          0 (neutral / skip adjustment).
        """
        return next_scene(self.state, chaos_adjust)

    # ----- Meaning Tables -----

    def roll_meaning(self, table_type: str = "action") -> tuple[str, str]:
        """Roll a meaning pair ("action" or "description")."""
        return meaning_tables.roll_meaning(table_type)

    def roll_table(self, table_name: str) -> str:
        """Roll on any named Meaning Table."""
        return meaning_tables.roll_table(table_name)

    def list_tables(self) -> list[str]:
        """List all available Meaning Tables."""
        return meaning_tables.list_tables()

    # ----- Chaos Management -----

    def set_chaos(self, value: int) -> str:
        """Set chaos factor to a specific value."""
        self.state.chaos_factor = max(
            self.state.chaos_min, min(self.state.chaos_max, value)
        )
        return f"Chaos set to {self.state.chaos_factor}."

    @property
    def chaos(self) -> int:
        """Current chaos factor."""
        return self.state.chaos_factor

    # ----- List Management -----

    def add_pc(self, name: str) -> str:
        return self.state.add_pc(name)

    def add_npc(self, name: str) -> str:
        return self.state.add_npc(name)

    def add_thread(self, thread: str) -> str:
        return self.state.add_thread(thread)

    def remove_pc(self, name: str) -> str:
        return self.state.remove_pc(name)

    def remove_npc(self, name: str) -> str:
        return self.state.remove_npc(name)

    def remove_thread(self, thread: str) -> str:
        return self.state.remove_thread(thread)

    # ----- Thread Progress -----

    def start_thread_track(self, thread_name: str, track_size: int = 10):
        """Start a progress track for a thread (10, 15, or 20 points)."""
        return self.thread_tracker.add_thread(thread_name, track_size)

    def discovery_check(self, thread_name: str) -> DiscoveryResult | None:
        """Perform a discovery check on a tracked thread."""
        return self.thread_tracker.discovery_check(thread_name)

    def thread_status(self) -> str:
        """Get formatted status of all thread progress tracks."""
        return self.thread_tracker.status_summary()

    # ----- NPC Behavior -----

    def npc_descriptors(self) -> NPCDescriptors:
        """Generate personality + activity descriptors for an NPC."""
        return roll_descriptors()

    def npc_disposition(self, descriptor_count: int = 0) -> DispositionResult:
        """Roll an NPC's disposition based on their activated descriptors."""
        return roll_disposition(descriptor_count)

    def npc_action(self, disposition_modifier: int = 0) -> NPCActionResult:
        """Determine an NPC's action based on their disposition modifier."""
        return npc_action(disposition_modifier)

    # ----- Session Management -----

    def save(self, filepath: str | None = None) -> str:
        """Save current session state to JSON."""
        return self.state.save(filepath)

    def load(self, filepath: str) -> str:
        """Load session state from JSON."""
        self.state = GameState.load(filepath)
        return f"Session loaded from {filepath}."

    def reset(self):
        """Reset the session to defaults."""
        self.state.reset()
        self.thread_tracker = ThreadTracker()
        return "Session reset."

    def status(self) -> str:
        """Get a full status summary."""
        lines = [self.state.status_summary()]
        tracks = self.thread_tracker.status_summary()
        if tracks != "No thread tracks active.":
            lines.append(f"\nThread Tracks:\n{tracks}")
        return "\n".join(lines)

    # ----- Available Odds -----

    @staticmethod
    def available_odds() -> list[str]:
        """Return the list of valid odds labels."""
        return [
            "impossible", "no way", "very unlikely", "unlikely",
            "50/50", "likely", "very likely", "sure thing", "has to be"
        ]
