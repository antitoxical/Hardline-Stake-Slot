# Shared contracts

Transport-level types shared by the Hardline client, RGS contract tests, and
release tooling live here. Game-specific event payloads remain next to the game
under `games/hardline-scatter/client/src/game`.

The machine-readable Stake boundary remains authoritative in
`contracts/stake-rgs-v1.json`; this package must not redefine wallet,
idempotency, seed, or outcome-selection ownership.
