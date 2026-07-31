# Hardline Aurum Cascade — Full Game Design

Version: 2.2.0  
Date: 23 July 2026  
Status: Concept design; brand locked, math in retune  
Demo currency: FUN  
Former working title: Wild Heist Showdown

## 1. Pitch

**Hardline Aurum Cascade** is a Hardline scatter-pays cascading slot with an
irregular board. The brand feature is **Aurum / Golden Frames** on the center
reels: framed symbols first pay as their base type, then convert into Wilds
when they participate in a win and stay for later tumbles.

Players read the loop as a gold cascade: the middle reels glow with an aurum
outline, frames pulse, and a winning cascade “cracks” the symbol into a sticky
Wild that fuels the chain multiplier.

## 2. Game parameters

| Parameter | Value |
| --- | --- |
| Title | Hardline Aurum Cascade |
| Type | Scatter-pays + tumbles |
| Grid | 6 reels × 3–5 rows (irregular) |
| Total cells | 24 |
| Target RTP | **97.00%** (±0.10 pp during simulation) |
| Volatility | Very high |
| Maximum round win | **8000×** (hard cap) |
| Cascade multiplier cap | 1024× |
| Bonus trigger | 3+ Scatter |
| Bonus buy (optional) | 200× stake; same 97% RTP and 8000× cap |

## 3. Board geometry

```text
Reel 0: 3 rows
Reel 1: 4 rows
Reel 2: 5 rows  ← aurum frames allowed
Reel 3: 5 rows  ← aurum frames allowed
Reel 4: 4 rows
Reel 5: 3 rows
```

Reel index is `0…5` left to right. Aurum frames exist **only** on reels **2**
and **3** (10 cells). That is a math-model constraint, not a temporary UI
choice.

## 4. Symbols

### 4.1. Paying symbols

| ID | Name | Class | 3 | 4 | 5 | 6 |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | Clubs | Low | 0.05× | 0.1× | 0.15× | 0.25× |
| 2 | Hearts | Low | 0.05× | 0.1× | 0.15× | 0.25× |
| 3 | Diamonds | Mid | 0.1× | 0.2× | 0.3× | 0.5× |
| 4 | Spades | Mid | 0.1× | 0.2× | 0.3× | 0.5× |
| 5 | Bottle | High | 0.25× | 0.5× | 0.75× | 1× |
| 6 | Hat | High | 0.25× | 0.5× | 0.75× | 1× |
| 7 | Pistol | High | 0.4× | 0.75× | 1× | 1.5× |
| 8 | Watches | High | 0.5× | 1× | 1.5× | 2.5× |

### 4.2. Special symbols

| ID | Name | Function |
| ---: | --- | --- |
| 9 | Wild | Substitutes for paying symbols 1–8 |
| 10 | Scatter | Triggers / retriggers bonus at 3+ on the board |

## 5. Aurum Frames

### 5.1. Rules

1. On board generation, each cell on reels 2 and 3 gets `golden = true` with
   probability **22%** (retuned; was 30%).
2. For win evaluation, a golden symbol counts as its **base symbol type**.
3. If a golden symbol **participates in a win**, it is **not removed**; it
   **converts to Wild** and stays in place.
4. Non-golden winning symbols are removed as in a normal tumble.
5. Conversion probability when part of a win: **100%**.

### 5.2. Stats (after retune)

| Parameter | Was (v2.0) | Now (v2.2) |
| --- | ---: | ---: |
| Per-cell probability R2/R3 | 30% | **22%** |
| Eligible cells | 10 | 10 |
| Expected frames per spin | ~3.0 | **~2.2** |
| Reels without frames | 0, 1, 4, 5 | 0, 1, 4, 5 |

Lower frame rate offsets the heavier tail created by the **8000×** cap:
sticky-Wild cascades hit extremes less often, while max-win potential is higher.

### 5.3. Visual states

| State | When | Look | Motion |
| --- | --- | --- | --- |
| Idle | On board, not winning | `#FFD700` outline + soft glow | 1.5 s pulse |
| Active | In current win | Bright glow + white outline | 0.3 s flash |
| Transforming | Converting to Wild | Frame fades, white flash | 0.5 s |
| Transformed | Wild on cell | No frame, light Wild shimmer | ~2 s glow |

### 5.4. Animations

**Frame appear (0.4 s)**

| Interval | Action |
| --- | --- |
| 0.0–0.2 s | Outline `scale 0 → 1.2` |
| 0.2–0.4 s | Settle `scale 1.2 → 1.0`, `alpha 0 → 1` |

SFX: soft coin chime (~30% volume).

**Idle loop (1.5 s)**

- `scale`: 0.95 → 1.05 → 0.95  
- `alpha`: 0.7 → 1.0 → 0.7  
- glow radius: 8px → 12px → 8px  
- optional contour shimmer left → right, 2 s  

**Wild transform (0.5 s)**

| Phase | Time | Action |
| --- | --- | --- |
| 1 | Pre-cascade | Gold frame on; symbol slightly dimmed |
| 2 | 0.0–0.2 s | White flash `alpha 1 → 0` |
| 3 | 0.2–0.3 s | Base symbol `scale 1 → 0` |
| 4 | 0.3–0.5 s | Wild `scale 0 → 1.2 → 1.0`, `rotation -180° → 0°` |

SFX: magic transform (~50% volume).

### 5.5. UI indicators (product proposal)

1. **Counter** (top-right on desktop): `Aurum Frames: N` plus fill of 10
   eligible cells.
2. **Reel highlight** on reels 2 and 3: thin gold outline, alpha ≈ 0.3.
3. **Progress bar**: aurum occupancy on reels 2–3; gradient
   `#FFD700 → #FFA500`.

On mobile (aspect < 1.25): frames at `scale 0.8`, compact counter, reel
highlight off for performance.

### 5.6. Audio

| Event | Sound | Volume |
| --- | --- | --- |
| Frame appear | Soft coin chime | 30% |
| Idle (optional) | Low hum | 10% |
| Transform to Wild | Magic one-shot | 50% |
| Win involving frames | Stronger chime | 70% |

## 6. Win evaluation

### 6.1. Scatter-pays

A paying combination needs **3+ matching** paying symbols anywhere on the
board, counting Wilds and aurum frames (gold uses the base type).

Concept payout sketch:

```text
payout = paytable[symbol][count] × combinations × cascadeMultiplier
```

`combinations` is the per-reel match product (ways-style counting on top of
scatter presence). The normative formula is locked in the math release.

### 6.2. Cascade order (normative)

1. Evaluate all winning combinations on the current board.
2. Apply the current cascade multiplier and add to the spin total.
3. For each winning cell:
   - if `golden` — **convert to Wild** and keep;
   - else — **remove**.
4. Collapse and refill empty cells.
5. If new wins exist, repeat from step 1.
6. Otherwise end the tumble sequence.
7. If accumulated round win reaches **8000×**, stop cascades and the round.

> Aurum conversion happens **instead of removal**, before refill — not after
> fill.

### 6.3. Cascade multiplier ladder

| Cascade | Multiplier |
| ---: | ---: |
| 1 | 1× |
| 2 | 2× |
| 3 | 4× |
| 4 | 8× |
| 5 | 16× |
| 6 | 32× |
| 7 | 64× |
| 8 | 128× |
| 9 | 256× |
| 10 | 512× |
| 11+ | 1024× (cap) |

1024× is the **cascade multiplier cap**. Credited round win is hard-capped at
**8000×**.

## 7. Bonus feature

### 7.1. Trigger and free spins

3+ Scatter trigger the bonus. Spin award:

```text
spins = 10 + (scattersCount - 3) × 2
```

| Scatters | Free spins |
| ---: | ---: |
| 3 | 10 |
| 4 | 12 |
| 5 | 14 |
| 6 | 16 |
| 7 | 18 |
| 8 | 20 |
| 9 | 22 |
| 10+ | 24 |

### 7.2. Bonus differences

- cascade multiplier starts at **8×** (not 1×);
- Scatter weights are lower than base (see §8);
- aurum frames behave as in base (22% on R2/R3);
- retrigger: 3+ Scatter add spins using the same table.

No retrigger in base game.

## 8. RTP retune for 8000× max win

### 8.1. Why retune

Raising the round cap to **8000×** lengthens the payout tail. Without
compensation, the old weight set would overshoot RTP or hit large wins too
often. Hardline family target remains **97.00%** with a controlled max-win
rate.

### 8.2. Target RTP quotas (optimizer)

| Quota | Base mode | Bonus buy (200×) |
| --- | ---: | ---: |
| Base game (no bonus) | 56 pp | — |
| Natural / purchased bonus | 40 pp | 95 pp |
| Max-win tail (RTP contribution) | 1 pp | 2 pp |
| **Total RTP** | **97%** | **97%** |

Bonus-buy RTP: expected return ≈ `194×` base stake at price `200×`
→ `194 / 200 = 97%`.

### 8.3. Target metrics after retune

| Metric | Was (v2.0 guide) | Target v2.2 |
| --- | ---: | ---: |
| RTP | ~96.5% | **97.00% ± 0.10** |
| Max win | not hard-fixed | **8000×** |
| Non-zero hit rate (base) | ~1/3–4 | **1/3.2 – 1/4.0** |
| Natural bonus frequency | too high from R0 Scatter | **1/220 – 1/280** |
| P(0) in base | — | **68–75%** |
| Max-win frequency (base) | — | **≤ 1 / 5M** (measured) |
| Max-win frequency (buy) | — | measured; guide ≥ 1/10k |
| Expected frames / spin | ~3.0 | **~2.2** |

### 8.4. Levers

1. **Aurum flag**: 30% → **22%** on R2/R3.  
2. **Base Scatter**: cut R0/R1 weights so bonus is not near every tenth spin.  
3. **Wild on R1–R5**: 3% → **2%**, fewer free connections.  
4. **Bonus start multiplier**: keep **8×**, enter bonus less often.  
5. **Paytable**: no top-cell inflation this step — tail already comes from
   8000× cap + cascade ladder.  
6. **Round cap**: `credited = min(raw, 8000×)` after each cascade.

### 8.5. Symbol weights (retuned guide)

Directional **v2.2** weights for 97% RTP / 8000× max. Normalize columns and run
LUT optimization before release.

#### Base game

| Symbol | R0 | R1 | R2 | R3 | R4 | R5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Clubs–Spades (1–4, each) | 14% | 13% | 13% | 13% | 13% | 14% |
| Bottle–Hat (5–6, each) | 10% | 10% | 10% | 10% | 10% | 10% |
| Pistol (7) | 7% | 8% | 8% | 8% | 8% | 8% |
| Watches (8) | 5% | 6% | 6% | 6% | 6% | 6% |
| Wild | 0% | **2%** | **2%** | **2%** | **2%** | **2%** |
| Scatter | **8%** | **5%** | **3%** | **1.5%** | **1%** | **0.5%** |
| Aurum Frame | — | — | **22%** | **22%** | — | — |

`Aurum Frame` is an independent flag on top of the sampled symbol on R2/R3.

#### Bonus game

| Symbol | R0 | R1 | R2 | R3 | R4 | R5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Clubs–Spades (1–4, each) | 14% | 13% | 13% | 13% | 13% | 14% |
| Bottle–Hat (5–6, each) | 10% | 10% | 10% | 10% | 10% | 10% |
| Pistol (7) | 7% | 8% | 8% | 8% | 8% | 8% |
| Watches (8) | 5% | 6% | 6% | 6% | 6% | 6% |
| Wild | 0% | 2% | 2% | 2% | 2% | 2% |
| Scatter | **1.2%** | **0.8%** | **0.6%** | **0.6%** | **0.5%** | **0.5%** |
| Aurum Frame | — | — | **22%** | **22%** | — | — |

> Column percentages are pre-normalization guides. Symbol weights per column
> must sum to 100% excluding the Aurum flag.

## 9. Technical notes

### 9.1. State representation

```text
cell = { symbol: 1..10, golden: boolean }
```

Prototype wire encoding may use a negative paying-symbol ID for `golden`.
Event journals and recovery should prefer an explicit boolean.

### 9.2. Generation (pseudocode)

```text
for reel in 0..5:
  for row in 0..height[reel]-1:
    symbol = sampleSymbol(reel, mode)
    golden = (reel in {2,3}) and random() <= 0.22
    board[reel][row] = { symbol, golden }
```

### 9.3. Cascade (pseudocode)

```text
evaluate wins using logicalSymbol = golden ? baseType : symbol
apply cascadeMultiplier
credit = min(roundTotal + spinAdd, 8000)
for each winning cell:
  if cell.golden: cell = { symbol: Wild, golden: false }; play transform FX
  else: clear cell
if credit >= 8000: end round
else: collapse + refill; repeat while new wins exist
```

### 9.4. Frontend performance

| Limit | Target |
| --- | --- |
| Concurrent frame animations | ≤ 10 |
| Desktop FPS | 60 |
| Mobile FPS | 30 |
| Idle/glow | GPU transform/opacity; pre-rendered glow |
| Frame texture memory | ~50 MB guide |

## 10. Test plan

### 10.1. Functional cases

1. Frames appear only on reels 2 and 3.
2. Long-run aurum rate ≈ **22% ± 2%** on eligible cells.
3. Aurum symbols pay as base type before conversion.
4. Win participation → 100% Wild convert, cell not cleared.
5. Non-winning aurum symbols stay as golden base symbols.
6. Converted Wilds participate in later cascades.
7. Cascade multiplier follows the ladder and caps at 1024×.
8. Total round win never exceeds **8000×**.
9. 3+ Scatter in base opens bonus; bonus can retrigger.
10. Weighted RTP for base and buy lands in **97.00% ± 0.10**.

### 10.2. Visual / UX

1. Idle / Active / Transforming / Transformed are distinguishable.
2. Appear 0.4 s ± 0.05 s; transform 0.5 s ± 0.05 s.
3. Desktop shows counter + reel highlight; mobile uses compact mode.
4. Frame SFX do not mask critical win/bonus cues.

### 10.3. Acceptance metrics

| Metric | Target |
| --- | --- |
| RTP (base / buy) | 97.00% ± 0.10 |
| P(aurum \| R2/R3 cell) | 22% ± 2% |
| Bonus frequency (base) | 1/220 – 1/280 |
| Max win | 8000× |
| Appear FX | 0.4 s ± 0.05 s |
| Transform FX | 0.5 s ± 0.05 s |
| FPS desktop / mobile | 60 / 30 |

## 11. Limits and next steps

**Concept limits**

- aurum frames only on reels 2 and 3;
- cascade multiplier cap 1024×;
- round win cap 8000×;
- retrigger only in bonus;
- §8.5 weights are guides until LUT/simulation.

**Possible later expansions (not in v2.2)**

- frames on reels 1 and 4 at lower probability;
- special frames with 2× / 3× multipliers;
- frame collection into a bonus meter.

**Next artifacts**

1. Math Design Specification `hardline_aurum_cascade/0.x` with normalized
   weights and exact RTP.
2. Event transcript: `aurumReveal`, `aurumTransform`, cascade multiplier, cap.
3. Client Storybook scenes for aurum-frame animation states.
4. PAR sheet and max-win / hit-rate simulation at ≥10M spins per mode.
