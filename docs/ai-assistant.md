# AI portfolio assistant

The portfolio assistant is a small FastAPI feature backed by PostgreSQL and
pgvector. It answers only from curated public portfolio information. It is
not configured with an API key or indexed database by default, so the website
continues to work while the assistant reports that it is unavailable.

## Request flow

1. Validate a question and up to eight user/assistant context messages.
2. Reserve a per-client and global daily request slot in PostgreSQL.
3. Generate an embedding for the question.
4. Retrieve up to the configured number of nearest knowledge chunks.
5. Ignore results below the configured similarity threshold.
6. Ask the configured OpenAI chat model for a JSON answer grounded in the
   remaining context.
7. Validate the response, discard citations not present in retrieval results,
   record provider token usage, and return source links.

The system prompt treats the question, conversation, and retrieved text as
untrusted data. There are no tools or autonomous actions. If no relevant source
exists or no valid source is cited, the service returns an explicit
not-verified answer.

## Knowledge base and ingestion

`backend/knowledge/` contains the curated profile, education, expertise,
engineering philosophy, and project notes. Each document states when a project
or feature is owner-described, in development, or not independently verifiable.
No résumé PDF, client records, credentials, or confidential project files are
ingested.

From `backend/`, set a server-side `OPENAI_API_KEY`, configure the database,
and run:

```sh
python -m app.features.ai_assistant.ingest
```

This command makes paid embedding requests. It embeds all current Markdown
documents first, then replaces the indexed chunk set in one database
transaction so failed ingestion does not erase the existing index. It is not
run in tests or CI.

## API and configuration

- `POST /api/v1/assistant/ask` accepts `{ "question": "...", "conversation": [] }`.
- Responses contain an `answer` and `sources`, each with a display title and
  internal portfolio path.
- `GET /health` checks the database connection.
- `backend/.env.example` documents the local configuration.

Important controls include `MAX_DAILY_REQUESTS_PER_CLIENT` (8),
`MAX_DAILY_REQUESTS_TOTAL` (80), `MAX_OUTPUT_TOKENS` (350), `RETRIEVAL_LIMIT`
(5), `MIN_SIMILARITY_SCORE` (0.35), and `REQUEST_TIMEOUT_SECONDS` (20).
Daily quotas reset at UTC midnight. Values are bounded in backend settings.
For production, also configure an OpenAI-side usage budget and explicit
`CORS_ALLOWED_ORIGINS`.

The API client has a 20-second request timeout and one bounded retry. The
frontend has its own request timeout and displays a real unavailable/error
state; it never creates a fake answer.

## Local setup

See the root README for virtual environment, Docker Compose, migration, and
server commands. Backend unit tests replace the provider and repository with
fakes; one optional integration test exercises PostgreSQL when
`TEST_DATABASE_URL` is set. Tests do not require OpenAI credentials or a live
provider request.
