# Hardline Stake Slot

Hardline Studios slot built on the Stake Engine Math SDK and Web SDK.

## Repository layout

- `games/hardline-scatter/math` — authoritative Python math, reels, and test
  vectors.
- `games/hardline-scatter/client` — Hardline Svelte/Pixi client.
- `packages/math-sdk` — pinned external Math SDK submodule.
- `packages/web-sdk` — pinned external Web SDK submodule.
- `packages/shared-contracts` — shared book/RGS contract schemas and types.
- `docs/backend-math` — game math, Stake RGS contract, PAR, and release
  evidence maintained independently from frontend design.

The authoritative wager, session, balance, RNG/outcome selection, and ledger
remain in Stake Engine RGS. This repository produces immutable math books,
lookup tables, configuration, integrity hashes, and a deterministic event
transcript.

## Reproducible checkout

```sh
git clone --recurse-submodules <repository-url>
cd Hardline-Stake-Slot
git submodule update --init --recursive
./scripts/bootstrap-math.sh
```

Pinned tool versions are recorded in `.tool-versions`. The Math SDK requires
Python 3.12; the Web SDK requires Node 22.16 and pnpm 10.5.

## Math workflow

```sh
./scripts/bootstrap-math.sh
cd packages/math-sdk
make setup
make test
make run GAME=hardline_scatter
```

## Web workflow

```sh
corepack pnpm install --frozen-lockfile
corepack pnpm run client:dev
corepack pnpm run client:build
```

Release generation must use the frozen profile and preserve the root commit,
both submodule SHAs, toolchain versions, simulation seed, and generated
artifact hashes in the release manifest.
