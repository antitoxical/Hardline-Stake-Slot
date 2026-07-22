#!/usr/bin/env python3
"""Fail CI when the machine-readable Stake RGS contract loses safety rules."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


REQUIRED_OPERATIONS = {"authenticate", "play", "checkpoint", "endRound", "replay"}
REQUIRED_INVARIANTS = {
    "singleInFlightPlay",
    "newPlayBlockedDuringActiveRound",
    "checkpointMonotonic",
    "checkpointAwaited",
    "balanceOnlyFromRgs",
    "blindPlayRetryForbidden",
    "serverSeedInPackageForbidden",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("contract", type=Path)
    args = parser.parse_args()
    contract = json.loads(args.contract.read_text())

    operations = contract.get("operations", {})
    missing_operations = REQUIRED_OPERATIONS - operations.keys()
    if missing_operations:
        raise SystemExit(f"missing operations: {sorted(missing_operations)}")

    invariants = contract.get("invariants", {})
    disabled = sorted(
        name for name in REQUIRED_INVARIANTS if invariants.get(name) is not True
    )
    if disabled:
        raise SystemExit(f"required invariants disabled/missing: {disabled}")

    if operations["play"]["retry"] != "reconcile-before-retry":
        raise SystemExit("play must reconcile before any retry")
    if operations["checkpoint"]["retry"] != "ordered-idempotent":
        raise SystemExit("checkpoint must be ordered and idempotent")
    if contract["amounts"]["representation"] != "integer-minor-units":
        raise SystemExit("RGS amounts must be integer minor units")

    print("Stake RGS contract invariants: pass")


if __name__ == "__main__":
    main()
