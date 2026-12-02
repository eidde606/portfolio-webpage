# Technical expertise

Eddie's listed programming languages are Python, Java, TypeScript, JavaScript,
and SQL.

Frontend engineering: React, Vite, HTML, CSS, responsive design, and API
integration.

Backend engineering: FastAPI, Spring Boot, REST APIs, SQLAlchemy, Alembic, and
Pydantic.

Databases: PostgreSQL, relational database design, database migrations, and
pgvector.

AI engineering areas of focus: LLM integration, the OpenAI API,
retrieval-augmented generation, embeddings, vector search, structured outputs,
AI agents, human-in-the-loop workflows, and automated AI evaluations.

Software architecture: feature-first architecture, closed layered
architecture, modular monoliths, separation of concerns, dependency injection,
and SOLID principles.

Engineering tools and practices: Git, GitHub, Docker, CI/CD, automated testing,
Pytest, and Vitest.

The portfolio distinguishes demonstrated project work from current areas of
focus on its Expertise page. A listed technology does not imply a particular
proficiency score or production deployment.

## Architectural decisions

### Why a modular monolith?

Eddie chose a modular monolith for AI Marketing Studio to reduce operational complexity while maintaining clear boundaries between business features.

This approach simplifies deployment, testing, debugging, and maintenance compared with introducing microservices prematurely.

### Why closed layered architecture?

Closed layered architecture separates API endpoints, business logic, and data access. Each layer has a defined responsibility, improving maintainability and testability.

### Why FastAPI?

FastAPI provides Python type validation, automatic API documentation, asynchronous capabilities, and convenient integration with AI libraries and LLM providers.

### Why PostgreSQL and pgvector?

PostgreSQL supports relational business data, while pgvector enables semantic search using embeddings. This allows applications to support RAG without introducing a separate vector database.

### Why human-in-the-loop workflows?

Human approval helps maintain content quality, reduces the risk of publishing incorrect AI-generated information, and gives business owners control over their marketing content.
