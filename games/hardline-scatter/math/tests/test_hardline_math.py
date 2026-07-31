from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace


GAME_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GAME_DIR))

from concept_prototypes import CONCEPTS, simulate  # noqa: E402
from game_config import GameConfig  # noqa: E402
from gamestate import GameState  # noqa: E402
from src.calculations.scatter import Scatter  # noqa: E402
from src.calculations.symbol import Symbol, SymbolDefinition  # noqa: E402


class BookStub:
    def __init__(self):
        self.events = []

    def add_event(self, event):
        self.events.append(event)


def executable(meter=0, tier=0, global_multiplier=1):
    instance = GameState.__new__(GameState)
    instance.config = SimpleNamespace(
        hardline_thresholds={3: 1, 6: 2, 10: 3},
        hardline_meter_cap=10,
    )
    instance.hardline_meter = meter
    instance.hardline_tier_bonus = tier
    instance.global_multiplier = global_multiplier
    instance.book = BookStub()
    return instance


def test_paytable_boundaries_and_free_spin_tables():
    config = GameConfig()
    assert config.paytable[(8, "L4")] == 0.1
    assert config.paytable[(8, "H1")] == 3.0
    assert config.paytable[(30, "H1")] == 60.0
    assert config.freespin_triggers[config.basegame_type][3] == 8
    assert config.freespin_triggers[config.freegame_type][2] == 3
    assert config.special_symbols["charge"] == ["M"]


def test_wild_substitutes_into_scatter_pay():
    config = GameConfig()

    def make_symbol(name):
        paytable = config.paytable if name.startswith(("H", "L")) else None
        return Symbol(SymbolDefinition(name, config, paytable))

    names = ["H1"] * 7 + ["W"] + ["S"] * 22
    board = [
        [make_symbol(names[reel * 5 + row]) for row in range(5)]
        for reel in range(6)
    ]
    result = Scatter.get_scatterpay_wins(config, board)
    h1_win = next(win for win in result["wins"] if win["symbol"] == "H1")
    assert h1_win["win"] == 3.0
    assert len(h1_win["positions"]) == 8


def test_threshold_crossing_applies_to_next_tumble_multiplier():
    state = executable(meter=2, tier=0, global_multiplier=2)
    state.update_global_mult()
    assert state.hardline_meter == 3
    assert state.hardline_tier_bonus == 1
    assert state.global_multiplier == 4
    assert [event["type"] for event in state.book.events] == [
        "hardlineMeter",
        "updateGlobalMult",
    ]


def test_meter_is_monotonic_and_capped():
    state = executable(meter=9, tier=2, global_multiplier=5)
    state.add_hardline_meter(3, source="chargeSymbols", apply_tier_now=False)
    assert state.hardline_meter == 10
    assert state.hardline_tier_bonus == 3
    assert state.global_multiplier == 5
    assert state.book.events[0]["added"] == 1

    state.add_hardline_meter(2, source="winningTumble", apply_tier_now=True)
    assert state.hardline_meter == 10
    assert state.hardline_tier_bonus == 3
    assert state.global_multiplier == 5
    assert state.book.events[1]["added"] == 0


def test_prototype_simulation_is_seed_deterministic():
    first = simulate(CONCEPTS[2], spins=10_000, seed=20260718)
    second = simulate(CONCEPTS[2], spins=10_000, seed=20260718)
    assert first == second
    assert first["rtp"] == 0.97


def test_bonus_book_is_deterministic_for_simulation_id():
    config = GameConfig()

    def generate():
        state = GameState(config)
        state.betmode = "bonus"
        state.criteria = "freegame"
        state.run_spin(42)
        return state.book.to_json(), state.final_win

    assert generate() == generate()


def test_forced_wincap_book_is_reachable_and_capped():
    config = GameConfig()
    state = GameState(config)
    state.betmode = "base"
    state.criteria = "wincap"
    state.run_spin(7)
    assert state.final_win == config.wincap
    assert state.wincap_triggered
    assert state.book.events[-1] == {
        "index": len(state.book.events) - 1,
        "type": "finalWin",
        "amount": 500_000,
    }
