# Repository and Toolchain Freeze

## Pinned inputs

- Math SDK fork pin: `antitoxical/math-sdk` at
  `42d67b90f82bb33a8b614feba23d364b03502b9c` (base `StakeEngine/math-sdk@403c9fa`)
- Web SDK fork pin: `antitoxical/web-sdk` at
  `7243ddcd8ebc5a4395826306c2e77dbf147d48a2` (base `StakeEngine/web-sdk@1843d60`)
- Python: 3.12.13
- Rust/Cargo: 1.96.0
- Node: 22.16.0
- pnpm: 10.5.0 (from Web SDK package manager declaration)

`.gitmodules` maps `packages/math-sdk` and `packages/web-sdk` to Hardline forks
(`antitoxical/math-sdk`, `antitoxical/web-sdk`). Each submodule keeps an
`upstream` remote pointing at StakeEngine for sync. Release CI checks out
recursively and records actual SHAs, so this document is descriptive; the
gitlinks and manifest remain authoritative.

## Shared SDK patch register

The game requires one shared Math SDK extension:

- `src/calculations/symbol.py`: add the bounded `charge` symbol attribute and
  flag. It carries no payout and exists to serialize the Hardline meter input.

All other Hardline behavior remains in the parent-owned
`games/hardline-scatter/math` directory. `scripts/bootstrap-math.sh` bridges this
directory into the SDK's required `games/hardline_scatter` convention for local
and CI execution. Before upgrading the fork, rebase or upstream this extension
and rerun all tests/package validation.

Contract-only Web SDK changes are limited to:

- `RawSymbol.charge`;
- `hardlineMeter` book event type;
- non-visual meter/tier recovery state and handler.

Visual meter implementation remains outside this backend/math phase.

## Generated artifact policy

Math SDK `library/` output, temporary multiprocessing files, optimizer output,
books, LUTs, and local virtual environments stay ignored. A release workflow
uploads generated files as immutable CI artifacts together with:

- exact submodule/root commits and dirty-state check;
- SHA-256 hashes;
- profile and deterministic simulation-ID convention;
- package validation, statistics, PAR, and staging evidence.

Do not commit generated books as source. Do commit the MDS, tests, machine
contract, validator code, PAR, and summarized evidence.

## Clean-clone gate

```sh
git clone --recurse-submodules <url>
cd Hardline-Stake-Slot
./scripts/bootstrap-math.sh
cd packages/math-sdk && make setup && make test
```

The release-manifest command intentionally fails if root or either submodule is
dirty. Current local evidence uses a manifest named `draft` because the
implementation changes are not yet committed.
