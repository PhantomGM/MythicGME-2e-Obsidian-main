"""
Thread Tracker — Thread Progress system for Mythic GME2e.

Manages thread progress tracks (10/15/20 point variants),
discovery checks, flashpoint detection, and thread conclusions.
"""

from dataclasses import dataclass, field
from . import dice
from .game_state import GameState


# ---------------------------------------------------------------------------
# Thread Discovery Check Table (from tables-from-MythicGME2eV2.md)
# Format: (label, upper_threshold, progress_add)
# ---------------------------------------------------------------------------
DISCOVERY_TABLE = [
    ("Progress +2",             9,  2),
    ("Flashpoint +2",          10,  2),   # Flashpoint triggered
    ("Track +1",               14,  1),
    ("Progress +3",            17,  3),
    ("Flashpoint +3",          18,  3),   # Flashpoint triggered
    ("Track +2",               19,  2),
    ("Strengthen Progress +1", 24,  1),
    ("Strengthen Progress +2", 99,  2),
]


@dataclass
class ThreadTrack:
    """A single thread's progress track."""

    name: str
    track_size: int = 10          # 10, 15, or 20
    progress: int = 0
    flashpoints_triggered: int = 0
    is_concluded: bool = False

    @property
    def flashpoint_thresholds(self) -> list[int]:
        """Points at which flashpoints occur."""
        if self.track_size == 10:
            return [5]
        elif self.track_size == 15:
            return [5, 10]
        elif self.track_size == 20:
            return [5, 10, 15]
        return [5]

    @property
    def conclusion_point(self) -> int:
        return self.track_size

    def __str__(self) -> str:
        bar_filled = min(self.progress, self.track_size)
        bar_empty = self.track_size - bar_filled
        bar = "█" * bar_filled + "░" * bar_empty
        status = " ✓ CONCLUDED" if self.is_concluded else ""
        return (
            f"[{self.name}] [{bar}] {self.progress}/{self.track_size}"
            f" | Flashpoints: {self.flashpoints_triggered}{status}"
        )


@dataclass
class DiscoveryResult:
    """Result of a thread discovery check."""

    roll_result: str           # Label from discovery table
    progress_added: int        # How much progress was added
    is_flashpoint: bool        # Whether this triggered a flashpoint
    is_concluded: bool         # Whether the thread concluded
    new_progress: int          # Thread's new progress value
    track_size: int            # Thread's track size

    def __str__(self) -> str:
        parts = [f"Discovery: {self.roll_result} (+{self.progress_added})"]
        if self.is_flashpoint:
            parts.append("⚡ FLASHPOINT!")
        if self.is_concluded:
            parts.append("🏁 THREAD CONCLUDED!")
        return " | ".join(parts)


class ThreadTracker:
    """Manages multiple thread progress tracks."""

    def __init__(self):
        self.tracks: dict[str, ThreadTrack] = {}

    def add_thread(self, name: str, track_size: int = 10) -> ThreadTrack:
        """
        Add a new thread with a progress track.

        Args:
            name: Thread name (should match an entry in game_state.thread_list).
            track_size: 10, 15, or 20 point track.

        Returns:
            The new ThreadTrack.
        """
        if track_size not in (10, 15, 20):
            raise ValueError(f"Track size must be 10, 15, or 20, got {track_size}.")
        track = ThreadTrack(name=name, track_size=track_size)
        self.tracks[name] = track
        return track

    def remove_thread(self, name: str) -> bool:
        """Remove a thread track. Returns True if found and removed."""
        if name in self.tracks:
            del self.tracks[name]
            return True
        return False

    def advance_progress(self, name: str, amount: int) -> DiscoveryResult | None:
        """
        Directly advance a thread's progress by an amount.
        Checks for flashpoint thresholds and conclusion.
        """
        track = self.tracks.get(name)
        if not track or track.is_concluded:
            return None

        old_progress = track.progress
        track.progress += amount

        # Check for flashpoint crossing
        is_flashpoint = False
        for threshold in track.flashpoint_thresholds:
            if old_progress < threshold <= track.progress:
                track.flashpoints_triggered += 1
                is_flashpoint = True

        # Check for conclusion
        is_concluded = False
        if track.progress >= track.conclusion_point:
            track.is_concluded = True
            is_concluded = True

        return DiscoveryResult(
            roll_result=f"Manual +{amount}",
            progress_added=amount,
            is_flashpoint=is_flashpoint,
            is_concluded=is_concluded,
            new_progress=track.progress,
            track_size=track.track_size,
        )

    def discovery_check(self, name: str) -> DiscoveryResult | None:
        """
        Perform a Discovery Check on a thread.

        Rolls on the Thread Discovery Check table and advances
        the thread's progress accordingly.

        Args:
            name: Thread name.

        Returns:
            DiscoveryResult or None if thread not found/already concluded.
        """
        track = self.tracks.get(name)
        if not track or track.is_concluded:
            return None

        # Roll on the discovery table (1d10 + current progress)
        roll_value = dice.roll_d10() + track.progress
        entry = dice.pick_weighted(DISCOVERY_TABLE, roll_value)

        label = entry[0]
        progress_add = entry[2]
        is_table_flashpoint = "Flashpoint" in label

        old_progress = track.progress
        track.progress += progress_add

        # Check for flashpoint thresholds crossed
        threshold_flashpoint = False
        for threshold in track.flashpoint_thresholds:
            if old_progress < threshold <= track.progress:
                track.flashpoints_triggered += 1
                threshold_flashpoint = True

        is_flashpoint = is_table_flashpoint or threshold_flashpoint

        # Check for conclusion
        is_concluded = False
        if track.progress >= track.conclusion_point:
            track.is_concluded = True
            is_concluded = True

        return DiscoveryResult(
            roll_result=label,
            progress_added=progress_add,
            is_flashpoint=is_flashpoint,
            is_concluded=is_concluded,
            new_progress=track.progress,
            track_size=track.track_size,
        )

    def get_track(self, name: str) -> ThreadTrack | None:
        """Get a thread track by name."""
        return self.tracks.get(name)

    def list_tracks(self) -> list[ThreadTrack]:
        """Return all thread tracks."""
        return list(self.tracks.values())

    def status_summary(self) -> str:
        """Return a formatted summary of all tracks."""
        if not self.tracks:
            return "No thread tracks active."
        return "\n".join(str(track) for track in self.tracks.values())
