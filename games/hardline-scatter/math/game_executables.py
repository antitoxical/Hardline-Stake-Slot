"""

"""

from game_calculations import GameCalculations
from src.calculations.scatter import Scatter
from game_events import send_hardline_meter_event
from src.events.events import (
    set_win_event,
    set_total_event,
    fs_trigger_event,
    update_global_mult_event,
    update_freespin_event,
)


class GameExecutables(GameCalculations):
    """Game specific executable functions. Used for grouping commonly used/repeated applications."""

    def set_end_tumble_event(self):
        """Finalize a tumble sequence and collect final-board charge symbols."""
        if self.gametype == self.config.freegame_type:
            charge = sum(
                symbol.get_attribute("charge")
                for reel in self.board
                for symbol in reel
                if symbol.name == "M"
            )
            if charge:
                self.add_hardline_meter(charge, source="chargeSymbols", apply_tier_now=False)

        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)

    def tier_bonus_for_meter(self, meter: int) -> int:
        """Return the highest unlocked bounded Hardline tier."""
        return max(
            (
                bonus
                for threshold, bonus in self.config.hardline_thresholds.items()
                if meter >= threshold
            ),
            default=0,
        )

    def add_hardline_meter(self, added: int, source: str, apply_tier_now: bool) -> None:
        """Advance the meter and optionally apply the unlocked tier this tumble."""
        if added <= 0:
            return
        previous_meter = self.hardline_meter
        previous_tier = self.hardline_tier_bonus
        self.hardline_meter = min(
            self.config.hardline_meter_cap, self.hardline_meter + int(added)
        )
        self.hardline_tier_bonus = self.tier_bonus_for_meter(self.hardline_meter)
        tier_delta = self.hardline_tier_bonus - previous_tier
        if apply_tier_now and tier_delta > 0:
            self.global_multiplier += tier_delta
        send_hardline_meter_event(
            self, added=self.hardline_meter - previous_meter, source=source
        )

    def update_global_mult(self) -> None:
        """Advance tumble multiplier and the persistent Hardline meter."""
        self.global_multiplier += 1
        self.add_hardline_meter(1, source="winningTumble", apply_tier_now=True)
        update_global_mult_event(self)

    def update_freespin_amount(self, scatter_key: str = "scatter"):
        """Update current and total freespin number and emit event."""
        self.tot_fs = self.config.freespin_triggers[self.gametype][self.count_special_symbols(scatter_key)]
        if self.gametype == self.config.basegame_type:
            basegame_trigger, freegame_trigger = True, False
        else:
            basegame_trigger, freegame_trigger = False, True
        fs_trigger_event(self, basegame_trigger=basegame_trigger, freegame_trigger=freegame_trigger)

    def get_scatterpays_update_wins(self):
        """Return the board since we are assigning the 'explode' attribute."""
        self.win_data = Scatter.get_scatterpay_wins(
            self.config, self.board, global_multiplier=self.global_multiplier
        )  # Evaluate wins, self.board is modified in-place
        Scatter.record_scatter_wins(self)
        self.win_manager.tumble_win = self.win_data["totalWin"]
        self.win_manager.update_spinwin(self.win_data["totalWin"])  # Update wallet

    def update_freespin(self) -> None:
        """Called before a new reveal during freegame."""
        self.fs += 1
        update_freespin_event(self)
        self.global_multiplier = 1 + self.hardline_tier_bonus
        update_global_mult_event(self)
        self.win_manager.reset_spin_win()
        self.win_data = {}
