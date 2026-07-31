# Hardline Threshold — Game Concept

Version: 1.0.0  
Status: Selected math concept (Concept C)  
Related docs: `math-design-specification.md`, `concept-comparison.md`

## Pitch

**Hardline Threshold** is Hardline’s bonus progression: tumbles and charge
symbols (`M`) fill a progress meter. Crossing thresholds **3 → 6 → 10** raises
the multiplier floor for the rest of the free-spin feature.

The bonus reads like a short character-leveling loop. The multiplier still grows
from winning tumbles, but the base it starts from on each free spin rises when
the player earns Hardline progress.

## Why this concept won

| Strength | Payoff |
| --- | --- |
| Volatility balance | High win potential without multiplying two independent systems (global multiplier × board multipliers) |
| Brand uniqueness | Level-up progression supports the Hardline identity and differentiates the slot |
| State control | The meter is monotonic (only grows to a hard cap of 10), which enables deterministic recovery |

| Weakness | Requirement |
| --- | --- |
| Frontend demand | Clear progress-bar presentation and level-up animation |
| New architecture | New events and state for the RNG transcript and round recovery |

The decision record lives in `concept-comparison.md`. Normative pay, tumble, and
cap rules live in `math-design-specification.md`.

## Progress meter

At bonus entry the meter is **0**. Maximum is **10**. Progress persists across
free spins and retriggers; a new bonus resets the meter.

### How the meter fills

1. Every completed **winning tumble** adds **+1** point.
2. Charge symbols **`M`** (values 1, 2, or 3) still on the board when the tumble
   sequence ends add their charge once.
3. Points beyond 10 are ignored and do not affect payout.

`M` does not pay and does not substitute; its only job is to accelerate Hardline
progress.

## Levels and thresholds

The meter has three checkpoints. Crossing a threshold unlocks a permanent
multiplier bonus for the remainder of the free spins:

| Meter | Tier | Multiplier bonus |
| ---: | :---: | ---: |
| 3 | 1 | +1 |
| 6 | 2 | +2 |
| 10 | 3 | +3 |

Rules:

- only the **highest** reached tier applies;
- tiers **do not multiply** each other;
- if a threshold is crossed mid-spin, the positive tier delta applies to the
  **next** evaluated tumble.

## How the multiplier grows

1. Each free spin starts at `1 + current tier`.
2. Every winning tumble increases the current multiplier by **+1**.
3. Crossing a threshold mid-spin adds the tier delta for the next tumble.
4. In base game the global multiplier is always **1×**.
5. Total round win is hard-capped at **5000×**.

Combination formula:

```text
combination win = paytable payout × current global multiplier
```

Board multipliers are removed in the selected concept: one growth axis only.

## Walkthrough

Bonus entry: tier 0, meter 0, spin-start multiplier 1×.

| Step | What happens | Meter | Tier | Multiplier |
| --- | --- | ---: | ---: | ---: |
| 1 | First winning tumble | 1 | 0 | next tumble: 2× |
| 2 | Second winning tumble | 2 | 0 | next tumble: 3× |
| 3 | Third winning tumble hits 3 and unlocks tier +1 | 3 | +1 | next tumble: 4× (3 + tier delta) |
| 4 | Fourth winning tumble at 4× → meter 4, multiplier becomes 5× | 4 | +1 | in-spin growth: 5× |
| 5 | Tumbles end; `M=3` remains → meter 4 + 3 = 7, threshold 6 unlocked | 7 | +2 | next free spin starts at 1 + 2 = 3× |

After steps 4–5:

- the winning tumble added +1 to the meter and +1 to the multiplier;
- `M=3` at sequence end pushed the meter to 7 and unlocked tier **+2**;
- later free spins start from the raised floor `1 + 2`.

That is the level-up feel: the player sees they are close to a threshold, then
knows every later win evaluates from a higher base.

## Why it works for players and math

### For players

- readable progression: meter, thresholds, level-up;
- tension before a threshold and reward after it;
- a bonus that feels upgraded, not only randomly accelerated.

### For math and engineering

- no second multiplicative axis (board multipliers);
- linear, predictable multiplier growth;
- heavy tail comes from hitting thresholds 6 and 10 early;
- bounded monotonic state → simpler deterministic replay and recovery;
- total win always constrained by the **5000×** cap.

## Surrounding game frame

| Parameter | Value |
| --- | --- |
| Grid | 6 × 5 |
| Pays | Scatter-pay from 8 matching symbols |
| Tumbles | Yes |
| Target RTP | 97.00% |
| Max win | 5000× |
| Base cost | 1× |
| Bonus buy | 200× (entry guaranteed, win not) |

Full paytables, free-spin triggers, operation order, test vectors, and replay
requirements are in `math-design-specification.md`.
