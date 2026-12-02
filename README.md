# Eddie Nazario — Software Engineer

A React and TypeScript portfolio built with Vite, plus a small FastAPI
application for a grounded, retrieval-augmented portfolio assistant.

## Requirements

- Node.js 22 or later and npm
- Python 3.11 or later for the assistant backend
- Docker Compose for local PostgreSQL with pgvector

## Frontend development

```sh
npm ci
npm run dev
```

The site runs at `http://localhost:5173`. Create `.env.local` from
`.env.example` only if it does not already exist, then add optional public site
origin or assistant API URL settings as needed.
`VITE_` variables are included in browser code and must never contain secrets.
See the [AI assistant local setup](docs/ai-assistant.md#local-setup) to run the
frontend with the local FastAPI backend.

## Backend development

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
cd ..
docker compose up -d database
cd backend
alembic upgrade head
uvicorn app.main:app --reload
```

The API listens on `http://127.0.0.1:8000`. Its health endpoint is `/health`.
The assistant returns an explicit unavailable response until the knowledge
documents have been ingested. Ingestion uses paid embedding requests:

```sh
python -m app.features.ai_assistant.ingest
```

Run ingestion from a second terminal in `backend/`. Set `OPENAI_API_KEY` only
in `backend/.env` before running ingestion or requesting answers, and run those
commands only when AI-provider costs are approved. Automated tests mock the
provider and never make live AI calls.

## Quality checks

```sh
npm run typecheck
npm test
npm run lint
npm run check:architecture
npm run format:check
npm run build
npm run test:e2e
```

`npm run test:e2e` builds the site, then tests direct navigation, mobile
navigation, assistant failure/source behavior, and WCAG accessibility with
Playwright and axe. Install Chromium with `npx playwright install chromium` on
a supported workstation; GitHub Actions installs it automatically.

Run backend tests and checks from `backend/`:

```sh
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

The PostgreSQL integration test is skipped unless `TEST_DATABASE_URL` points
to a migrated test database. GitHub Actions starts an isolated pgvector service
for it.

## Deployment

Netlify is configured for `npm run build` and the generated `dist/` directory.
The existing `public/_redirects` keeps client-side routes available on direct
navigation. `VITE_SITE_URL` is optional; when configured to the confirmed
HTTPS site origin, the build generates canonical links and a sitemap. The
backend is not deployed or connected to a paid database by this repository.
See [deployment documentation](docs/deployment.md) before configuring services.

## Architecture and project documentation

- [Architecture](docs/architecture.md)
- [Design system](docs/design-system.md)
- [AI assistant](docs/ai-assistant.md)
- [Security](docs/security.md)
- [Testing](docs/testing.md)
- [Deployment](docs/deployment.md)
- [Refactoring plan and status](docs/refactoring-plan.md)
