#!/usr/bin/env python3
"""Validate immutable Stake publish books, LUT parity, and handler coverage."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path

import numpy
import zstandard


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_books(path: Path) -> tuple[dict[int, dict[str, int | bool]], set[str], int]:
    books: dict[int, dict[str, int | bool]] = {}
    event_types: set[str] = set()
    max_events = 0
    with path.open("rb") as compressed:
        reader = zstandard.ZstdDecompressor().stream_reader(compressed)
        with io.TextIOWrapper(reader, encoding="utf-8") as lines:
            for line_number, line in enumerate(lines, 1):
                book = json.loads(line)
                book_id = int(book["id"])
                if book_id in books:
                    raise ValueError(f"{path}: duplicate book id {book_id}")
                events = book["events"]
                indices = [event["index"] for event in events]
                if indices != list(range(len(events))):
                    raise ValueError(
                        f"{path}:{line_number}: non-monotonic event indices"
                    )
                if not events or events[-1]["type"] != "finalWin":
                    raise ValueError(f"{path}:{line_number}: missing finalWin")
                payout = int(book["payoutMultiplier"])
                if int(events[-1]["amount"]) != payout:
                    raise ValueError(
                        f"{path}:{line_number}: finalWin/book payout mismatch"
                    )
                books[book_id] = {
                    "payout": payout,
                    "event_count": len(events),
                    "free_spins": sum(
                        event["type"] == "updateFreeSpin" for event in events
                    ),
                    "has_feature": any(
                        event["type"] == "freeSpinTrigger" for event in events
                    ),
                }
                event_types.update(event["type"] for event in events)
                max_events = max(max_events, len(events))
    return books, event_types, max_events


def read_lut(path: Path) -> list[tuple[int, int, int]]:
    with path.open(newline="") as stream:
        rows = [(int(a), int(b), int(c)) for a, b, c in csv.reader(stream)]
    if any(weight <= 0 for _, weight, _ in rows):
        raise ValueError(f"{path}: LUT weights must be positive")
    return rows


def handler_types(path: Path) -> set[str]:
    source = path.read_text()
    return set(re.findall(r"^\s*([A-Za-z]\w*):\s*async\b", source, re.MULTILINE))


def monte_carlo(
    lut: list[tuple[int, int, int]], cost: float, spins: int, seed: int
) -> dict[str, object]:
    rng = numpy.random.default_rng(seed)
    weights = numpy.array([weight for _, weight, _ in lut], dtype=numpy.float64)
    probabilities = weights / weights.sum()
    payouts = numpy.array([payout for _, _, payout in lut], dtype=numpy.float64)
    sample_sum = 0.0
    sample_square_sum = 0.0
    non_zero = 0
    max_observed = 0.0
    remaining = spins
    while remaining:
        size = min(remaining, 1_000_000)
        sample = rng.choice(payouts, size=size, p=probabilities)
        sample_sum += float(sample.sum())
        sample_square_sum += float(numpy.square(sample).sum())
        non_zero += int(numpy.count_nonzero(sample))
        max_observed = max(max_observed, float(sample.max()))
        remaining -= size

    mean = sample_sum / spins
    variance = max(0.0, sample_square_sum / spins - mean * mean)
    standard_error_rtp = variance**0.5 / spins**0.5 / (cost * 100)
    rtp = mean / (cost * 100)
    return {
        "spins": spins,
        "seed": seed,
        "rtp": round(rtp, 10),
        "rtp_95_ci": [
            round(rtp - 1.96 * standard_error_rtp, 10),
            round(rtp + 1.96 * standard_error_rtp, 10),
        ],
        "non_zero_hit_rate": round(spins / non_zero, 6) if non_zero else None,
        "max_observed_units": int(max_observed),
    }


def validate_mode(
    root: Path,
    mode: dict[str, object],
    monte_carlo_spins: int,
    monte_carlo_seed: int,
) -> dict[str, object]:
    name = str(mode["name"])
    cost = float(mode["cost"])
    book_path = root / str(mode["events"])
    lut_path = root / str(mode["weights"])
    books, event_types, max_events = read_books(book_path)
    lut = read_lut(lut_path)

    for book_id, _, payout in lut:
        if book_id not in books:
            raise ValueError(f"{name}: LUT references missing book {book_id}")
        if books[book_id]["payout"] != payout:
            raise ValueError(f"{name}: LUT/book payout mismatch for {book_id}")

    total_weight = sum(weight for _, weight, _ in lut)
    weighted_payout = sum(weight * payout for _, weight, payout in lut)
    exact_rtp = weighted_payout / total_weight / (cost * 100)
    max_payout = max(int(book["payout"]) for book in books.values())
    if max_payout > 500_000:
        raise ValueError(f"{name}: over-cap payout {max_payout}")
    non_zero_weight = sum(
        weight for book_id, weight, _ in lut if int(books[book_id]["payout"]) > 0
    )
    max_win_weight = sum(
        weight
        for book_id, weight, _ in lut
        if int(books[book_id]["payout"]) == 500_000
    )
    feature_weight = sum(
        weight
        for book_id, weight, _ in lut
        if bool(books[book_id]["has_feature"])
    )
    weighted_free_spins = sum(
        weight * int(books[book_id]["free_spins"]) for book_id, weight, _ in lut
    )

    result = {
        "name": name,
        "cost": cost,
        "book_count": len(books),
        "lut_rows": len(lut),
        "exact_weighted_rtp": round(exact_rtp, 10),
        "max_payout_units": max_payout,
        "exact_non_zero_hit_rate": round(total_weight / non_zero_weight, 8),
        "exact_max_win_frequency": (
            round(total_weight / max_win_weight, 4) if max_win_weight else None
        ),
        "exact_feature_frequency": (
            round(total_weight / feature_weight, 4) if feature_weight else None
        ),
        "expected_free_spins_per_wager": round(
            weighted_free_spins / total_weight, 6
        ),
        "max_free_spins_in_book": max(
            int(book["free_spins"]) for book in books.values()
        ),
        "max_event_count": max_events,
        "event_types": sorted(event_types),
        "files": {
            book_path.name: sha256(book_path),
            lut_path.name: sha256(lut_path),
        },
    }
    if monte_carlo_spins:
        result["independent_lut_monte_carlo"] = monte_carlo(
            lut, cost, monte_carlo_spins, monte_carlo_seed
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("publish_dir", type=Path)
    parser.add_argument("--handler", type=Path)
    parser.add_argument("--target-rtp", type=float, default=0.97)
    parser.add_argument("--tolerance", type=float, default=0.0001)
    parser.add_argument("--monte-carlo-spins", type=int, default=0)
    parser.add_argument("--monte-carlo-seed", type=int, default=20260718)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    publish_dir = args.publish_dir.resolve()
    index_path = publish_dir / "index.json"
    index = json.loads(index_path.read_text())
    modes = [
        validate_mode(
            publish_dir,
            mode,
            args.monte_carlo_spins,
            args.monte_carlo_seed + mode_index,
        )
        for mode_index, mode in enumerate(index["modes"])
    ]

    for mode in modes:
        if abs(mode["exact_weighted_rtp"] - args.target_rtp) > args.tolerance:
            raise ValueError(
                f"{mode['name']}: RTP {mode['exact_weighted_rtp']} outside tolerance"
            )
        monte_carlo_result = mode.get("independent_lut_monte_carlo")
        if monte_carlo_result:
            lower, upper = monte_carlo_result["rtp_95_ci"]
            if not lower <= mode["exact_weighted_rtp"] <= upper:
                raise ValueError(
                    f"{mode['name']}: exact RTP outside Monte Carlo 95% CI"
                )

    all_event_types = set().union(*(mode["event_types"] for mode in modes))
    if args.handler:
        missing = all_event_types - handler_types(args.handler)
        if missing:
            raise ValueError(f"frontend handler missing event types: {sorted(missing)}")

    report = {
        "schema_version": 1,
        "index_sha256": sha256(index_path),
        "target_rtp": args.target_rtp,
        "tolerance": args.tolerance,
        "modes": modes,
        "status": "pass",
    }
    payload = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload)
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
