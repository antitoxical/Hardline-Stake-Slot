# Round Recovery State Table

## States

| State | Authoritative fact | Allowed operations | Exit condition |
| --- | --- | --- | --- |
| `unauthenticated` | No valid RGS session snapshot | Authenticate | Valid auth response |
| `idle` | No active/pending round | Play, replay | Play accepted or session expires |
| `submitting` | Play request prepared/in flight | Cancel before send only | Response received or ambiguity detected |
| `playing` | RGS returned a round/book | Ordered event checkpoint | Book presentation reaches close boundary |
| `checkpointing` | Recovery-safe event completed locally | Await `/bet/event` | Cursor accepted or retry budget exhausted |
| `ending` | Book is complete; round close pending | End round/status lookup | Authoritative closed state and balance |
| `reconciling` | Client cannot prove whether mutation committed | Authenticate/status lookup only | Active round is resumed or closed |
| `replaying` | Immutable historical round | Read-only replay | Replay completes/cancels |
| `terminalError` | Session/schema/version cannot recover safely | Support/exit | New valid launch session |

## Recovery algorithm

1. On launch, validate non-empty `sessionID` and authenticate.
2. If no active round exists, enter `idle`. Inactive historical state may be
   displayed but must not invoke active-round recovery.
3. If an active round exists, validate:
   - game/version/mode compatibility;
   - event indices are unique, monotonic, and contiguous under the frozen
     contract;
   - recovery cursor semantics and range;
   - wager amount/currency consistency.
4. Hydrate a non-animated snapshot immediately before the first event to replay:
   board, free-spin counters, cumulative win, global multiplier, and any
   collected board multiplier state.
5. Continue from the server-authoritative cursor. Do not infer cursor zero from
   null, missing, or malformed values.
6. Await each durable checkpoint in order. A failed checkpoint blocks later
   checkpoints.
7. After the final event, close/reconcile the round and update balance from RGS.
8. Only then enter `idle` and permit another wager.

## Required interrupt tests

For base and bonus modes, cut the connection:

- before and after `/wallet/play` transmission;
- after every `reveal`, `winInfo`, `tumbleBoard`, multiplier, retrigger,
  free-spin update/end, `wincap`, and final-win boundary;
- while `/bet/event` is pending;
- while `/wallet/end-round` is pending;
- during re-authentication and replay.

Each test must prove:

- no duplicate debit or payout;
- same final round ID, payout, and balance;
- same deterministic event suffix;
- snapshot state equals replayed state;
- next wager remains blocked until reconciliation.
