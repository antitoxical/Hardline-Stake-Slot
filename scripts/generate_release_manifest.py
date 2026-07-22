#!/usr/bin/env python3
"""Create a reproducible manifest for a frozen Hardline math release."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MATH_ROOT = ROOT / "math-sdk" / "math-sdk"
DEFAULT_ARTIFACTS = (
    MATH_ROOT
    / "games"
    / "hardline_scatter"
    / "library"
    / "publish_files"
)
SOURCE_INPUTS = (
    MATH_ROOT / "games" / "hardline_scatter" / "game_config.py",
    MATH_ROOT / "games" / "hardline_scatter" / "game_optimization.py",
    MATH_ROOT / "games" / "hardline_scatter" / "run.py",
    MATH_ROOT / "requirements.txt",
    MATH_ROOT / "optimization_program" / "Cargo.lock",
    ROOT / "docs" / "backend-math" / "math-design-specification.md",
    ROOT / "contracts" / "stake-rgs-v1.json",
)


def command(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_state(path: Path) -> dict[str, object]:
    status = command("git", "status", "--porcelain", cwd=path)
    return {
        "commit": command("git", "rev-parse", "HEAD", cwd=path),
        "dirty": bool(status),
        "status": status.splitlines(),
    }


def build_manifest(artifacts: Path, simulation_seed: str) -> dict[str, object]:
    files = []
    if artifacts.exists():
        for path in sorted(p for p in artifacts.rglob("*") if p.is_file()):
            files.append(
                {
                    "path": str(path.relative_to(ROOT)),
                    "size_bytes": path.stat().st_size,
                    "sha256": sha256(path),
                }
            )

    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "game_id": "hardline_scatter",
        "simulation_seed": simulation_seed,
        "repository": git_state(ROOT),
        "submodules": {
            "math-sdk": git_state(MATH_ROOT),
            "web-sdk": git_state(ROOT / "web-sdk" / "web-sdk"),
        },
        "toolchain": {
            "python": platform.python_version(),
            "rustc": command("rustc", "--version"),
            "cargo": command("cargo", "--version"),
        },
        "source_inputs": {
            str(path.relative_to(ROOT)): sha256(path) for path in SOURCE_INPUTS
        },
        "artifacts": files,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifacts", type=Path, default=DEFAULT_ARTIFACTS)
    parser.add_argument("--simulation-seed", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="Allow a manifest from a dirty worktree (never use for release).",
    )
    args = parser.parse_args()

    manifest = build_manifest(args.artifacts.resolve(), args.simulation_seed)
    dirty = manifest["repository"]["dirty"] or any(
        item["dirty"] for item in manifest["submodules"].values()
    )
    if dirty and not args.allow_dirty:
        raise SystemExit("Refusing to manifest a dirty repository; commit or stash first.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
