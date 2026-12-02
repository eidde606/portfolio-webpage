# Modernization implementation plan

This plan expands the previously completed React architecture refactor into
Portfolio 2.0. The execution baseline and per-phase status are maintained in
[modernization-progress.md](modernization-progress.md).

## Ordered implementation

1. **Prepare the repository:** preserve user files, record the CRA baseline,
   create `refactor/portfolio-v2`, and write this plan. Complete.
2. **Modernize the frontend toolchain:** migrate CRA to Vite, JavaScript to
   strict TypeScript, Jest to Vitest/React Testing Library, and add lint/format
   and type-check scripts. Verify route parity before replacing CRA.
3. **Retain and enforce feature boundaries:** migrate the existing app shell,
   features, shared content, and contact/AI adapters into typed modules; check
   for cycles and direct presentation-to-infrastructure imports.
4. **Redesign the site:** introduce a small CSS-token system and build
   responsive navigation, page sections, project cards, case studies, forms,
   and AI assistant UI without a UI framework or animation library.
5. **Update verified content:** add the supplied education history and
   engineering positioning. Keep unverified claims, screenshots, metrics,
   links, and project completion status clearly absent or marked.
6. **Create case studies:** feature the four named projects, preserve relevant
   existing projects, and distinguish implemented work from plans.
7. **Build the native assistant:** create a FastAPI modular monolith, curated
   Markdown knowledge, PostgreSQL/pgvector persistence, explicit retrieval and
   response services, and mocked offline tests. Do not call paid APIs.
8. **Harden contact:** preserve the existing EmailJS integration, add
   accessible validation/loading/error states, and document provider-side
   abuse settings.
9. **Review security and dependencies:** keep secrets server-side, configure
   CORS/limits, review package advisories, and obtain approval before removing
   uncertain legacy Firebase or asset functionality.
10. **Add quality automation:** test frontend behavior and backend services,
    validate architecture, and configure GitHub Actions without deployment.
11. **Finish SEO and accessibility:** add metadata, semantic UI, focus/reduced
    motion, practical image/font loading, and site-origin configuration.
12. **Prepare deployment:** configure Vite/Netlify and a backend Docker
    workflow for future use only. No hosting resources or DNS/domain settings
    are changed.
13. **Document and verify:** update the requested architecture, design,
    testing, deployment, security, AI, and junior-friendly guides; run the
    available checks and report browser/credential limitations.

## Implementation constraints

- Preserve the existing React application behavior and public routes during
  migration; retain redirects for `/portfolio` and `/ai` as appropriate.
- Use a feature only where it has a clear responsibility; do not add empty
  layers, repositories for static content, global state libraries, or AI
  orchestration frameworks.
- Keep all API keys server-side. Do not run live AI calls, publish services,
  incur costs, or deploy without explicit approval.
- Do not edit the user-local `.env`, delete uncertain files/assets, rewrite
  history, push, or merge.
- The old OpenAI frontend dependency and historical environment reference are
  reviewed in `docs/security.md` when that guide is added; no secret values are
  included in repository documentation.
