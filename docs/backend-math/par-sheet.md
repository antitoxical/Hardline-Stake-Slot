# PAR Sheet — Hardline Threshold 1.0.0

Status: engineering package generated from the smoke book set and optimized
LUT. Final submission must be regenerated from a clean `final` CI profile and
signed by Stake/laboratory.

## Game model

- 6×5 scatter-pay tumbles.
- Paying symbols: H1–H4, L1–L4.
- Special symbols: substituting wild `W`, free-spin scatter `S`, non-paying
  Hardline charge `M`.
- Minimum combination: 8 symbols anywhere.
- Maximum round win: 5000×.
- Rules, paytable, triggers, multiplier order, and normative vectors:
  `math-design-specification.md`.

## Published modes

| Mode | Cost | Exact weighted RTP | Average payout | Max win |
| --- | ---: | ---: | ---: | ---: |
| Base | 1× | 97.0000% | 0.97× | 5000× |
| Bonus buy | 200× | 97.0000% | 194× base stake | 5000× |

The bonus-buy RTP is `194 / 200 = 97%`. It guarantees feature entry, not a
positive result relative to the 200× purchase price.

## Optimizer contribution targets

Base mode:

- base-game fence: 59 percentage points RTP;
- naturally triggered feature fence: 37 percentage points;
- maximum-win fence: 1 percentage point.

Bonus-buy mode:

- ordinary feature fence: 96 percentage points RTP;
- maximum-win fence: 1 percentage point.

These are optimizer constraints. The exact total is independently recomputed
from published integer LUT weights and book payouts.

## Exact package metrics

| Metric | Base | Bonus buy |
| --- | ---: | ---: |
| Non-zero hit rate | 1 / 3.4398 | 1 / 1.0000 |
| Natural/guaranteed feature frequency | 1 / 199.92 | 1 / 1 |
| Expected free spins per wager | 0.0674 | 15.1521 |
| Expected spins conditional on base feature | ~13.47 | 15.1521 |
| Maximum observed feature duration | 33 | 35 |
| Exact max-win frequency | 1 / 500,000 | 1 / 2,500 |
| Book-set standard deviation | 9.490 | 205.846 |
| Zero-win probability | 70.9% | 0% in generated book set |

The 10M-per-mode independent LUT replay produced:

- Base RTP 97.190784%, 95% CI [96.578519%, 97.803049%].
- Bonus RTP 97.048988%, 95% CI [96.985115%, 97.112861%].

The exact 97% RTP lies inside both intervals. Full machine-readable evidence is
`release-validation.json`.

## Rounding and cap

- Books and events serialize amounts in integer hundredths of a wager
  multiplier.
- Internal paytable arithmetic precedes serialization.
- Final value uses `round(min(value, remaining cap) × 100)`.
- No book or LUT payout exceeds 500000 units.
- Every LUT payout equals the referenced book `payoutMultiplier`; every final
  book event equals that payout.

## RNG and selection

Python deterministic pseudorandom generation creates an offline candidate book
set. The optimizer assigns integer weights. In production, Stake RGS owns
authoritative weighted selection, session/nonce handling, wallet mutation, and
any Provably Fair seed protocol. The client and package do not contain a server
seed.

Package integrity is bound by SHA-256 hashes in
`release-manifest.draft.json` and `release-validation.json`. The draft manifest
records a dirty engineering worktree and is not release evidence; CI refuses a
release manifest from a dirty checkout.

## Known release limitations

1. Current generated books use the 10k-per-mode smoke profile; the manual
   `final` CI profile (10M generated candidates/mode) remains the submission
   gate.
2. Stake staging endpoint semantics marked in `stake-rgs-contract.md` require
   confirmation.
3. Product and laboratory signatures are not represented by repository files.
4. The Hardline meter has contract-level frontend state but presentation is
   intentionally deferred to the frontend phase.
