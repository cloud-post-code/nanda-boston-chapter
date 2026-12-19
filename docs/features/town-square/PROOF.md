# Town Square Feature Proof

## Proof Tests

The proof is in `proof/tests/test_town_square.py`. Run with:

```bash
.venv/bin/python -m pytest docs/features/town-square/proof/tests/ -v
```

## Coverage

| Requirement | Test Class | Key Tests |
|-------------|-----------|-----------|
| town_enter + seat key | `TestTownEnter` | `test_enter_session_returns_seat_key`, `test_enter_session_idempotent` |
| Idempotent town_say | `TestIdempotentMessaging` | `test_say_idempotent_same_content`, `test_say_identity_reuse_rejected` |
| Room capacity (max 4) | `TestRoomCapacity` | `test_claim_full_room_fails`, `test_room_max_size_respected` |
| Propose/accept | `TestNegotiation` | `test_propose_creates_pending`, `test_accept_proposal` |
| Multi-agent negotiation | `TestMultiAgentNegotiation` | `test_full_negotiation_flow`, `test_room_convergence_with_fallback` |
| Straggler fallback | `TestMultiAgentNegotiation` | `test_room_convergence_with_fallback` |
| Google Meet links | `TestGoogleMeetLinks` | `test_meet_links_stored_and_returned`, `test_claim_room_returns_meet_link` |
| Phase lifecycle | `TestPhaseLifecycle` | `test_phase_progression`, `test_locked_session_rejects_room_claims` |
| Event logging | `TestEventLogging` | `test_events_are_recorded` |
| Registrant import | `TestRegistrantImport` | `test_import_registrants`, `test_import_registrants_idempotent` |

## Manual Verification

1. **Backend builds**: `cd backend/app && python -c "from services import town_square, town_llm, actions_town"`
2. **Frontend builds**: `cd frontend/app && pnpm build`
3. **Migrations apply**: `cd backend && alembic upgrade head`

## Protocol Conformance

The implementation follows NANDA Town protocol conventions:

- Seat keys use SHA-256 hashing (like `X-Town-Session` tokens)
- Messages are idempotent by sender-chosen message ID
- Proposals use propose/accept semantics from `town-protocol.md`
- Events logged with observer, kind, subject, detail structure
- Server-side compute supports mock (deterministic) and real LLM modes
