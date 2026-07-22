# Stake RGS Error Matrix

This matrix is a game-side policy. Exact Stake error-code meanings and HTTP
mapping require confirmation before launch.

| Class | Examples | Retry | Wagering state | Required action |
| --- | --- | --- | --- | --- |
| Invalid/expired session | `401`, `403`, `ERR_IS` | No blind retry | Locked | Re-authenticate or terminate with a sanitized message |
| Insufficient balance | `ERR_IPB` | No | Idle after reconciliation | Refresh authoritative balance; preserve selected bet |
| Active bet/round exists | `ERR_BE` | No new play | Reconciling | Authenticate/status lookup; resume or close existing round |
| Invalid mode/bet level | `400`, game/mode error | No | Locked for affected action | Refresh config; reject unsupported mode/amount |
| Rate limited | `429` | Yes where operation is safe | Locked while pending | Honor `Retry-After`; bounded retry |
| RGS unavailable | `500–599` | Depends on operation | Reconciling | Authenticate/replay may retry; ambiguous play must be resolved |
| Timeout/offline before send | Network error | Safe reads only | Locked while pending | Retry authenticate/replay/checkpoint; preserve transaction state |
| Timeout after possible play send | Abort/connection loss | No blind play retry | Reconciling | Re-auth/status resolution; never debit locally again |
| Malformed success payload | Missing balance/round/state | No | Locked | Record schema error; re-authenticate; alert integration owner |
| Book/schema mismatch | Unknown event/type/index | No | Locked | Stop playback; preserve round; alert and use version rollback |
| End-round ambiguity | Timeout/5xx | Status check then retry | Ending | Keep wagering disabled until round is authoritatively closed |

## Handling invariants

1. A generic modal is not transactional handling.
2. Every failed operation either leaves state unchanged or enters a named
   recovery state.
3. `play` is never repeated solely because the client did not receive a
   response.
4. Balance is replaced only by an authoritative RGS balance.
5. Raw RGS payloads, session IDs, stack traces, and internal URLs are not shown
   to players.
6. Auto play stops on any session, balance, schema, or recovery error.
7. Repeated integration faults produce a correlation ID and operational alert.
