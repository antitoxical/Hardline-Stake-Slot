# Hardline Math Concept Comparison

Decision: select **Concept C — Hardline Threshold** for the Math Design
Specification. Preserve the proven 6×5 scatter/tumble foundation while making
the bonus progression specific to Hardline.

## Shared constraints

- 6 reels × 5 visible rows.
- Scatter-pay combinations start at 8 matching paying symbols.
- Server-selected immutable books; deterministic ordered event transcript.
- Target RTP 97%, maximum win 5000×.
- Base non-zero hit-rate target 1 in 3–4.
- Bonus trigger target approximately 1 in 200 base wagers.
- Bonus buy is optional and must use the same maximum win and published RTP.

## Concept A — Refined persistent multiplier

Keep the existing behavior: each winning free-spin tumble increments the global
multiplier; multiplier symbols remaining on the board multiply the completed
spin win.

Advantages:

- smallest implementation and replay risk;
- existing books/events are close to the target;
- easy to tune with the current optimizer.

Disadvantages:

- materially similar to the Stake SDK sample;
- multiplying global and board multipliers creates a difficult heavy tail;
- current rules are hard to explain and already diverge from the code.

## Concept B — Bounded multiplier collector

During free spins, multiplier symbols are collected into a visible bounded
meter. The collected value applies once at the end of the spin or feature,
subject to an explicit cap. Global tumble growth is removed.

Advantages:

- lower variance and easier exposure control;
- clear order of operations;
- collector state is deterministic and compact.

Disadvantages:

- requires new state/events;
- less dramatic high-end distribution;
- collector slots are common and provide limited brand differentiation.

## Concept C — Hardline Threshold

Keep tumble wins and a per-spin global multiplier. Winning tumbles advance a
feature threshold. Crossing a threshold upgrades the multiplier tier for the
remainder of the bonus. Threshold state is bounded and monotonic.

Production rules selected for the first implementation:

- feature meter starts at 0 and is reset at bonus entry;
- every completed winning tumble adds one point;
- thresholds are 3, 6, and 10 points;
- tiers add +1, +2, and +3 respectively to the normal per-spin global
  multiplier;
- only the highest reached tier applies; tiers do not multiply each other;
- board multiplier symbols are removed from the selected concept to avoid a
  second multiplicative axis;
- wincap is applied after the final multiplier, at 5000× total round win;
- threshold progress persists across free spins and retriggers.

Advantages:

- directly supports the Hardline identity;
- bounded monotonic state and deterministic recovery;
- high-volatility potential without multiplying two unbounded systems.

Disadvantages:

- requires a new event and a full retune;
- more state than Concept A;
- frontend presentation will be required in the later frontend phase.

## Directional prototype result

The deterministic script
`games/hardline-scatter/math/concept_prototypes.py` ran 100,000 normalized outcomes
per concept with seed `20260718`. It compares payout shapes only; it is not a
reel-accurate or certification simulation.

| Concept | RTP | Std dev | P(0) | Non-zero HR | Bonus frequency | P99.9 | Max observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 0.9700 | 14.56 | 70.49% | 3.389 | 1/184.5 | 93.29× | 3477.86× |
| B | 0.9700 | 9.40 | 69.27% | 3.254 | 1/207.5 | 88.63× | 1337.51× |
| C | 0.9700 | 18.34 | 69.67% | 3.297 | 1/197.6 | 84.34× | 4691.58× |

Raw machine-readable evidence is in `concept-simulation.json`.

## Decision scorecard

Scoring is 1–5. Weights: uniqueness 30%, volatility control 25%,
explainability 20%, implementation risk 15%, deterministic replay 10%.

| Concept | Uniqueness | Control | Explainability | Implementation | Replay | Weighted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 2 | 2 | 3 | 5 | 5 | 2.95 |
| B | 4 | 5 | 4 | 3 | 5 | 4.20 |
| C | 5 | 4 | 4 | 3 | 5 | 4.25 |

Concept C narrowly wins because it provides a recognizable mechanic while
remaining bounded. Concept B is the fallback if reel-accurate tuning shows that
Concept C cannot meet the maximum-win frequency or confidence bounds.
