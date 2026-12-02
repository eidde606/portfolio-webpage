# Portfolio 2.0 implementation plan

The approved modernization has been implemented incrementally on
`refactor/portfolio-v2`. The phase tracker and verification limitations are in
[modernization-progress.md](modernization-progress.md).

## Completed implementation

1. Preserved the existing `.idea/` directory, recorded the original CRA
   baseline, and created the dedicated branch.
2. Replaced CRA with Vite, migrated application modules to strict TypeScript,
   retained React and public routes, and added Vitest, ESLint, Prettier, and
   Playwright.
3. Organized the frontend by feature and layer, added app-level composition,
   feature public entrypoints, and a TypeScript-aware architecture checker.
4. Replaced the prior design with a responsive token-based portfolio, theme
   preference, keyboard focus states, reduced-motion support, and case-study
   pages.
5. Added supplied education and technical expertise without scores or
   unsupported employment claims; disclosed the older résumé contents.
6. Added evidence-labeled project case studies and optimized copies of existing
   screenshots while preserving the original files.
7. Replaced the chatbot iframe with the native assistant UI and implemented a
   FastAPI/SQLAlchemy/pgvector RAG feature, curated public knowledge, explicit
   ingestion, usage limits, and mocked provider/repository tests.
8. Retained the EmailJS contact flow, validation, accessible feedback, and
   honeypot; documented that provider-side anti-abuse limits remain necessary.
9. Removed Firebase chat code and npm dependencies only after confirming they
   had no active route or caller. Kept the legacy Firebase deployment
   configuration and empty Functions placeholder unchanged.
10. Added GitHub Actions CI without deployment, direct-route and mobile e2e
    tests, and axe accessibility checks.
11. Added page metadata, optional-origin sitemap generation, image-size
    reductions, and Netlify headers/configuration.
12. Updated the README, `AGENTS.md`, architecture, design, testing, security,
    AI assistant, deployment, and progress documentation.

## Approval gates and remaining verification

- OpenAI key setup, live answer requests, embeddings, evaluations, and provider
  spending require explicit approval. The ingestion command is documented but
  was not run.
- No production PostgreSQL provider, backend host, Netlify site, domain, DNS,
  or deployment was created or modified.
- The current public site origin is unknown. `VITE_SITE_URL` remains unset;
  canonical URLs and the sitemap are generated only after it is configured.
- The résumé PDF remains unchanged because its education details may be out of
  date. The website discloses this limitation.
- Playwright 1.65 cannot install browsers on the available macOS 13
  workstation. Browser and axe tests are configured for Ubuntu CI but have not
  been executed in this environment.
- Existing Firebase deployment placeholders remain out of scope and must not
  be deployed as part of this portfolio.

## Ongoing constraints

- Preserve `/portfolio` and `/ai` redirects and the Netlify SPA fallback.
- Keep secrets server-side; never inspect, print, or commit populated `.env`
  files.
- Keep project claims limited to owner-provided or repository-verified facts.
- Do not push, merge, deploy, provision paid services, or change DNS/domain
  settings without explicit approval.
- Do not stage or commit `.idea/`.
