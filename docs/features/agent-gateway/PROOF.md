# Proof Plan

## Definition Of Done
- The official MCP client SDK can initialize, list tools and call tools against the gateway.
- The gate, activation, form confirmation, identity capture, revocation and HTTP fallback behave as specified, read back through the dashboard API.

## Primary Proof
Type: scenario-testbed

Command:
```bash
.venv/bin/python -m pytest docs/features/agent-gateway/proof/tests -q
```

Expected evidence:
- 11 passed. Agent calls go through `mcp.client.streamable_http` to a real app process; results are read back through session-cookie endpoints.

Secondary guards:
- `.venv/bin/ruff check .` and `.venv/bin/mypy backend/app`

## Environment And Data
- Repo `.venv` (includes the `mcp` client SDK).
- The NANDA Index is replaced by a local double (`fake_index_url` in `conftest.py`) through `NANDA_INDEX_API_URL`; it is the only external provider and the only thing doubled. The real client was read back against `api.nandaindex.org` on 2026-12-18 (unlisted address: not found; listed entry: active).

## Anti-Gaming Constraints
- No mocks or monkeypatching. The proof talks to a real app process over HTTP (and a real browser where stated).
- Proof files do not import application code.
- Do not weaken assertions or delete cases to get green.

## Repo Safety Gate
Command:
```bash
$HOME/.claude/scripts/gate
```

## Manual Gaps
- Not yet exercised from the real Claude and ChatGPT connector UIs (needs a public HTTPS URL). After deploy: add the connector link in each and run the set-up prompt.
