#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SDK_ROOT="$ROOT/packages/math-sdk"
GAME_SOURCE="$ROOT/games/hardline-scatter/math"
GAME_LINK="$SDK_ROOT/games/hardline_scatter"
TEST_SOURCE="$GAME_SOURCE/tests"
TEST_LINK="$SDK_ROOT/tests/hardline_scatter"

ensure_link() {
	local link_path="$1"
	local target_path="$2"

	if [[ -L "$link_path" ]]; then
		if [[ -e "$link_path" ]]; then
			local existing_target
			existing_target="$(cd "$(dirname "$link_path")" && cd "$(readlink "$link_path")" && pwd)"
			if [[ "$existing_target" == "$target_path" ]]; then
				return
			fi
		fi
		rm "$link_path"
	elif [[ -e "$link_path" ]]; then
		echo "Refusing to replace non-symlink path: $link_path" >&2
		exit 1
	fi

	ln -s "$target_path" "$link_path"
}

exclude_bridge_path() {
	local pattern="$1"
	local exclude_file
	exclude_file="$(git -C "$SDK_ROOT" rev-parse --git-path info/exclude)"
	if [[ "$exclude_file" != /* ]]; then
		exclude_file="$SDK_ROOT/$exclude_file"
	fi
	mkdir -p "$(dirname "$exclude_file")"
	touch "$exclude_file"
	grep -Fqx "$pattern" "$exclude_file" || printf '%s\n' "$pattern" >> "$exclude_file"
}

[[ -d "$SDK_ROOT" ]] || { echo "Math SDK is missing: $SDK_ROOT" >&2; exit 1; }
[[ -d "$GAME_SOURCE" ]] || { echo "Game source is missing: $GAME_SOURCE" >&2; exit 1; }
[[ -d "$TEST_SOURCE" ]] || { echo "Game tests are missing: $TEST_SOURCE" >&2; exit 1; }

ensure_link "$GAME_LINK" "$GAME_SOURCE"
ensure_link "$TEST_LINK" "$TEST_SOURCE"
exclude_bridge_path "/games/hardline_scatter"
exclude_bridge_path "/tests/hardline_scatter"

echo "Hardline Math SDK bridge is ready."
