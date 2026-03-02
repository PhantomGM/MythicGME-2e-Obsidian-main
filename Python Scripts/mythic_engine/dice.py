"""
Simple dice utility for the Mythic GME2e engine.
Provides core rolling functions used across all modules.
"""

import random


def roll(sides: int) -> int:
    """Roll a single die with the given number of sides (1 to sides inclusive)."""
    return random.randint(1, sides)


def roll_d10() -> int:
    """Roll a single d10 (1-10)."""
    return roll(10)


def roll_2d10() -> tuple[int, int]:
    """Roll two d10s and return both values as a tuple."""
    return roll_d10(), roll_d10()


def roll_d100() -> int:
    """Roll a d100 (1-100)."""
    return roll(100)


def pick_random(items: list):
    """Pick a random item from a list."""
    if not items:
        raise ValueError("Cannot pick from an empty list.")
    return random.choice(items)


def pick_weighted(table: list[tuple], roll_value: int, weight_index: int = 1):
    """
    Pick from a weighted table based on a roll value.

    Each entry in the table is a tuple/list where element at weight_index
    is the upper bound threshold. The first entry whose threshold >= roll_value
    is selected.

    Args:
        table: List of entries, each with a threshold at weight_index.
        roll_value: The roll result to compare against thresholds.
        weight_index: Index of the threshold value in each entry.

    Returns:
        The matching table entry.
    """
    for entry in table:
        if entry[weight_index] >= roll_value:
            return entry
    return table[-1]
