"""Mythic GME2e Decision Engine — A probabilistic narrative framework."""

# Lazy import to avoid circular dependencies during module loading.
# Use: from mythic_engine.mythic_gme import MythicGME


def __getattr__(name):
    if name == "MythicGME":
        from .mythic_gme import MythicGME
        return MythicGME
    raise AttributeError(f"module 'mythic_engine' has no attribute {name!r}")


__all__ = ["MythicGME"]
