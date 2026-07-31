"""Hardline-specific extension point for shared executable calculations."""

from src.executables.executables import Executables


class GameCalculations(Executables):
    """Reserved for pure Hardline calculations shared by game executables."""
