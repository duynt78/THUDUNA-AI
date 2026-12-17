# Hermes upstream integration plan

Upstream source: https://github.com/NousResearch/hermes-agent
Upstream documentation: https://hermes-agent.nousresearch.com/docs/

## Important distinction

This repository currently contains a THUDUNA product shell and a generic
OpenAI-compatible provider adapter. It does **not** contain Hermes source code,
and it does not yet invoke Hermes internals.

## Integration sequence

1. Pin an upstream Hermes release or commit SHA; do not track `main` blindly
   in production.
2. Clone upstream with required submodules according to its official setup.
3. Review upstream license, notices, dependencies, install scripts and security
   model. Preserve all original notices when redistributing upstream files.
4. Choose a supported runtime boundary:
   - run Hermes as a separate service/process with a documented, authenticated
     adapter; or
   - implement a version-pinned Python integration against supported public
     interfaces.
5. Do not scrape internal CLI output as a production API.
6. Add per-user identity, session mapping, authorization, audit events, and
   explicit approval for sensitive tools.
7. Integrate memory and skills using Hermes-supported storage/skill mechanisms;
   avoid maintaining two conflicting sources of truth.
8. Add MCP protocol client only after transport, authentication, tool schema
   validation, and server trust policies are implemented.
9. Implement subagents with isolated workspaces, budgets, deadlines, and
   cancellation.
10. Run integration tests against the pinned Hermes version before enabling
    production traffic.

## V1.0 status

- Responsive dashboard: included.
- Chat via generic OpenAI-compatible provider: included.
- SQLite session/message persistence: included.
- Authentication and multi-user isolation: not included.
- Hermes runtime connection: not included.

## V1.5 status

- SQLite notes/memory CRUD: included (not yet injected into model context).
- Skills and tools catalogs: starter metadata only.
- MCP endpoint registry: included (registration only, no execution).

## V2.0 status

- Agent profiles: starter metadata only.
- True task orchestration and subagent execution: not included.
- Terminal/browser execution: deliberately disabled.
- Messaging adapters: not included.

These limitations are intentional. Do not expose the app publicly until
authentication, authorization, sandboxing, rate limits, secret management,
and audit logging are implemented.
