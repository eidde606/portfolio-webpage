export type ExpertiseGroup = {
  title: string;
  description: string;
  technologies: string[];
  evidence: "project-work" | "current-focus";
};

export const expertiseGroups: ExpertiseGroup[] = [
  {
    title: "Programming languages",
    description:
      "Languages used to express application behavior, data models, and APIs.",
    technologies: ["Python", "Java", "TypeScript", "JavaScript", "SQL"],
    evidence: "project-work",
  },
  {
    title: "Frontend engineering",
    description:
      "Building responsive interfaces and connecting them to application APIs.",
    technologies: [
      "React",
      "TypeScript",
      "JavaScript",
      "HTML",
      "CSS",
      "Vite",
      "Responsive design",
      "API integration",
    ],
    evidence: "project-work",
  },
  {
    title: "Backend engineering",
    description:
      "Designing service boundaries, API contracts, and reliable data access.",
    technologies: [
      "Java",
      "Spring Boot",
      "Python",
      "FastAPI",
      "SQLAlchemy",
      "Alembic",
      "Pydantic",
      "REST APIs",
    ],
    evidence: "project-work",
  },
  {
    title: "Data and persistence",
    description: "Working with relational databases and evolving application schemas.",
    technologies: [
      "PostgreSQL",
      "SQL",
      "Relational database design",
      "Database migrations",
      "pgvector",
    ],
    evidence: "project-work",
  },
  {
    title: "AI engineering",
    description:
      "Applying language models to grounded, testable application workflows.",
    technologies: [
      "LLM integration",
      "OpenAI API",
      "Retrieval-augmented generation",
      "Embeddings",
      "Vector search",
      "Structured outputs",
      "AI agents",
      "Human-in-the-loop workflows",
      "AI evaluations",
    ],
    evidence: "current-focus",
  },
  {
    title: "Software architecture",
    description:
      "Keeping software responsibilities modular, understandable, and testable.",
    technologies: [
      "Feature-first architecture",
      "Closed layered architecture",
      "Modular monoliths",
      "Separation of concerns",
      "Dependency injection",
      "SOLID principles",
    ],
    evidence: "project-work",
  },
  {
    title: "Engineering tools & practices",
    description:
      "Using practical tooling to collaborate, validate changes, and deliver software.",
    technologies: ["Git and GitHub", "Docker", "CI/CD", "Pytest", "Vitest"],
    evidence: "project-work",
  },
];
