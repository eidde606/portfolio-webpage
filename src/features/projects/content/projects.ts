import landscaping from "../../../assets/projects/AndreyPro-optimized.jpg";
import myreads from "../../../assets/projects/myreads-optimized.jpg";
import nazbort from "../../../assets/projects/nazbort-optimized.jpg";
import pelukita from "../../../assets/projects/pelukitas-optimized.jpg";

export type ProjectStatus =
  | "In development"
  | "Internal project"
  | "Personal / freelance project"
  | "Completed project";

export type Project = {
  slug: string;
  title: string;
  summary: string;
  status: ProjectStatus;
  stack: string[];
  image?: string;
  imageAlt?: string;
  publicUrl?: string;
  category: "featured" | "additional";
  evidenceNote: string;
  problem: string;
  approach: string;
  implemented: string[];
  planned: string[];
  architecture: string;
  tradeoffs: string;
  testing: string;
  security: string;
};

export const projects: Project[] = [
  {
    slug: "ai-marketing-studio",
    title: "AI Marketing Studio",
    summary:
      "An AI-enabled marketing platform intended to help small businesses plan and draft marketing content.",
    status: "In development",
    stack: [
      "React",
      "TypeScript",
      "FastAPI",
      "PostgreSQL",
      "SQLAlchemy",
      "Alembic",
      "LLM APIs",
    ],
    category: "featured",
    evidenceNote:
      "Project direction and technology choices are owner-provided. Its source repository is not part of this portfolio checkout, so feature completion and integrations are not independently verified here.",
    problem:
      "Small businesses need practical ways to prepare marketing content while retaining control over what is published.",
    approach:
      "The described direction is a feature-first modular monolith with AI-assisted drafting and a human approval step.",
    implemented: ["The project goal and proposed technology stack are documented."],
    planned: [
      "AI-assisted marketing content generation.",
      "Human review and approval before publishing.",
      "Social media provider integrations.",
      "Business-scoped data and automated tests.",
    ],
    architecture:
      "A feature-first modular monolith is the stated architecture direction. The implementation and business-data isolation controls cannot be verified without the project source.",
    tradeoffs:
      "Keeping the application as a modular monolith is the stated direction; no implemented trade-offs are claimed without source evidence.",
    testing:
      "Automated tests are an intended engineering practice. Test coverage is not available in this repository.",
    security:
      "Provider credentials and business-scoped data protections must be verified in the project source before they can be described as implemented.",
  },
  {
    slug: "electoral-act-system",
    title: "Electoral Act Registration System",
    summary:
      "An internal registration and reporting application for electoral-act workflows.",
    status: "Internal project",
    stack: ["React", "TypeScript", "FastAPI", "PostgreSQL", "Docker"],
    category: "featured",
    evidenceNote:
      "This is described as an internal application. Its source and operational data are not included; it is not an official government election platform.",
    problem:
      "The application supports internal electoral-act registration workflows and reporting.",
    approach:
      "The owner-described system uses a web frontend, API backend, relational database, and containerized development environment.",
    implemented: [
      "Electoral-act registration workflows.",
      "Role-based workflows and data validation.",
      "Reporting and seat-allocation functionality.",
    ],
    planned: [],
    architecture:
      "The supplied stack is React, TypeScript, FastAPI, PostgreSQL, and Docker. Further architecture details are not public in this repository.",
    tradeoffs:
      "No implementation-level trade-offs are documented in the available project materials.",
    testing:
      "Automated testing is a stated engineering focus; test results are not available in this repository.",
    security:
      "No private records, credentials, or operational details are included in this portfolio.",
  },
  {
    slug: "pelukita",
    title: "Pelukita",
    summary:
      "A full-stack appointment and booking application for a performance business.",
    status: "Personal / freelance project",
    stack: ["Java", "Spring Boot", "React", "PostgreSQL"],
    image: pelukita,
    imageAlt: "Screenshot of the Pelukita booking website",
    publicUrl: "https://pelukita-frontend.onrender.com/",
    category: "featured",
    evidenceNote:
      "The existing portfolio documents this project and includes a project screenshot and public URL. Its implementation repository is not included in this checkout.",
    problem:
      "The project provides an online way to present services and manage appointment requests.",
    approach:
      "The existing portfolio identifies a React frontend, Spring Boot backend, and PostgreSQL database.",
    implemented: [
      "Appointment and booking workflows are documented in the existing portfolio.",
    ],
    planned: [],
    architecture:
      "The documented stack separates the React interface from Spring Boot application services and PostgreSQL persistence. Further boundaries cannot be independently checked in this repository.",
    tradeoffs:
      "Implementation-level trade-offs are not documented in the available portfolio source.",
    testing:
      "No project test suite or coverage results are available in this checkout.",
    security:
      "Payment and account-security implementation details are not asserted here because the project source is unavailable.",
  },
  {
    slug: "smartdesk-ai",
    title: "SmartDesk AI",
    summary:
      "A support-ticketing application being developed as a hands-on software engineering project.",
    status: "In development",
    stack: ["Python", "FastAPI", "PostgreSQL", "SQLAlchemy", "Alembic", "Pytest"],
    category: "featured",
    evidenceNote:
      "The project and its current development status are owner-provided. Its implementation repository is not present in this portfolio checkout.",
    problem:
      "The project explores a maintainable support-ticketing workflow that can later incorporate AI assistance.",
    approach:
      "The stated technology stack centers on a Python API and relational persistence.",
    implemented: [
      "The project is in development; specific completed workflows are not verified here.",
    ],
    planned: [
      "AI-enabled support workflows.",
      "Automated evaluations for AI behavior.",
    ],
    architecture:
      "The supplied stack is Python, FastAPI, PostgreSQL, SQLAlchemy, and Alembic. More detailed architecture is not available in this repository.",
    tradeoffs:
      "No implementation-level design decisions are claimed without project source.",
    testing:
      "Pytest is part of the stated technology stack. Test results are not available in this repository.",
    security:
      "No deployment, data-protection, or AI safety controls are claimed as implemented without source evidence.",
  },
  {
    slug: "myreads",
    title: "MyReads",
    summary:
      "A React application for organizing books into custom reading shelves using a REST API.",
    status: "Completed project",
    stack: ["React", "JavaScript", "REST APIs"],
    image: myreads,
    imageAlt: "Screenshot of the MyReads book-shelf application",
    publicUrl: "https://golden-seahorse-850414.netlify.app/",
    category: "additional",
    evidenceNote:
      "Project details and screenshot are preserved from the existing portfolio.",
    problem:
      "Readers need a simple interface for organizing books into reading categories.",
    approach:
      "A React interface communicates with a REST API and groups books into shelves.",
    implemented: ["Book shelves and asynchronous API communication are documented."],
    planned: [],
    architecture:
      "The available portfolio describes a component-based React application; additional architecture details are not available.",
    tradeoffs: "No further architectural trade-offs are documented.",
    testing: "Test coverage is not documented in the available portfolio materials.",
    security: "No sensitive user information or account controls are documented.",
  },
  {
    slug: "landscaping-business-site",
    title: "Landscaping business website",
    summary: "A responsive business website created for a landscaping company.",
    status: "Personal / freelance project",
    stack: ["React", "JavaScript", "CSS"],
    image: landscaping,
    imageAlt: "Screenshot of a landscaping business website",
    publicUrl: "https://jocular-melomakarona-435b13.netlify.app/",
    category: "additional",
    evidenceNote:
      "Project details and screenshot are preserved from the existing portfolio.",
    problem:
      "A local business needed a clear, mobile-friendly way to present its services.",
    approach: "A responsive website presents service information and contact details.",
    implemented: ["A responsive business website is documented in the portfolio."],
    planned: [],
    architecture:
      "The available portfolio identifies a React website; further implementation details are not available.",
    tradeoffs: "No further architectural trade-offs are documented.",
    testing: "Test coverage is not documented in the available portfolio materials.",
    security: "No sensitive business or customer data is included in this portfolio.",
  },
  {
    slug: "nazbort-tech",
    title: "Nazbort Tech",
    summary:
      "The website for Nazbort Tech LLC, presenting its custom software services.",
    status: "Personal / freelance project",
    stack: ["React", "JavaScript", "CSS"],
    image: nazbort,
    imageAlt: "Screenshot of the Nazbort Tech website",
    publicUrl: "https://nazborttech.com/",
    category: "additional",
    evidenceNote:
      "Project details and screenshot are preserved from the existing portfolio.",
    problem:
      "The business needs a responsive public site to explain its software services and provide a contact path.",
    approach: "A React website introduces the business and its service areas.",
    implemented: ["The business website and responsive presentation are documented."],
    planned: [],
    architecture:
      "The available portfolio identifies a React website; further implementation details are not available.",
    tradeoffs: "No further architectural trade-offs are documented.",
    testing: "Test coverage is not documented in the available portfolio materials.",
    security: "No customer or client records are included in this portfolio.",
  },
];

export const featuredProjects = projects.filter(
  (project) => project.category === "featured",
);

export const additionalProjects = projects.filter(
  (project) => project.category === "additional",
);
