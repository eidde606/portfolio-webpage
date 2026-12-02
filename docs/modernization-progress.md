# Portfolio 2.0 modernization progress

Updated: 2026-12-01

## Repository baseline

- Working branch: `refactor/portfolio-v2`, created from
  `refactor/feature-layered-architecture`.
- Starting commit: `eb2a23b`; the only existing untracked path was `.idea/`.
- Frontend: React 18.2, JavaScript, Create React App 5, React Router 6,
  EmailJS, and an iframe to the hosted AI assistant.
- Backend: no application backend exists. `my-functions/index.js` is empty;
  `firebase.json` includes a missing `functions` source and the placeholder
  `my-functions` package.
- Integrations: EmailJS contact form, Firebase code for a chat feature whose
  route is disabled, and the hosted external chatbot iframe.
- Deployment: CRA output is `build/`; the existing Netlify SPA fallback is
  present. No Netlify config or GitHub Actions workflow existed at baseline.
- Tests: 16 tests in 3 Jest suites pass; `npm run check:architecture` passes
  for 35 source modules.
- Build: `npm run build` succeeds. Existing warnings include deprecated
  `fs.F_OK` use and an outdated `caniuse-lite` database.
- Tooling: Node 24.22.1, npm 11.19.1, Python 3.14.4, and Docker CLI 24.0.6
  are installed. No browser executable or Playwright/Puppeteer package was
  detected.
- Environment audit inspected variable names only. The local ignored `.env`
  was not modified and values were not printed.

## Phase tracker

| Phase | Status | Notes |
|---|---|---|
| 1. Repository preparation and baseline | Complete | Baseline recorded above; modernization branch created. |
| 2. React/CRA to React/TypeScript/Vite | In progress | Establishing Vite, strict TypeScript, lint/format/test tooling while preserving routes. |
| 3. Feature-first architecture | In progress | Existing feature structure is being retained and migrated to TS modules; no empty layers planned. |
| 4. Visual redesign | Pending | New token-based visual system, responsive layout, and page redesign. |
| 5. Verified professional content | Pending | Education facts are provided by the owner; do not invent credentials or work history. |
| 6. Project case studies | Pending | Add only supplied or repository-verifiable details; missing repositories/screenshots remain clearly identified. |
| 7. Native RAG assistant and FastAPI backend | Pending | New backend is required because no existing backend is usable. Code/tests may use mocks; live embeddings or LLM calls are gated on credentials and cost approval. |
| 8. Contact modernization | Pending | Preserve EmailJS and its current public configuration; add abuse controls and accessible UI. |
| 9. Security/dependency cleanup | Pending | Preserve uncertain Firebase/asset items until approval; remove only confirmed unused dependencies. |
| 10. Tests and engineering quality | In progress | Existing Jest tests are the baseline; migrate to Vitest/Testing Library and add offline backend tests. |
| 11. GitHub Actions CI | Pending | No production credentials or deploy job. |
| 12. SEO/accessibility/performance | Pending | Canonical/sitemap origin requires a configured public deployment URL. |
| 13. Documentation/developer guide | In progress | This tracker is the execution record; remaining requested guides will be updated as code lands. |
| 14. Deployment readiness | Pending | Prepare configuration only; no provisioning or deployment. Custom domain remains unconfigured. |
| 15. Final verification | Pending | Browser-based visual review is unavailable in this environment. |

## Gates and unresolved dependencies

- Never run a live OpenAI embedding, response, or evaluation request without
  explicit cost approval and server-side credentials.
- Do not provision PostgreSQL hosting, deploy a backend, or modify the existing
  Netlify project.
- Keep `VITE_SITE_URL` optional until the owner supplies the current public
  Netlify origin; do not hardcode the expired custom domain.
- The AI backend can be implemented and tested with mocked providers. Actual
  RAG ingestion and live answer verification will remain unverified until
  credentials and an authorized local PostgreSQL/pgvector environment are
  available.
- The existing Firebase chat, Functions placeholder, candidate assets, and
  candidate dependencies remain approval-gated unless migration evidence
  proves a package is unused and removal does not affect a retained feature.
