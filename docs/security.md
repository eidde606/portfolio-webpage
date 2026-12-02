# Security and privacy

## Secrets and configuration

- Never put an OpenAI key in a `VITE_` variable. The browser only calls the
  assistant API; provider credentials are read from `backend/.env` or the
  backend host's secret store.
- Root and backend `.env` files are ignored by Git. The checked-in example
  files contain placeholders only.
- Firebase chat code and its npm dependencies were removed after confirming
  the feature had no active route or caller. The legacy Firebase deployment
  configuration and empty Functions placeholder remain untouched and are not
  used by this application.
- EmailJS identifiers in the contact adapter are public browser configuration,
  not private server credentials. Provider dashboard quotas and spam controls
  are still required.

## Assistant controls

- FastAPI validates question size, message roles, and conversation length.
- PostgreSQL atomically enforces configurable per-client and global daily
  request limits before embedding or generation.
- The default output cap is 350 tokens per answer. Request/output limits bound
  provider usage, but are not a guaranteed USD spending cap; configure a
  provider-side budget as well.
- Client addresses are HMAC-hashed with a server-side secret before storage.
  Raw addresses, questions, and chat history are not written to the database.
- RAG diagnostics log only retrieved/relevant counts, similarity scores, and
  fixed fallback reasons; they never log prompts, source text, identifiers, or
  credentials.
- Inputs and retrieved documents are treated as untrusted text. The model has
  no tools, shell, private-file, or database access.
- The assistant only retrieves curated public Markdown, checks similarity,
  validates structured output, and only returns citations for retrieved chunks.
- Provider timeouts, disabled SDK retries, and generic failure responses
  prevent credentials and provider error details from reaching the browser.
- CORS origins are explicit; production settings reject wildcard origins and
  require a unique rate-limit hashing secret.

## Frontend and delivery

Netlify headers set a restrictive Content Security Policy, frame protection,
MIME sniffing protection, a referrer policy, and a limited permissions policy.
The build adds the configured assistant API origin to the CSP from
`VITE_ASSISTANT_API_BASE_URL`; when it is unset, assistant requests remain
same-origin. The policy also permits the existing EmailJS endpoint and does
not permit the former chatbot iframe.

The contact form includes input validation and a honeypot. These browser-side
checks do not replace provider-side rate limits, CAPTCHA, or abuse monitoring.
No private project records or operational data are included in case studies or
the assistant knowledge base.

## Dependency review

The current npm dependency audit reports no known vulnerabilities. Firebase
was removed because its only consumer was an unrouted chat feature; the active
React, EmailJS, and assistant code does not require it. Re-run `npm audit` when
updating dependencies.
