# Math and Compliance Traceability

| Requirement | Formula/rule | Code | Automated evidence | Release artifact |
| --- | --- | --- | --- | --- |
| 6×5 grid | Six reels, five rows | `game_config.py` dimensions | Hardline config test | Config/book reveal events |
| Scatter pay | Pay by symbol count ≥8 | `game_config.py`, shared `scatter.py` | Paytable boundary vectors | MDS and config |
| Wild substitution | W substitutes paying symbols | shared symbol/scatter calculation | Seven H1 + W direct-board vector | MDS |
| Tumbles | Remove win positions and refill | `gamestate.py`, shared `tumble.py` | Deterministic bonus book test | Book event transcript |
| Trigger/retrigger | Explicit scatter tables | `game_config.py` | Trigger table assertions | MDS/config |
| Hardline meter | `meter=min(10,meter+points)` | `game_executables.py` | Threshold/cap unit tests | `hardlineMeter` events |
| Tier multiplier | `1+tier+tumble increments` | `game_executables.py` | 2→3 meter/2×→4× vector | Book win metadata |
| No board multiplier | Combination × global only | `game_executables.py` | Event package lacks board multiplier event | Books/event type report |
| Wincap | `min(round win,5000×)` | shared wincap plus WCAP force reel | Forced max-win smoke; package validator | 500000-unit books/LUT |
| Mode RTP | weighted payout / weight / cost | optimizer + validator | Exact LUT recomputation | `release-validation.json` |
| Determinism | same sim/config → same book | state seed/reset and books | Byte-structure equality test | Immutable books/hashes |
| Event monotonicity | index = prior index + 1 | event writers | Every compressed book validated | Validation report |
| Handler parity | every generated type has handler | TS handler map + validator | Publish validator handler scan | CI log/report |
| Integer API amounts | integer minor units | RGS contract | Contract invariant validator | `stake-rgs-v1.json` |
| Recovery cursor | monotonic, awaited | RGS contract boundary | Contract invariant validator; staging pending | Recovery/staging matrix |
| RNG ownership | RGS live selection; offline books | system boundary docs | Secret/server-seed prohibition invariant | PAR/RNG narrative |
| Integrity | SHA-256 per artifact | manifest/package validators | CI manifest refuses dirty tree | Manifest and report |

## GLI responsibility mapping

This is an engineering allocation, not a certification claim.

| Control area | Hardline provider | Stake RGS/operator | Laboratory evidence |
| --- | --- | --- | --- |
| Game rules/paytable disclosure | MDS/PAR and version control | Present approved rules | Rules-to-code review |
| Theoretical RTP | Books, LUT, exact calculator | Select only approved package | Independent recomputation |
| RNG unpredictability/live selection | No live RNG claim | RNG/seed/nonce and weighted selection | RNG source/design and statistical testing |
| Outcome mapping | Deterministic book/event mapping | Bind selection to version/book | Replay and hash verification |
| Financial transaction | Emit wager mode/cost contract | Debit, credit, balance, ledger | Duplicate/timeout/reconciliation tests |
| Interrupted game | Deterministic event transcript | Persist round/cursor | Disconnect matrix |
| Maximum payout | 5000× cap in books | Enforce selected package/credit | Reachability and over-cap scan |
| Change control | Commit/submodule/config/artifact hashes | Deployment approval/version routing | Chain of custody |
| Malfunction | Detect schema/hash/event mismatch | Resolve authoritative session/ledger | Fault-injection evidence |
| Provably Fair claim | Package hashes and deterministic replay | Commit/reveal and public verifier if offered | Protocol and implementation review |

## Open evidence

- Stake signatures and endpoint semantics.
- Final-profile generated candidate statistics.
- Independent laboratory RNG and source-code review.
- Stake staging logs for every row in `stake-staging-matrix.md`.
