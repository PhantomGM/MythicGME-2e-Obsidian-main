"""
Game State — Central state container for the Mythic GME2e engine.

Manages chaos factor, scene count, and PC/NPC/Thread lists.
Supports JSON save/load for session persistence.
"""

import json
import os
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Configuration: Chaos Factor range
# V2 Obsidian plugin uses 3-6. Full GME2e Fate Chart supports 1-9.
# Default to V2 (3-6) but allow configuring to full range.
# ---------------------------------------------------------------------------
CHAOS_MIN_V2 = 3
CHAOS_MAX_V2 = 6
CHAOS_MIN_FULL = 1
CHAOS_MAX_FULL = 9
CHAOS_DEFAULT = 4


@dataclass
class GameState:
    """Central state for a Mythic GME2e session."""

    # --- Core state ---
    chaos_factor: int = CHAOS_DEFAULT
    scene_count: int = 1

    # --- Lists ---
    pc_list: list[str] = field(default_factory=list)
    npc_list: list[str] = field(default_factory=list)
    thread_list: list[str] = field(default_factory=list)

    # --- Configuration ---
    chaos_min: int = CHAOS_MIN_V2
    chaos_max: int = CHAOS_MAX_V2
    use_full_fate_chart: bool = False

    # --- Session metadata ---
    session_name: str = "untitled"

    # ----- Chaos management -----

    def adjust_chaos(self, delta: int) -> str:
        """
        Adjust chaos factor by delta (+1 or -1).
        Clamps to configured min/max range.
        Returns a status message.
        """
        old = self.chaos_factor
        self.chaos_factor += delta
        if self.chaos_factor < self.chaos_min:
            self.chaos_factor = self.chaos_min
            return f"Chaos remains at {self.chaos_min} (hit minimum)."
        if self.chaos_factor > self.chaos_max:
            self.chaos_factor = self.chaos_max
            return f"Chaos remains at {self.chaos_max} (hit maximum)."
        direction = "raised" if delta > 0 else "lowered"
        return f"Chaos {direction} to {self.chaos_factor}."

    def get_chaos_adjustment(self, multiplier: int = 1) -> int:
        """
        Calculate the chaos adjustment modifier.
        V2 rules: chaos==3 → +2, chaos==6 → -2, else 0.
        Full rules: based on broader chart (CF 1-9 modifiers).
        """
        if self.use_full_fate_chart:
            return self._full_chaos_adjustment(multiplier)
        # V2 rules
        if self.chaos_factor == self.chaos_min:  # 3
            adj = 2
        elif self.chaos_factor == self.chaos_max:  # 6
            adj = -2
        else:
            adj = 0
        return adj * multiplier

    def _full_chaos_adjustment(self, multiplier: int = 1) -> int:
        """
        Full GME2e chaos adjustment (CF 1-9).
        Maps from the Roll Modifier table in tables-from-MythicGME2eV2.md.
        """
        FULL_MODS = {
            1: -5, 2: -4, 3: -2, 4: -1, 5: 0,
            6: 1, 7: 2, 8: 4, 9: 5
        }
        return FULL_MODS.get(self.chaos_factor, 0) * multiplier

    # ----- List management -----

    def add_pc(self, name: str) -> str:
        if name not in self.pc_list:
            self.pc_list.append(name)
        return f"PC added: {name}"

    def add_npc(self, name: str) -> str:
        if name not in self.npc_list:
            self.npc_list.append(name)
        return f"NPC added: {name}"

    def add_thread(self, thread: str) -> str:
        if thread not in self.thread_list:
            self.thread_list.append(thread)
        return f"Thread added: {thread}"

    def remove_pc(self, name: str) -> str:
        if name in self.pc_list:
            self.pc_list.remove(name)
            return f"PC removed: {name}"
        return f"PC not found: {name}"

    def remove_npc(self, name: str) -> str:
        if name in self.npc_list:
            self.npc_list.remove(name)
            return f"NPC removed: {name}"
        return f"NPC not found: {name}"

    def remove_thread(self, thread: str) -> str:
        if thread in self.thread_list:
            self.thread_list.remove(thread)
            return f"Thread removed: {thread}"
        return f"Thread not found: {thread}"

    def pick_from_list(self, list_name: str) -> str | None:
        """Pick a random item from a named list. Returns None if list is empty."""
        from . import dice
        target = getattr(self, f"{list_name}_list", [])
        if not target:
            return None
        return dice.pick_random(target)

    # ----- Persistence -----

    def save(self, filepath: str | None = None) -> str:
        """Save current state to a JSON file."""
        if filepath is None:
            filepath = f"{self.session_name}_state.json"
        data = {
            "chaos_factor": self.chaos_factor,
            "scene_count": self.scene_count,
            "pc_list": self.pc_list,
            "npc_list": self.npc_list,
            "thread_list": self.thread_list,
            "chaos_min": self.chaos_min,
            "chaos_max": self.chaos_max,
            "use_full_fate_chart": self.use_full_fate_chart,
            "session_name": self.session_name,
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return f"State saved to {filepath}"

    @classmethod
    def load(cls, filepath: str) -> "GameState":
        """Load state from a JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(**data)

    # ----- Display -----

    def status_summary(self) -> str:
        """Return a formatted status summary of the current game state."""
        lines = [
            f"=== Mythic GME2e Session: {self.session_name} ===",
            f"Scene: {self.scene_count} | Chaos Factor: {self.chaos_factor} "
            f"(range {self.chaos_min}-{self.chaos_max})",
            f"PCs:     {', '.join(self.pc_list) if self.pc_list else '(none)'}",
            f"NPCs:    {', '.join(self.npc_list) if self.npc_list else '(none)'}",
            f"Threads: {', '.join(self.thread_list) if self.thread_list else '(none)'}",
        ]
        return "\n".join(lines)

    def reset(self):
        """Reset state to defaults."""
        self.chaos_factor = CHAOS_DEFAULT
        self.scene_count = 1
        self.pc_list.clear()
        self.npc_list.clear()
        self.thread_list.clear()
