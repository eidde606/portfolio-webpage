# Testing and quality checks

## Frontend

```sh
npm ci
npm run typecheck
npm test
npm run lint
npm run check:architecture
npm run format:check
npm run build
```

Vitest and React Testing Library cover feature behavior without a browser or
external integrations. Contact tests mock EmailJS; assistant tests verify
source rendering and unavailable behavior without a live backend.

Browser tests run with:

```sh
npx playwright install chromium
npm run test:e2e
```

The e2e suite builds the production bundle, serves it with Vite preview, checks
direct route navigation and redirects, exercises the mobile menu and assistant
states, and runs axe accessibility checks. The current development workstation
is macOS 13; Playwright 1.65 reports that OS as unsupported for browser
installation. The GitHub Actions workflow installs Chromium on Ubuntu and
runs the suite there.

## Backend

From `backend/`, install the development dependencies into a virtual
environment and run:

```sh
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

Backend tests use fake repository/provider implementations and mocked OpenAI
responses. They test document chunking, request validation, retrieval
thresholds, source validation, usage reservation, token accounting, prompt
injection boundaries, and dependency direction. An optional integration test
uses `TEST_DATABASE_URL` to exercise pgvector retrieval, atomic request limits,
and token accounting against PostgreSQL. Tests never call OpenAI.

## Known tooling debt

`eslint@9.39.5` and `@eslint/js@9.39.5` are used because the latest stable
`eslint-plugin-jsx-a11y@6.10.2` declares peer support only through ESLint 9.
npm marks ESLint 9 as no longer supported. Upgrade to ESLint 10 when the
accessibility plugin supports it, or replace it with a maintained compatible
plugin; do not bypass peer checks with `--force` or `--legacy-peer-deps`.

## Local database verification

The backend schema uses PostgreSQL and pgvector. To check a local migration,
start the Compose database, activate the backend virtual environment, then run
`alembic upgrade head` from `backend/`. This requires Docker but no paid service
or API key. Live embedding ingestion and generated answers are intentionally
not part of tests.

## Continuous integration

`.github/workflows/ci.yml` runs frontend checks, browser/accessibility tests,
dependency audit, backend tests against an isolated pgvector service, and
Ruff. It does not publish artifacts, deploy, or require production secrets.
