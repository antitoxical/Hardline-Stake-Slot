from game_executables import *
from src.events.events import update_freespin_event, update_global_mult_event
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):
    """
    This class is is used to override or extend universal state.py functions.
    e.g: A specific game may have custom book properties to reset
    """

    def reset_book(self):
        # Reset global values used across multiple projects
        super().reset_book()
        # Reset parameters relevant to local game only
        self.tumble_win = 0
        self.hardline_meter = 0
        self.hardline_tier_bonus = 0

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.hardline_meter = 0
        self.hardline_tier_bonus = 0
        self.global_multiplier = 1

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"M": [self.assign_charge_property]}

    def assign_charge_property(self, symbol):
        """Assign the bounded Hardline meter charge carried by an M symbol."""
        charge_value = get_random_outcome(
            self.get_current_distribution_conditions()["charge_values"][self.gametype]
        )
        symbol.assign_attribute({"charge": charge_value})

    def check_game_repeat(self):
        """Verify final win matches required betmode conditions."""
        if self.repeat == False:
            win_criteria = self.get_current_betmode_distributions().get_win_criteria()
            if win_criteria is not None and self.final_win != win_criteria:
                self.repeat = True
