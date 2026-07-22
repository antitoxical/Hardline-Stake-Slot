# Hardline Stake Slot

Hardline Studios slot built on the Stake Engine Math SDK and Web SDK.

## Repository layout

- `math-sdk/math-sdk` — pinned Stake Engine Math SDK submodule and the
  `games/hardline_scatter` math package.
- `web-sdk/web-sdk` — pinned Stake Engine Web SDK submodule and the
  `apps/hardline-scatter` presentation client.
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
```

Pinned tool versions are recorded in `.tool-versions`. The Math SDK requires
Python 3.12; the Web SDK requires Node 22.16 and pnpm 10.5.

## Math workflow

```sh
cd math-sdk/math-sdk
make setup
make test
make run GAME=hardline_scatter
```

Release generation must use the frozen profile and preserve the root commit,
both submodule SHAs, toolchain versions, simulation seed, and generated
artifact hashes in the release manifest.
