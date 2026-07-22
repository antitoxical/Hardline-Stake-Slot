# Math Design Specification — Hardline Threshold

Version: 1.0.0  
Status: Engineering baseline; Product, Game Math, and Compliance signatures
remain release-gate evidence.  
Math release ID: `hardline_scatter/1.0.0`

## Game and wager

- Grid: 6 reels × 5 visible rows.
- One selected stake funds one complete base round and any awarded free spins.
- All wins are wager multipliers. Event/API amounts are integer hundredths of a
  wager multiplier.
- Base mode cost: 1×.
- Bonus-buy mode cost: 200×; it guarantees bonus entry but not a win.
- Target theoretical RTP: 97.00% for each published mode.
- Maximum total round win: 5000× for every mode.

## Symbols and scatter pays

Paying symbols are `H1`, `H2`, `H3`, `H4`, `L1`, `L2`, `L3`, and `L4`.
`W` substitutes for every paying symbol. `S` triggers/retriggers free spins and
does not substitute or pay. `M` is the Hardline charge symbol and does not pay
or substitute.

A paying combination contains at least 8 instances of one symbol, including
substituting wilds, anywhere on the visible grid. A wild can contribute to more
than one evaluated symbol combination. The range containing the final symbol
count determines the pay.

| Symbol | 8 | 9–10 | 11–13 | 14–30 |
| --- | ---: | ---: | ---: | ---: |
| H1 | 3.0 | 7.5 | 15.0 | 60.0 |
| H2 | 2.0 | 5.0 | 10.0 | 40.0 |
| H3 | 1.3 | 3.2 | 7.0 | 30.0 |
| H4 | 1.0 | 2.5 | 6.0 | 20.0 |
| L1 | 0.6 | 1.5 | 4.0 | 10.0 |
| L2 | 0.4 | 1.2 | 3.5 | 8.0 |
| L3 | 0.2 | 0.8 | 2.5 | 5.0 |
| L4 | 0.1 | 0.5 | 1.5 | 4.0 |

## Tumbles

1. Evaluate all scatter-pay wins on the revealed board.
2. Apply the current free-spin global multiplier to each combination.
3. Add all combination wins to the spin and round totals.
4. Remove every position belonging to a win once, collapse symbols, and fill
   from the configured reel source.
5. If the new board wins, repeat from step 1.
6. If there is no win or the round reaches 5000×, end the tumble sequence.

Base-game global multiplier is always 1×.

## Free spins

Base trigger table:

| Scatter count | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Spins | 8 | 12 | 15 | 17 | 19 | 21 | 23 | 24 |

Retrigger table:

| Scatter count | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Added spins | 3 | 5 | 8 | 12 | 14 | 16 | 18 | 20 | 22 |

There is no independent arbitrary duration limit; the round terminates when all
awarded spins finish or the 5000× cap is reached. Simulation evidence must
include the observed and confidence-bounded feature duration tail.

## Hardline Threshold

- Meter starts at zero on bonus entry and persists through retriggers.
- Every completed winning tumble adds one meter point.
- Each `M` visible when a tumble sequence ends adds its assigned charge value
  (1, 2, or 3) once, then the spin ends; an `M` is never collected twice.
- Thresholds are 3, 6, and 10 meter points.
- Tier bonuses are +1, +2, and +3 respectively.
- At the start of each free spin, global multiplier is `1 + tier bonus`.
- Every subsequent winning tumble increments the global multiplier by 1.
- Crossing a threshold during a spin immediately applies only the positive
  tier delta to the next evaluated tumble. Tiers are not multiplied together.
- Meter has a hard maximum of 10. Additional points do not affect payout.

Example: meter 2, global multiplier 2×. A winning tumble advances the meter to
3, tier becomes +1, and the next board evaluates at 4× (one tumble increment
plus the new tier delta).

## Order of operations and cap

For each combination:

`combination win = paytable(count, symbol) × current global multiplier`

Spin win is the sum of combination wins across all tumbles. Round win is base
spin win plus all free-spin wins. No board multiplier is applied.

Internal arithmetic uses exact configured decimal values. Serialized amounts
are `round(min(value, remaining_cap) × 100)` integer units. The final credited
round value is capped at 5000×. Once the cap is reached, no further outcome can
increase the win, and the book emits the cap/final sequence.

## Malfunction and deterministic replay

- Missing configuration, unknown symbols/events, non-monotonic event indices,
  malformed recovery cursors, or book/hash mismatch void presentation and
  enter reconciliation; they never cause client-side reselection.
- A fixed simulation ID/seed, config hash, and toolchain must produce the same
  selected book and ordered event payload.
- Production selection/RNG is owned by Stake RGS. Python `random` is generation
  tooling, not a live production RNG.

## Quantitative release targets

| Metric | Base mode target | Bonus-buy target |
| --- | --- | --- |
| Exact weighted RTP | 0.9700 ± 0.0001 | 0.9700 ± 0.0001 |
| Monte Carlo RTP | Exact RTP within 95% CI | Exact RTP within 95% CI |
| Non-zero hit rate | 1/3.0–1/4.0 | Reported, no hidden guarantee |
| Natural bonus frequency | 1/180–1/230 | 1/1 by construction |
| Zero-win probability | 65–75% | Reported |
| Maximum win | 5000× | 5000× |
| Max-win frequency | Measured, not forced below 1/10M | Measured |
| Expected bonus duration | Measured; target 8–30 spins | Measured |

## Normative test vectors

1. Eight `L4`, no wild: 0.1×.
2. Seven `H1` plus one wild: one 3.0× `H1` combination.
3. Meter 2, global 2×, winning tumble: meter 3 and next multiplier 4×.
4. Meter 5, global 3×, winning tumble: meter 6 and next multiplier 5×.
5. Meter 10 receives three points: remains 10 and tier remains +3.
6. Three base scatters award 8 spins; two free-spin scatters add 3.
7. A 4999.5× accumulated round plus a 2× combination serializes final win as
   500000 and terminates.
8. Same seed/simulation ID/config hash emits byte-equivalent canonical book
   JSON.

## Sign-off

| Role | Owner | Status |
| --- | --- | --- |
| Game Math | Hardline Math Engineering | Prepared |
| Product | Stake/Hardline Product | Pending external signature |
| Compliance | Stake/approved laboratory | Pending external signature |
