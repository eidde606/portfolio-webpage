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
7. Require the answer to be an exact excerpt from a cited retrieved chunk;
   otherwise return the explicit not-verified response.
8. Record provider token usage and return links only for supporting chunks.

The system prompt treats the question, conversation, and retrieved text as
untrusted data. There are no tools or autonomous actions. If no relevant source
exists, or the generated text cannot be verified against a cited source, the
service returns an explicit not-verified answer. Answers are intentionally
extractive rather than paraphrased so their wording can be checked against the
curated source text.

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
transaction so failed ingestion does not erase the existing index. Chunk IDs
are deterministic hashes of source, chunk position, and content, and the
transaction replaces rather than appends rows, so repeated ingestion does not
create duplicate chunks. It does re-embed every chunk on each run, so repeat
ingestion incurs embedding cost. It is not run in tests or CI.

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

The API client has a 20-second request timeout and automatic retries disabled
to avoid unexpected duplicate paid requests. The frontend has its own request
timeout and displays a real unavailable/error state; it never creates a fake
answer.

Simple English and Spanish greetings receive a fixed response without an
embedding or generation request. For knowledge answers, source verification
normalizes whitespace so Markdown line wrapping does not reject an otherwise
verbatim excerpt; wording and citation checks remain strict.

## Evaluation dataset

`backend/evaluations/portfolio_assistant_questions.json` contains 20 English
and Spanish test questions, expected source documents, expected excerpts or
not-verified outcomes, and prompt-injection checks. It is a review dataset,
not an automated live runner; using it against OpenAI requires prior approval
of the estimated provider cost.

## Local setup

From the repository root, copy the local environment templates:

```sh
if [ ! -f .env.local ]; then cp .env.example .env.local; fi
if [ ! -f backend/.env ]; then cp backend/.env.example backend/.env; fi
docker compose up -d database
```

These commands preserve existing environment files. If either file already
exists, add only the missing settings; do not replace the file.

In the root `.env.local`, set the public backend URL:

```dotenv
VITE_ASSISTANT_API_BASE_URL=http://127.0.0.1:8000
```

This URL is public browser configuration, not a credential. Do not put an
OpenAI key in any `VITE_` variable. The backend template contains local
database settings and an empty provider key; keep any real key only in
`backend/.env`.

In one terminal, prepare and start the backend:

```sh
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal at the repository root, start the frontend:

```sh
npm ci
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`. Check the backend at
`http://127.0.0.1:8000/health`. The backend CORS template allows both local
Vite origins.

The assistant requires an OpenAI key and an indexed knowledge base to generate
answers. Ingestion sends the curated knowledge chunks to the embedding API and
incurs provider cost; do not run it until those costs are approved. After
approval and adding the key only to `backend/.env`, run from `backend/`:

```sh
.venv/bin/python -m app.features.ai_assistant.ingest
```

The default per-client daily limit is eight questions. Before running the
20-question live evaluation, temporarily set
`MAX_DAILY_REQUESTS_PER_CLIENT=20` in the local `backend/.env`; restore the
default after evaluation. The global daily limit remains 80.

Tests replace provider calls with mocks and do not require a key. The optional
PostgreSQL integration test requires `TEST_DATABASE_URL` to be set to the
local database URL; without it, pytest skips that test.
