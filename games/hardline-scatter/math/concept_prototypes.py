"""Deterministic directional simulations for Hardline concept selection.

These prototypes compare payout-shape hypotheses. They are not reel-accurate,
do not generate publish books, and must never be used as certification evidence.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from dataclasses import asdict, dataclass
from pathlib import Path


TARGET_RTP = 0.97
WINCAP = 5000.0


@dataclass(frozen=True)
class Concept:
    key: str
    name: str
    base_hit_probability: float
    base_mean: float
    base_sigma: float
    bonus_probability: float
    bonus_mean: float
    bonus_sigma: float
    collector_probability: float = 0.0
    collector_boost: float = 1.0
    threshold_probability: float = 0.0
    threshold_boost: float = 1.0


CONCEPTS = (
    Concept(
        key="A",
        name="Refined persistent multiplier",
        base_hit_probability=0.291,
        base_mean=0.15,
        base_sigma=1.15,
        bonus_probability=1 / 200,
        bonus_mean=3.4,
        bonus_sigma=1.45,
    ),
    Concept(
        key="B",
        name="Bounded multiplier collector",
        base_hit_probability=0.305,
        base_mean=0.12,
        base_sigma=0.95,
        bonus_probability=1 / 210,
        bonus_mean=3.2,
        bonus_sigma=1.15,
        collector_probability=0.36,
        collector_boost=1.8,
    ),
    Concept(
        key="C",
        name="Hardline threshold",
        base_hit_probability=0.30,
        base_mean=0.13,
        base_sigma=1.0,
        bonus_probability=1 / 200,
        bonus_mean=3.3,
        bonus_sigma=1.25,
        threshold_probability=0.22,
        threshold_boost=2.25,
    ),
)


def raw_spin(rng: random.Random, concept: Concept) -> tuple[float, bool]:
    win = 0.0
    if rng.random() < concept.base_hit_probability:
        win += rng.lognormvariate(concept.base_mean, concept.base_sigma)

    bonus = rng.random() < concept.bonus_probability
    if bonus:
        bonus_win = rng.lognormvariate(concept.bonus_mean, concept.bonus_sigma)
        if rng.random() < concept.collector_probability:
            bonus_win *= concept.collector_boost
        if rng.random() < concept.threshold_probability:
            bonus_win *= concept.threshold_boost
        win += bonus_win

    return min(win, WINCAP), bonus


def percentile(sorted_values: list[float], quantile: float) -> float:
    index = min(len(sorted_values) - 1, math.floor(quantile * len(sorted_values)))
    return sorted_values[index]


def simulate(concept: Concept, spins: int, seed: int) -> dict[str, object]:
    rng = random.Random(f"{seed}:{concept.key}")
    raw = [raw_spin(rng, concept) for _ in range(spins)]
    raw_rtp = sum(win for win, _ in raw) / spins
    scale = TARGET_RTP / raw_rtp
    wins = [min(win * scale, WINCAP) for win, _ in raw]
    ordered = sorted(wins)
    non_zero = sum(win > 0 for win in wins)
    bonuses = sum(triggered for _, triggered in raw)

    return {
        "concept": asdict(concept),
        "spins": spins,
        "seed": seed,
        "normalization_scale": round(scale, 8),
        "rtp": round(sum(wins) / spins, 6),
        "standard_deviation": round(statistics.pstdev(wins), 6),
        "zero_win_probability": round(1 - non_zero / spins, 6),
        "non_zero_hit_rate": round(spins / non_zero, 4),
        "bonus_frequency": round(spins / bonuses, 4),
        "p95": round(percentile(ordered, 0.95), 4),
        "p99": round(percentile(ordered, 0.99), 4),
        "p999": round(percentile(ordered, 0.999), 4),
        "max_observed": round(ordered[-1], 4),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spins", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=20260718)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.spins < 10_000:
        raise SystemExit("--spins must be at least 10,000")

    report = {
        "purpose": "directional concept comparison; not certification evidence",
        "target_rtp": TARGET_RTP,
        "results": [simulate(concept, args.spins, args.seed) for concept in CONCEPTS],
    }
    payload = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload)
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
