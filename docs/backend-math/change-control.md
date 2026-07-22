# Math Release Change Control

## Release procedure

1. Approve the versioned MDS and close or explicitly waive every open
   requirement in traceability.
2. Commit the root and both submodules; no untracked game code is permitted.
3. Run the manual `backend-math` workflow with profile `final`.
4. Require unit vectors, RGS contract invariants, SDK checks, optimization,
   package parity, 10M independent LUT replay, and clean manifest to pass.
5. Review exact RTP, tails, feature duration, max-win reachability, and hashes.
6. Sign the manifest and record artifact storage/deployment identifiers outside
   the repository using Stake's approved signing/chain-of-custody system.
7. Deploy the exact hashed package to staging and execute the acceptance matrix.
8. Product, Game Math, Backend/RGS, QA, and Compliance approve promotion.

## Change classification

- Rules/paytable/reels/weights/cost/RTP/cap/event semantic change: new math
  version, full generation, PAR, validation, and staging.
- Toolchain/optimizer change affecting bytes or weights: new math version and
  full validation.
- Documentation-only correction with no semantic change: patch version and
  reviewed traceability update.
- Frontend-only presentation change: cannot alter, synthesize, skip, or reorder
  authoritative math events; handler parity and recovery tests remain required.

## Rollback

- Never mutate an artifact under an existing game/version identifier.
- Preserve the prior signed package, index, manifest, PAR, and staging evidence.
- Route new sessions to the prior approved version.
- Existing active rounds remain pinned to the version that selected their book.
- Reconcile all active rounds before retiring a bad version.
- Record reason, affected hashes, deployment window, and ledger/session impact.

## Current 1.0.0 engineering release notes

- Selected Hardline Threshold over persistent-board-multiplier and collector
  alternatives.
- Replaced final board multiplier with bounded meter thresholds 3/6/10.
- Added `hardlineMeter` deterministic event and recovery state.
- Reinterpreted `M` as bounded charge 1/2/3.
- Added deterministic max-win reel used only by the max-win generation fence.
- Added RGS contract, package/hash/LUT validators, 10M replay validation, CI,
  PAR, and traceability.

## Known limitations

- Current checked evidence is a smoke generation, not a signed final release.
- Stake private idempotency, checkpoint, precision, and error semantics remain
  confirmation gates.
- No claim of GLI certification or Stake acceptance is made by these files.
- Frontend visual treatment for the meter is deferred.
