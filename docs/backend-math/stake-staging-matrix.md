# Stake Staging Acceptance Matrix

Run every row for base and bonus-buy modes, fiat and each supported crypto
precision, desktop and mobile WebView sessions. Evidence is the correlated RGS
request log, round ID, final balance, package hash, and recovered event suffix.

| Case | Injection/action | Pass condition |
| --- | --- | --- |
| Authenticate | Valid launch session | Config, currency, balance, and round state validate |
| Invalid session | Empty/expired/tampered session | No wager enabled; sanitized terminal/session error |
| Base play | Accepted 1× mode wager | One debit, one immutable book, exact final payout |
| Bonus play | Accepted 200× mode wager | One 200× debit and guaranteed feature entry |
| Active-round launch | Reopen during book playback | Same round resumes from confirmed cursor |
| Checkpoint | Disconnect after each event type | Cursor is monotonic; deterministic suffix resumes |
| End round | Disconnect before response | Wagering remains locked until balance/round reconcile |
| Duplicate play | Repeat identical transport request | No duplicate debit; documented idempotent/error result |
| Duplicate close | Repeat end-round | No duplicate credit; closed state remains stable |
| Timeout before send | Abort request locally | Safe retry does not create a round |
| Timeout after send | Drop response after RGS receives play | Re-auth/status resolves; client does not blind-retry |
| Rate limit | Return `429` plus `Retry-After` | Bounded delayed retry only for safe operation |
| RGS 5xx | Inject per endpoint | Operation-specific retry matrix followed |
| Malformed response | Remove balance/round/event field | Schema failure locks wagering and emits correlation ID |
| Replay | Replay package version/book | Read-only, byte-equivalent ordered events |
| Package mismatch | Serve wrong hash/version | Playback stops before interpreting events |
| Currency change | Attempt change in active round | Rejected/reconciled without local conversion |
| Wincap | Select 5000× book | Exactly 500000 units, no over-cap event or credit |

Stake confirmation items in `contracts/stake-rgs-v1.json` are release blockers;
passing a mock harness cannot substitute for staging evidence.
