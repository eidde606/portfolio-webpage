# Architecture

The portfolio is a React 18, strict-TypeScript single-page application built
with Vite. Its public AI assistant is a separate FastAPI application in the
same repository. The backend is a modular monolith, not a deployed service or
microservice fleet.

## Frontend structure

```text
src/
├── app/
│   ├── layouts/       Site navigation and footer
│   ├── pages/         Homepage composition across portfolio features
│   ├── providers/     Theme and metadata providers
│   └── routing/       Routes, legacy redirects, and dependency wiring
├── assets/
│   └── projects/      Optimized copies of existing project screenshots
├── features/
│   ├── about/
│   ├── ai-assistant/  Chat UI, conversation state, API contract/client
│   ├── contact/       Validation, submission flow, and EmailJS adapter
│   ├── education/    Verified education content and presentation
│   ├── expertise/    Categorized skills and presentation
│   ├── home/          Homepage-specific copy
│   ├── projects/      Project evidence, cards, and case studies
│   └── resume/        Existing résumé asset and download page
└── shared/
    ├── components/    UI shared across features
    ├── config/        Brand and optional site metadata
    ├── infrastructure/ Browser storage adapter
    └── styles/        CSS tokens, layout, and responsive behavior
```

Simple content features do not add services or repositories. Feature `public.ts`
modules expose only the pieces needed by the app-level homepage composition.
That homepage lives under `app/pages` because it intentionally assembles
education, projects, and expertise; other features do not import one another.

## Backend structure

```text
backend/
├── app/
│   ├── core/                 Settings, SQLAlchemy session, shared base model
│   ├── features/ai_assistant/
│   │   ├── application/      Assistant use case and provider/repository ports
│   │   ├── infrastructure/   OpenAI and PostgreSQL implementations
│   │   ├── router.py         HTTP endpoint
│   │   ├── schemas.py        Request and response validation
│   │   ├── models.py         SQLAlchemy persistence models
│   │   ├── chunking.py       Curated Markdown document splitting
│   │   └── ingest.py         Explicit, paid embedding ingestion command
│   └── main.py               FastAPI composition, CORS, error handlers
├── knowledge/                Public portfolio facts only
├── migrations/               Alembic schema history
└── tests/                    Offline unit, API, and boundary tests
```

## Dependency direction

```mermaid
flowchart LR
  Browser["React presentation"] --> App["App routing/composition"]
  App --> Features["Feature application and domain"]
  Features --> Shared["Shared UI and utilities"]
  App --> EmailJS["EmailJS adapter"]
  App --> AssistantAPI["Assistant API client"]
  AssistantAPI --> Router["FastAPI router"]
  Router --> Service["Assistant application service"]
  Service --> RepoPort["Repository port"]
  Service --> ProviderPort["AI provider port"]
  SqlRepo["PostgreSQL adapter"] --> RepoPort
  OpenAI["OpenAI adapter"] --> ProviderPort
  SqlRepo --> PG["PostgreSQL + pgvector"]
  OpenAI --> Provider["OpenAI API"]
```

- Presentation components do not import external integrations.
- App routing explicitly wires EmailJS and the assistant API client.
- Application use cases depend on small ports; infrastructure implements them.
- Domain validation stays independent of React, FastAPI, and provider SDKs.
- Shared frontend code does not import feature or app modules.
- Backend routers do not query the database or call OpenAI directly.
- The only legacy frontend exception is not retained: the unrouted Firebase chat
  feature and its dependencies were removed after confirming no active route
  or caller. `firebase.json` and the empty Functions placeholder remain
  untouched and are not part of Netlify deployment.

`npm run check:architecture` checks TypeScript/JavaScript imports, feature and
layer boundaries, unresolved local imports, and cycles. Backend tests verify
that application services and HTTP routers do not import concrete adapters.
Infrastructure may import only application files named `*Port` or `*Contract`.

## Assistant data flow

The API validates a bounded question and up to eight conversation messages,
reserves a daily per-client and global request allowance, embeds the question,
retrieves the closest pgvector chunks, and ignores results below a configurable
similarity threshold. It sends only those curated chunks and limited
conversation context to the configured model. Responses are validated, cited
source IDs are restricted to retrieved chunks, and provider token usage is
recorded against daily usage rows.

The client address is HMAC-hashed before storage; raw addresses and conversation
text are not persisted. The request and output-token limits provide a
conservative configurable usage ceiling, not a guaranteed dollar-denominated
provider budget.

## Routes, metadata, and deployment boundary

Routes include `/`, `/about`, `/projects` and project case studies,
`/expertise`, `/education`, `/ai-assistant`, `/contact`, and `/resume`.
`/portfolio` redirects to `/projects`; `/ai` redirects to `/ai-assistant`.
Netlify's existing SPA redirect keeps nested routes directly navigable.
`VITE_SITE_URL` remains unset until the current public origin is confirmed;
canonical URLs and the sitemap are omitted otherwise.

Netlify serves only the static frontend. The backend requires a separately
configured Python host and PostgreSQL/pgvector database; none is provisioned
or deployed here.
