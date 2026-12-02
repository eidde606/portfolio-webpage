# Repository guidance

## Stack and scope

- Frontend: React 18, strict TypeScript, Vite, and React Router.
- Backend: one FastAPI modular monolith with PostgreSQL and pgvector for the
  optional AI assistant.
- Preserve public routes, verified content, responsive behavior, and Netlify
  compatibility.
- Do not deploy, push, merge, provision paid services, or modify DNS, domains,
  or production infrastructure without explicit approval.
- Do not print, commit, or alter user-local environment values. `VITE_`
  variables are public browser data, not secrets.

## Architecture rules

- `src/app` owns composition, providers, routing, and layouts. The homepage is
  app-level composition because it combines independent features.
- `src/features/<feature>` owns that feature's content, presentation, and
  justified application/domain/infrastructure modules.
- Cross-feature imports are not allowed except through a feature's intentional
  `public.ts` entrypoint imported by app composition.
- `src/shared` contains genuinely reusable UI, configuration, styles, and
  browser adapters. Shared modules must not import app or feature code.
- Presentation must not import infrastructure. Application code depends on
  domain rules and small ports; the app composition wires concrete adapters.
- Backend routers handle HTTP only; services orchestrate use cases; repositories
  and provider SDKs stay in infrastructure.
- Do not add empty layers, broad frameworks, or unnecessary abstractions.
- Keep the dependency graph acyclic. `npm run check:architecture` checks
  frontend imports; backend boundary tests check router and service direction.

## Content and security

- Do not invent employment history, project completion, integrations,
  achievements, outcomes, or technical implementation details.
- Keep the assistant restricted to curated public knowledge. Do not add tools,
  shell execution, private-file access, or unreviewed content ingestion.
- Backend tests and CI must mock OpenAI. Do not run paid embedding or answer
  requests without explicit cost approval.
- Do not inspect or commit populated `.env` files. Use the checked-in
  `.env.example` files as templates only.
- Preserve the local `.idea/` directory; do not stage or commit IDE files.
- The unrouted Firebase chat feature and its dependencies were removed after
  confirming they had no active route or caller. The legacy Firebase
  configuration and empty Functions placeholder remain untouched and are not
  used by this application.

## Verification

Run the relevant checks before handoff:

```sh
npm run typecheck
npm test
npm run lint
npm run check:architecture
npm run format:check
npm run build
npm run test:e2e
```

For backend changes, from `backend/` run:

```sh
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

No CI job deploys or provisions infrastructure.
