# Stake RGS Contract — Hardline Scatter

Status: implementation baseline; items marked **Stake confirmation required**
must be resolved against the current private Stake Engine contract before
production.

## System boundary

Stake Engine RGS is authoritative for:

- session creation, expiry, resume, and termination;
- wallet balance, debit, credit, and ledger idempotency;
- production outcome selection and any Provably Fair seed/nonce lifecycle;
- active round state and the recovery cursor;
- replay data served for an immutable game version.

The Hardline game package is authoritative for:

- versioned math configuration, books, lookup tables, and their hashes;
- deterministic interpretation of a selected book;
- event ordering, payout metadata, and replay-compatible state transitions;
- PAR and statistical evidence for the frozen math release.

No server seed, wallet secret, or authoritative balance is stored in the game
package.

## Amount contract

- API amounts are integer minor units.
- The current SDK scale is `API_AMOUNT_MULTIPLIER`; its exact value and allowed
  range are part of the deployed SDK contract.
- JSON numbers must remain within `Number.MAX_SAFE_INTEGER`. If Stake can
  return larger values, amounts must cross the boundary as decimal strings.
- Display rounding never changes wager or payout amounts.
- A round uses the currency returned by authentication. Currency cannot change
  during an active round.
- Buy-bonus cost is `baseBet × mode.cost`, with the final debit calculated by
  RGS, not recomputed as authoritative client state.

## Endpoint lifecycle

### `POST /wallet/authenticate`

Input:

- `sessionID`: non-empty opaque identifier from the launch URL;
- `language`: requested presentation locale.

Required output:

- authoritative `balance { amount, currency }`;
- game/jurisdiction configuration and bet levels;
- optional `round` containing active/inactive state, mode, amount, events, and
  recovery cursor.

Rules:

- A failed or malformed response does not open wagering.
- If an active round exists, no new `/wallet/play` is permitted until recovery
  and reconciliation complete.
- `round.event = null` is not silently converted to event zero.

### `POST /wallet/play`

Input:

- `sessionID`, `currency`, integer `amount`, and versioned `mode`.

Required output:

- authoritative post-debit balance;
- one round with a stable round/bet ID, payout multiplier, active flag, mode,
  and ordered event state.

Rules:

- The game sends one logical play request at a time.
- Network ambiguity after request transmission enters `reconciling`; it does
  not trigger a blind retry.
- **Stake confirmation required:** request idempotency key support or the
  status/re-auth procedure used to resolve an ambiguous play.

### `POST /bet/event`

Input:

- `sessionID`;
- event index as emitted by the immutable book.

Rules:

- Cursor updates are monotonic and awaited.
- A checkpoint is emitted only at a documented recovery-safe boundary.
- An older/equal checkpoint is idempotent; a cursor beyond the current book is
  rejected.
- **Stake confirmation required:** whether the stored cursor means “last
  completed event” or “next event to play”. Hardline uses only the confirmed
  interpretation.

### `POST /wallet/end-round`

Input:

- `sessionID`; active round is resolved by the server-side session.

Required output:

- authoritative reconciled balance and closed-round state.

Rules:

- Failure keeps the local transaction in `ending`/`reconciling`; it must not
  return to wager-ready idle.
- A duplicate close is idempotent or returns a typed already-closed response.
- **Stake confirmation required:** retry and duplicate semantics.

### `GET /bet/replay/{game}/{version}/{mode}/{event}`

Rules:

- `version` resolves immutable books/configuration.
- Replay never performs wallet mutation.
- Returned events pass the same schema and deterministic event checks as live
  play.

## Retry policy

| Operation | Automatic retry | Policy |
| --- | --- | --- |
| Authenticate | Yes | Bounded exponential backoff for network/5xx; no retry for invalid session |
| Play | No, unless idempotency is guaranteed | Resolve through re-auth/status first |
| Event checkpoint | Yes | Ordered, bounded retry; operation must be idempotent |
| End round | Yes after status check | Keep wagering locked until authoritative resolution |
| Replay | Yes | Read-only bounded retry |

Use jittered delays and a finite attempt/time budget. `429` respects
`Retry-After`. Parsing a non-2xx response as a successful payload is forbidden.

## Required audit fields

Operational logs must correlate, without exposing secrets:

- game ID/version and math release hash;
- session correlation hash (never raw session ID);
- round/bet ID;
- operation, attempt, response class, and latency;
- book event index and recovery transition;
- currency and amount only where policy permits.

## Provably Fair responsibility

The repository does not implement commit/reveal, client seed, server seed, or
nonce selection. For a Stake deployment claiming Provably Fair, Stake must
provide the production algorithm, disclosure/verification surface, and binding
between the selected weighted outcome and the public transcript. Hardline
provides immutable package hashes and deterministic book replay as supporting
evidence, not as a substitute for that protocol.
