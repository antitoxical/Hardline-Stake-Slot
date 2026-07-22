# External Stake SDKs

`packages/math-sdk` and `packages/web-sdk` are Hardline forks of the StakeEngine
SDKs. Upstream remotes stay available inside each submodule for sync.
The intended release model is to leave game code outside both SDKs.

Game-specific code must not be committed to either fork:

- Math game source and tests live in `../games/hardline-scatter/math`.
- Web game source and assets live in `../games/hardline-scatter/client`.

The Math SDK bridge is created locally and in CI by
`../scripts/bootstrap-math.sh`. The bridge is ignored through the submodule's
local Git exclude file, so it does not affect a release dirty-state check.

## Fork patch ownership

The current working trees contain the following shared changes. They must be
committed to approved Hardline forks (or upstreamed) before release, each with
a source StakeEngine base SHA and an upstream-sync note:

- Math SDK: `Makefile`, `requirements.txt`,
  `optimization_program/src/setup.toml`, `src/calculations/board.py`,
  `src/calculations/statistics.py`, `src/calculations/symbol.py`,
  `src/config/betmode.py`, `src/config/config.py`, and
  `src/wins/win_manager.py`.
- Web SDK: `packages/components-shared/src/components/Authenticate.svelte`,
  `packages/rgs-requests/src/rgs-requests.ts`, and `pnpm-lock.yaml`.

Do not release from a locally modified SDK submodule. Forks live at
`antitoxical/math-sdk` and `antitoxical/web-sdk`; transfer them to
`HardlineStudios` later if needed. Require clean submodules before generating
the immutable manifest.
