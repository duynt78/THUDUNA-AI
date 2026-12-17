# THUDUNA AI — Hermes-based independent project

THUDUNA AI is an independent product layer built to integrate with the upstream
[NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent).
It is **not** a copy of the upstream repository and does not claim feature parity.
The upstream Hermes runtime remains a separately installed dependency.

## Roadmap included in this starter

- **V1.0 Control Center:** responsive web UI, sessions, provider configuration,
  OpenAI-compatible chat gateway, SQLite session history.
- **V1.5 Intelligence Layer:** persistent notes/memory, skills catalog,
  tool catalog, MCP server registry (configuration only in this starter).
- **V2.0 Multi-Agent foundation:** agent profiles, task routing UI and API
  foundations. Actual isolated subagent execution, browser/terminal execution,
  messaging adapters and MCP protocol client still require integration with
  Hermes runtime and security testing.

## Architecture

- `frontend/`: single-page responsive app (mobile Safari + desktop).
- `backend/`: FastAPI API gateway, SQLite storage, provider adapter.
- `deploy/`: Docker Compose and reverse-proxy example.
- `docs/`: upstream integration and security notes.

## Run locally

Requirements: Python 3.11+.

```bash
cd backend
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8787
```

Open `http://localhost:8787`. The FastAPI app serves the frontend.

Configure an OpenAI-compatible provider in `backend/.env`:
- `AI_BASE_URL` (for example, provider's API base ending in `/v1`)
- `AI_API_KEY`
- `AI_MODEL`

Do not put API keys in frontend code or commit `.env`.

## Connect Hermes

Install and configure Hermes from the official upstream instructions:
https://github.com/NousResearch/hermes-agent

Then review `docs/HERMES_INTEGRATION.md`. This starter deliberately does not
assume a stable undocumented Hermes HTTP API. Integration must use a supported
upstream interface or a separately secured adapter process.

## License and attribution

THUDUNA-specific starter files are provided under MIT; see `LICENSE`.
Hermes Agent is a separate upstream project by Nous Research under its own
license. When copying or modifying upstream source, retain its copyright and
license notices and include the upstream license. This starter does not bundle
Hermes source code.

## Security status

This is a development starter, not a production-hardened deployment. It has:
- no user authentication / multi-tenant isolation yet;
- no public internet exposure recommendation;
- no arbitrary shell execution endpoint;
- no real MCP protocol execution;
- no browser automation execution;
- no Hermes subagent runtime execution.

Before production: add authentication, HTTPS, rate limits, per-user authorization,
secret management, audit logs, CSRF protections where applicable, sandboxed
execution, and explicit approvals for destructive actions.
