# Deployment

No hosting resource, DNS record, domain setting, or production service was
changed as part of this modernization.

## Frontend on Netlify

The repository includes `netlify.toml` with:

- Build command: `npm run build`
- Publish directory: `dist`
- Node.js major version: 22
- Security response headers, including a restrictive Content Security Policy
  generated with the configured assistant API origin

The existing `public/_redirects` file preserves React Router deep links. Set
`VITE_SITE_URL` in the Netlify environment only after confirming the current
public HTTPS origin. When unset, canonical URLs and the sitemap are omitted;
the expired custom domain is not embedded in source or configuration.
For a separately hosted assistant, set `VITE_ASSISTANT_API_BASE_URL` to its
HTTPS base URL in Netlify. The build adds only that URL's origin to the
Content Security Policy; when unset, requests remain same-origin.

The contact form retains the existing EmailJS integration and uses public
browser configuration. No private API key belongs in Netlify frontend build
variables.

## Assistant backend

Netlify's static configuration does not host the FastAPI API. A future backend
deployment requires explicit approval and a selected Python host, PostgreSQL
with pgvector, TLS, a server-side OpenAI key, a strong
`RATE_LIMIT_HASH_SECRET`, and `CORS_ALLOWED_ORIGINS` set to the exact public
frontend origin. Set provider-side spend limits and database backup/retention
policies before accepting public traffic.

For local development only, `docker-compose.yml` runs a PostgreSQL/pgvector
container bound to loopback. `backend/.env.example` contains local placeholder
settings. Do not copy its sample password or hash secret to production. Run
Alembic migrations before starting the API and run knowledge ingestion only
when embedding costs are approved.

The repository intentionally contains no backend hosting, deployment, or
provisioning workflow.
